"""Homelab dashboard for Spencer-Server (README 3.14).

Reads everything read-only and needs no passwords:
  Beszel       its SQLite database: servers, history, per-container CPU/RAM
  Uptime Kuma  its SQLite database: monitors, every check, uptime rollups, outages
  Docker       a read-only socket proxy: state, health, settings, logs, rollback images
  journal      /var/log/journal via journalctl: health reports, updater, backups, watchdog
  Minecraft    a server-list ping to HOST_IP:MC_PORT
  weather      Open-Meteo (no key)
  trains       the trains app (~/Desktop/docker/trains): the Trains tab's /api/trains* calls are forwarded there
  lights       TP-Link Kasa plugs on the LAN over local KLAP (KASA_USERNAME/PASSWORD in .env; no cloud)
Serves:
  /                         the page (index.html)
  /api/summary              everything on the main page
  /api/server/<slug>        /api/monitor/<id>        /api/container/<slug>     (?range=1h|12h|24h|7d)
  /api/activity             the last 30 days of events
  /api/minecraft            server status, settings, players, backups
  /api/weather              current conditions, 5-day forecast, next 24 hours
  /api/trains, /api/trains/plan | geocode | map | network | stations   the Trains tab; forwarded to the trains app
  /api/console/log          the Minecraft log from a byte position (needs the console password)
  POST /api/console/login | logout | command   (command goes to the console bridge on the host)
  POST /api/lights          {"id": "<plug id>" | "all", "on": true|false}   switch a light (state is in /api/summary)
  GET  /api/lights          the plugs and their state
  The Wattson voice assistant (~/repos/voice-assistant) calls these two with "Authorization: Bearer <VOICE_TOKEN>"
  (VOICE_TOKEN in .env). That token opens /api/lights and the two Wattson posts below, never the rest of the API.
Wattson tab (#wattson): what Wattson pulls up and what it knows. Kept in memory only; Wattson resends its state
every 30 s, so a restart empties the tab only until then (pulled-up files are gone until pulled up again).
  POST /api/wattson/show    (VOICE_TOKEN) something to show: {kind: "file", project, path, name, lang, text, line, ...},
                            {kind: "image", mime, data (base64), text (an SVG's source)} or
                            {kind: "photos", title, assets: [{id, type, taken, city, duration, ...}]} (Immich)
  GET  /api/wattson/photo/<id>?size=thumbnail|preview   GET /api/wattson/video/<id>   Immich thumbnails and video,
                            fetched with IMMICH_API_KEY, only for assets in something Wattson showed
  POST /api/wattson/state   (VOICE_TOKEN) {timers, schedules, recent, notes, claude, lists, tv}
  GET  /api/wattson         the shown item (?id= one from the history), the history, the state
  GET  /api/wattson/version {version, shown, latest, next}: polled by the page every few seconds
  Talking to Wattson from the page (the phone's microphone, or typed):
  POST /api/wattson/ask     {audio: base64 16 kHz mono int16} or {text} (+ quiet: true = no voice back)  -> {id}   (dashboard session)
  GET  /api/wattson/reply/<id>   waits up to 25 s: {heard, said, audio (WAV, base64)} or {pending: true}
  GET  /api/wattson/inbox   (VOICE_TOKEN) Wattson waits here up to 25 s for the next request
  POST /api/wattson/reply   (VOICE_TOKEN) {id, heard, said, audio}
  POST /api/wattson/phone   (PHONE_TOKEN, the iPhone Shortcut) {text} -> {said, heard}: asks and waits for the answer
  POST /api/wattson/record  {op: sets|lines|save|undo, set, index, mic, file, take} -> {id}   (dashboard session)
                            the Record page (/record, record.html): training lines for Wattson's speech model, read
                            off the screen and recorded in the browser. Collected like an ask (inbox, then
                            /api/wattson/reply/<id>, whose "data" carries the answer). The recording goes as "take",
                            never "audio": Wattson keeps it (core/recorder.py) and never acts on what was said.
                            (up to ~45 s, for web answers); errors come back as {said: "..."} too, so the phone says them
  /ping                    200 while the web server is up (Docker healthcheck)
Lock screen: every /api/ route except /api/auth/* needs the dashboard password (DASHBOARD_PASSWORD_HASH in
.env, set with set-password.sh). A session ends after LOCK_IDLE_MINUTES with no keyboard/mouse/touch activity;
the page reports activity with POST /api/auth/active, and its own background refreshes don't count.
  GET  /api/auth/status     {"authed", "configured", "idle_minutes"}
  POST /api/auth/login {"password"} | logout | active
Terminal (a shell as spencer through term-bridge on the host; its own password, TERMINAL_PASSWORD_HASH):
  GET  /api/terminal        {"configured", "unlocked", "bridge", "session"}
  POST /api/terminal/login {"password"} | lock
  GET  /api/terminal/ws     WebSocket: binary frames = terminal bytes both ways; text {"resize": [cols, rows]}
  The terminal unlock belongs to the dashboard session, so it ends when the dashboard locks.
"""
import base64
import hashlib
import hmac
import json
import secrets
import os
import re
import select
import socket
import sqlite3
import struct
import subprocess
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from contextlib import closing
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "7576"))
BESZEL_DB = os.environ.get("BESZEL_DB", "/data/beszel/data.db")
KUMA_DB = os.environ.get("KUMA_DB", "/data/kuma/kuma.db")
DOCKER_URL = os.environ.get("DOCKER_URL", "http://dashboard-docker-proxy:2375").rstrip("/")
JOURNAL_DIR = os.environ.get("JOURNAL_DIR", "/var/log/journal")
HOST_IP = os.environ.get("HOST_IP", "192.168.1.179")
MC_PORT = int(os.environ.get("MC_PORT", "25565"))
MC_ADDRESS = os.environ.get("MC_ADDRESS", "example.duckdns.org")
WEATHER_LAT = os.environ.get("WEATHER_LAT", "40.71427")
WEATHER_LON = os.environ.get("WEATHER_LON", "-74.00597")
WEATHER_NAME = os.environ.get("WEATHER_NAME", "New York")
MC_DIR = os.environ.get("MC_DIR", "/data/minecraft")
MC_SOCK = os.environ.get("MC_SOCK", "/run/mc-console/mc-console.sock")
CONSOLE_PASSWORD_HASH = os.environ.get("CONSOLE_PASSWORD_HASH", "").strip()   # set-password.sh console
CONSOLE_PASSWORD = "" if CONSOLE_PASSWORD_HASH else os.environ.get("CONSOLE_PASSWORD", "")   # old plain-text setting
DASHBOARD_PASSWORD_HASH = os.environ.get("DASHBOARD_PASSWORD_HASH", "").strip()   # scrypt:n:r:p:salt:hash (hex)
TERMINAL_PASSWORD_HASH = os.environ.get("TERMINAL_PASSWORD_HASH", "").strip()
VOICE_TOKEN = os.environ.get("VOICE_TOKEN", "").strip()   # lights-only key for the Wattson voice assistant
# the iPhone Shortcut's key (set-phone-key.sh): only the SHA-256 of a 256-bit random key is kept here; it can do one
# thing, ask Wattson a question by text (POST /api/wattson/phone), like the Wattson tab's text box
PHONE_TOKEN_HASH = os.environ.get("PHONE_TOKEN_HASH", "").strip().lower()
PHONE_MAX_FAILS = 10
_phone_fails = []   # times of wrong phone keys in the last 10 minutes
TERM_SOCK = os.environ.get("TERM_SOCK", "/run/mc-console/term.sock")
LOCK_IDLE_MINUTES = max(1, int(os.environ.get("LOCK_IDLE_MINUTES", "10")))
KASA_HOSTS = [h.strip() for h in os.environ.get("KASA_HOSTS", "").split(",") if h.strip()]
KASA_USERNAME = os.environ.get("KASA_USERNAME", "")
KASA_PASSWORD = os.environ.get("KASA_PASSWORD", "")
SESSION_DAYS = 30
HERE = os.path.dirname(os.path.abspath(__file__))
CONFIG = os.environ.get("CONFIG", os.path.join(HERE, "config.json"))

# range -> (seconds shown, Beszel record type)
RANGES = {"1h": (3600, "1m"), "12h": (12 * 3600, "10m"), "24h": (24 * 3600, "20m"), "7d": (7 * 86400, "120m")}
STACKS = {"docker": "Dawarich", "uptime-kuma": "Monitoring", "beszel": "Monitoring",
          "ships": "Ship Tracker", "tidehold": "Tidehold", "trains": "Trains", "dashboard": "Dashboard"}
STACK_ORDER = ["Dawarich", "Monitoring", "Ship Tracker", "Tidehold", "Trains", "Dashboard"]
JOURNAL_TAGS = ["homelab-healthcheck", "homelab-updater", "homelab-watchdog", "mc-backup"]
ACTIVITY_DAYS = 30


def log(*a):
    print(time.strftime("%Y-%m-%d %H:%M:%S"), *a, flush=True)


_cache, _cache_lock = {}, threading.Lock()


def cached(key, ttl, fn):
    """Memoize fn() for ttl seconds. Errors aren't cached, so a broken source is retried next time."""
    now = time.time()
    with _cache_lock:
        hit = _cache.get(key)
        if hit and now - hit[0] < ttl:
            return hit[1]
    val = fn()
    with _cache_lock:
        _cache[key] = (now, val)
    return val


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def utc_ms(s):
    """'2026-11-05 04:39:57.380Z', '2026-11-05 04:40:18.053' or Docker's RFC 3339 (all UTC) -> epoch ms."""
    if not s or s.startswith("0001-"):
        return None
    s = s.strip().replace("T", " ").rstrip("Z")
    s = re.sub(r"[+-]00:00$", "", s)
    base, _, frac = s.partition(".")
    dt = datetime.strptime(base[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000) + int((frac + "000")[:3])


def since_utc(seconds):
    """UTC 'YYYY-MM-DD HH:MM:SS' for now - seconds; sorts correctly against Beszel's and Kuma's timestamps."""
    return datetime.fromtimestamp(time.time() - seconds, timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def db(path):
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True, timeout=5)
    con.row_factory = sqlite3.Row
    return con


def load_config():
    def load():
        with open(CONFIG, encoding="utf-8") as f:
            return json.load(f)
    return cached("config", 30, load)


# ---------------------------------------------------------------- Beszel

TEMP_NAMES = {"coretemp_package_id_0": "CPU package", "cpu_thermal": "CPU", "acpitz": "Board"}


def temp_keys(t):
    """Up to two sensors to show: the CPU first, then the board."""
    if not t:
        return []
    keys = list(t)
    cpu = (next((k for k in keys if "package" in k), None) or next((k for k in keys if "cpu" in k), None)
           or max(keys, key=lambda k: t[k]))
    return [cpu] + (["acpitz"] if "acpitz" in t and cpu != "acpitz" else [])


def temp_name(k):
    return TEMP_NAMES.get(k, k.replace("_", " "))


def cpu_short(model):
    m = re.sub(r"\((R|TM)\)|CPU|@.*$", "", model or "").split()
    return " ".join(m)


def bandwidth(st):
    """[up, down] bytes/s. Newer agents send 'b' in bytes, older ones 'ns'/'nr' in MB/s."""
    if "b" in st:
        return st["b"][0], st["b"][1]
    return st.get("ns", 0) * 1048576, st.get("nr", 0) * 1048576


def disk_io(st):
    if "dio" in st:
        return st["dio"][0], st["dio"][1]
    return st.get("dr", 0) * 1048576, st.get("dw", 0) * 1048576


def beszel_systems():
    def load():
        with closing(db(BESZEL_DB)) as c:
            details = {r["system"]: dict(r) for r in c.execute("select * from system_details")}
            span, typ = RANGES["24h"]
            day = since_utc(span) + ".000Z"
            out = []
            for r in c.execute("select id, name, status, info, updated from systems order by name"):
                info = json.loads(r["info"] or "{}")
                last = c.execute("select stats from system_stats where system=? and type='1m' order by created desc limit 1",
                                 (r["id"],)).fetchone()
                st = json.loads(last["stats"]) if last else {}
                # [time, CPU %] for the card's 24-hour graph (20-minute averages, as on the server's own page)
                spark = [[utc_ms(x["created"]), json.loads(x["stats"]).get("cpu", 0)] for x in c.execute(
                    "select created, stats from system_stats where system=? and type=? and created>=? order by created", (r["id"], typ, day))]
                d = details.get(r["id"], {})
                t = st.get("t") or {}
                tk = temp_keys(t)
                out.append({
                    "id": slug(r["name"]), "bid": r["id"], "name": r["name"], "status": r["status"],
                    "updated": utc_ms(r["updated"]), "uptime": info.get("u"),
                    "cpu": st.get("cpu", info.get("cpu")), "ram": [st.get("mu"), st.get("m")], "cache": st.get("mb"),
                    "swap": [st.get("su"), st.get("s")], "disk": [st.get("du"), st.get("d")],
                    # extra drives from the Beszel agent's EXTRA_FILESYSTEMS (the 8TB drive is "Storage"), GB used / total
                    "drives": [{"name": k, "used": v.get("du"), "total": v.get("d")} for k, v in (st.get("efs") or {}).items()],
                    "temp": t.get(tk[0]) if tk else None, "temp_name": temp_name(tk[0]) if tk else None,
                    "load": st.get("la") or info.get("la"),
                    "nics": [{"name": k, "up": v[0], "down": v[1], "total_up": v[2] if len(v) > 2 else None,
                              "total_down": v[3] if len(v) > 3 else None} for k, v in (st.get("ni") or {}).items()],
                    "cpu_model": cpu_short(d.get("cpu")), "cores": d.get("cores"), "threads": d.get("threads"),
                    "kernel": d.get("kernel"), "os": d.get("os_name"), "arch": d.get("arch"), "agent": info.get("v"),
                    "spark": spark,
                })
            out.sort(key=lambda m: m["id"] != "spencer-server")  # the main server first, then the rest by name
            return out
    return cached("systems", 10, load)


def beszel_fresh():
    """True if the Beszel hub has written stats in the last 3 minutes."""
    with closing(db(BESZEL_DB)) as c:
        r = c.execute("select max(created) as m from system_stats where type='1m'").fetchone()
    return bool(r["m"]) and time.time() * 1000 - utc_ms(r["m"]) < 180_000


def beszel_history(bid, rng):
    span, typ = RANGES[rng]
    with closing(db(BESZEL_DB)) as c:
        rows = [(utc_ms(r["created"]), json.loads(r["stats"])) for r in c.execute(
            "select created, stats from system_stats where system=? and type=? and created>=? order by created",
            (bid, typ, since_utc(span)))]
    tk = temp_keys(rows[-1][1].get("t")) if rows else []
    h = {"t": [], "cpu": [], "mem_used": [], "mem_cache": [], "net_up": [], "net_down": [],
         "disk_read": [], "disk_write": [], "load1": [], "load15": [],
         "temps": [{"name": temp_name(k), "values": []} for k in tk]}
    for t, st in rows:
        h["t"].append(t)
        h["cpu"].append(st.get("cpu"))
        h["mem_used"].append(st.get("mu"))
        h["mem_cache"].append(st.get("mb"))
        up, down = bandwidth(st)
        h["net_up"].append(up)
        h["net_down"].append(down)
        rd, wr = disk_io(st)
        h["disk_read"].append(rd)
        h["disk_write"].append(wr)
        la = st.get("la") or [None, None, None]
        h["load1"].append(la[0])
        h["load15"].append(la[2])
        for k, s in zip(tk, h["temps"]):
            s["values"].append((st.get("t") or {}).get(k))
    return h


def beszel_containers():
    with closing(db(BESZEL_DB)) as c:
        return {r["name"]: dict(r) for r in c.execute("select name, cpu, memory, system from containers")}


def beszel_container_history(bid, name, rng):
    span, typ = RANGES[rng]
    t, cpu, mem = [], [], []
    with closing(db(BESZEL_DB)) as c:
        for r in c.execute("select created, stats from container_stats where system=? and type=? and created>=? order by created",
                           (bid, typ, since_utc(span))):
            hit = next((x for x in json.loads(r["stats"]) if x.get("n") == name), None)
            if hit:
                t.append(utc_ms(r["created"]))
                cpu.append(hit.get("c"))
                mem.append(hit.get("m"))
    return {"t": t, "cpu": cpu, "mem": mem}


# ---------------------------------------------------------------- Uptime Kuma

KUMA_KIND = {"http": "HTTP", "keyword": "HTTP keyword", "json-query": "HTTP JSON", "ping": "Ping", "port": "TCP port",
             "gamedig": "Game server", "dns": "DNS", "docker": "Docker container", "push": "Push"}


def kuma_target(m):
    if m["type"] in ("http", "keyword", "json-query"):
        s = m["url"]
        if m["keyword"]:
            s += f' (must contain "{m["keyword"]}")'
        return s
    if m["port"]:
        return f'{m["hostname"]}:{m["port"]}'
    return m["hostname"] or ""


def uptime_pct(up, down):
    return round(up / (up + down) * 100, 2) if up + down else None


def kuma_monitors():
    def load():
        day = int(time.time()) - 86400
        out = []
        with closing(db(KUMA_DB)) as c:
            for m in c.execute("select id, name, type, url, hostname, port, interval, keyword from monitor where active=1 order by name"):
                beats = c.execute("select status, ping, time from heartbeat where monitor_id=? order by time desc limit 30",
                                  (m["id"],)).fetchall()[::-1]
                up, down = c.execute("select coalesce(sum(up),0), coalesce(sum(down),0) from stat_minutely where monitor_id=? and timestamp>=?",
                                     (m["id"], day)).fetchone()
                out.append({
                    "id": m["id"], "name": m["name"], "kind": KUMA_KIND.get(m["type"], m["type"]), "target": kuma_target(m),
                    "interval": m["interval"], "status": beats[-1]["status"] if beats else None,
                    "last": utc_ms(beats[-1]["time"]) if beats else None, "ping": beats[-1]["ping"] if beats else None,
                    "beats": [b["status"] for b in beats], "uptime24": uptime_pct(up, down),
                })
        return out
    return cached("monitors", 10, load)


def kuma_alive():
    with closing(db(KUMA_DB)) as c:
        r = c.execute("select max(time) as m from heartbeat").fetchone()
    return bool(r["m"]) and time.time() * 1000 - utc_ms(r["m"]) < 180_000


def outage_reason(msg):
    if not msg:
        return "Check failed"
    if "packet loss" in msg:
        return "No ping reply"
    if "keyword is not in" in msg:
        return "Expected text not found"
    code = re.search(r"status code (\d+)", msg)
    if code:
        return f"HTTP {code.group(1)}"
    if "timeout" in msg.lower():
        return "Timed out"
    if "EPROTO" in msg or "wrong version number" in msg:
        return "TLS error (HTTPS check on an HTTP port)"
    return msg.strip().splitlines()[0][:140]


def kuma_outages(c, mid, interval, days=30):
    """Runs of failed checks. 'down' = Kuma alerted; 'retrying' = failed checks that recovered before an alert.

    Kuma keeps every check for about two days and only the alert (important) checks after that, so recent runs
    come from all checks and older ones from down -> up alert pairs.
    """
    since, gap, step = since_utc(days * 86400), max(600_000, interval * 5000), interval * 1000
    runs, cur, prev = [], None, None
    for r in c.execute("select status, time, msg from heartbeat where monitor_id=? and time>=? order by time", (mid, since)):
        t = utc_ms(r["time"])
        if cur and prev and t - prev > gap:  # checks missing here; don't let a run stretch across the hole
            cur["end"] = prev + step
            runs.append(cur)
            cur = None
        prev = t
        if r["status"] in (0, 2):
            if cur is None:
                cur = {"start": t, "end": None, "down": False, "checks": 0, "msg": None, "msg_down": False}
            cur["checks"] += 1
            cur["down"] = cur["down"] or r["status"] == 0
            if r["msg"] and (not cur["msg"] or r["status"] == 0 and not cur["msg_down"]):
                cur["msg"], cur["msg_down"] = r["msg"], r["status"] == 0
        elif r["status"] == 1 and cur:
            cur["end"] = t
            runs.append(cur)
            cur = None
    if cur:
        runs.append(cur)
    opened = None
    for r in c.execute("select status, time, msg from heartbeat where monitor_id=? and important=1 and time>=? order by time", (mid, since)):
        t = utc_ms(r["time"])
        if r["status"] == 0:
            opened = (t, r["msg"])
        elif r["status"] == 1 and opened:
            if not any(abs(o["start"] - opened[0]) < 600_000 or o["start"] <= opened[0] <= (o["end"] or t) for o in runs):
                runs.append({"start": opened[0], "end": t, "down": True, "checks": None, "msg": opened[1]})
            opened = None
    runs.sort(key=lambda o: o["start"], reverse=True)
    return [{"start": o["start"], "end": o["end"], "type": "down" if o["down"] else "retrying", "checks": o["checks"],
             "reason": outage_reason(o["msg"])} for o in runs]


def kuma_detail(mid, rng):
    span = RANGES[rng][0]
    now = int(time.time())
    with closing(db(KUMA_DB)) as c:
        m = c.execute("select id, name, type, url, hostname, port, interval, keyword, active from monitor where id=?", (mid,)).fetchone()
        if not m:
            return None
        beats = [dict(b) for b in c.execute("select status, ping, time, msg from heartbeat where monitor_id=? order by time desc limit 100",
                                             (mid,)).fetchall()[::-1]]

        def up_down(table, since):
            return c.execute(f"select coalesce(sum(up),0), coalesce(sum(down),0) from {table} where monitor_id=? and timestamp>=?",
                             (mid, since)).fetchone()

        t, ping, down = [], [], []
        if rng == "1h":
            for b in c.execute("select status, ping, time from heartbeat where monitor_id=? and time>=? order by time", (mid, since_utc(span))):
                t.append(utc_ms(b["time"]))
                ping.append(b["ping"] if b["status"] == 1 else None)
                down.append(0 if b["status"] == 1 else 1)
        else:
            table, bucket = ("stat_hourly", 3600) if rng == "7d" else ("stat_minutely", 600 if rng == "12h" else 1200)
            agg = {}
            for r in c.execute(f"select timestamp, ping, up, down from {table} where monitor_id=? and timestamp>=? order by timestamp",
                               (mid, now - span)):
                k = r["timestamp"] // bucket * bucket
                a = agg.setdefault(k, [0.0, 0, 0])
                a[0] += (r["ping"] or 0) * r["up"]
                a[1] += r["up"]
                a[2] += r["down"]
            for k in sorted(agg):
                s, u, d = agg[k]
                t.append(k * 1000)
                ping.append(round(s / u, 1) if u else None)
                down.append(d)
        pu, pd = c.execute("select coalesce(sum(ping*up),0), coalesce(sum(up),0) from stat_minutely where monitor_id=? and timestamp>=?",
                           (mid, now - 86400)).fetchone()
        res = {
            "id": m["id"], "name": m["name"], "kind": KUMA_KIND.get(m["type"], m["type"]), "target": kuma_target(m),
            "interval": m["interval"], "active": bool(m["active"]),
            "status": beats[-1]["status"] if beats else None, "ping": beats[-1]["ping"] if beats else None,
            "last": utc_ms(beats[-1]["time"]) if beats else None, "avg24": round(pu / pd, 1) if pd else None,
            "uptime24": uptime_pct(*up_down("stat_minutely", now - 86400)),
            "uptime7": uptime_pct(*up_down("stat_hourly", now - 7 * 86400)),
            "uptime30": uptime_pct(*up_down("stat_daily", now - 30 * 86400)),
            "beats": [{"status": b["status"], "ping": b["ping"], "t": utc_ms(b["time"])} for b in beats],
            "history": {"t": t, "ping": ping, "down": down},
            "outages": kuma_outages(c, mid, m["interval"] or 60),
        }
    return res


# ---------------------------------------------------------------- Docker

ANSI = re.compile(r"\x1b\[[0-9;?]*[A-Za-z]")
SECRET = re.compile(r"((?:api[_-]?key|token|password|passwd|secret|authorization)[\"']?\s*[=:]\s*[\"']?)([^\s&\"',;]+)", re.I)


def docker(path, raw=False):
    with urllib.request.urlopen(DOCKER_URL + path, timeout=5) as r:
        data = r.read()
    return data if raw else json.loads(data)


def inspect(cid):
    return cached("inspect:" + cid, 30, lambda: docker(f"/containers/{cid}/json"))


def health_of(status, state):
    if "(healthy)" in status:
        return "healthy"
    if "(unhealthy)" in status:
        return "unhealthy"
    if "health: starting" in status:
        return "starting"
    return "running" if state == "running" else state


def containers():
    def load():
        systems = {s["bid"]: s["id"] for s in beszel_systems()}
        bz = beszel_containers()
        out = []
        for c in docker("/containers/json?all=1"):
            name = c["Names"][0].lstrip("/")
            ins = inspect(c["Id"])
            project = (c.get("Labels") or {}).get("com.docker.compose.project", "")
            b = bz.get(name) or {}
            out.append({
                "name": name, "slug": slug(name), "id": c["Id"][:12], "image": ins["Config"]["Image"], "state": c["State"],
                "health": health_of(c.get("Status", ""), c["State"]), "status": c.get("Status", ""),
                "project": project, "stack": STACKS.get(project, project.replace("-", " ").title() or "Other"),
                "host": systems.get(b.get("system"), "spencer-server"), "bid": b.get("system"),
                "cpu": b.get("cpu"), "mem": b.get("memory"),
                "limit": round(ins["HostConfig"]["Memory"] / 1048576) if ins["HostConfig"].get("Memory") else None,
                "started": utc_ms(ins["State"].get("StartedAt")) if c["State"] == "running" else None,
            })
        order = {s: i for i, s in enumerate(STACK_ORDER)}
        out.sort(key=lambda x: (order.get(x["stack"], 99), x["stack"], x["name"]))
        return out
    return cached("containers", 10, load)


def rollbacks(name, image):
    repo = image.rpartition(":")[0] if ":" in image.split("/")[-1] else image
    out, svc = [], None
    for im in cached("images", 60, lambda: docker("/images/json")):
        for tag in im.get("RepoTags") or []:
            r, _, tg = tag.rpartition(":")
            if r == "homelab-rollback":
                parts = tg.split(".")
                if len(parts) == 3 and parts[1] == name:
                    svc = parts[0]
                    try:
                        label = datetime.strptime(parts[2], "%Y%m%d-%H%M%S").strftime("%b %-d, %-I:%M %p")
                    except ValueError:
                        label = parts[2]
                    out.append({"label": label, "key": parts[2], "size": im.get("Size")})
            elif r == repo and tg.endswith("-rollback"):
                out.append({"label": f"{tg.removesuffix('-rollback')} (manual tag)", "key": "0", "size": im.get("Size")})
    out.sort(key=lambda x: x["key"], reverse=True)
    return out, svc


def demux(raw):
    """Split Docker's multiplexed log stream (8-byte frame headers) into (stream, bytes) chunks."""
    i, out = 0, []
    while i + 8 <= len(raw):
        size = struct.unpack(">I", raw[i + 4:i + 8])[0]
        out.append(("err" if raw[i] == 2 else "out", raw[i + 8:i + 8 + size]))
        i += 8 + size
    return out


def container_logs(cid, tty):
    raw = docker(f"/containers/{cid}/logs?stdout=1&stderr=1&tail=80&timestamps=1", raw=True)
    chunks = [("out", raw)] if tty else demux(raw)
    lines = []
    for stream, data in chunks:
        for line in data.decode("utf-8", "replace").splitlines():
            ts, _, msg = line.partition(" ")
            try:
                t = utc_ms(ts)
            except ValueError:
                t, msg = None, line
            msg = SECRET.sub(r"\1***", ANSI.sub("", msg)).rstrip()
            if msg:
                lines.append({"t": t, "stream": stream, "msg": msg[:400]})
    lines.sort(key=lambda x: x["t"] or 0)
    return lines[-80:]


def health_cmd(test):
    if not test or test[0] == "NONE":
        return None
    return test[1] if test[0] == "CMD-SHELL" else " ".join(test[1:])


def container_detail(cslug, rng):
    c = next((x for x in containers() if x["slug"] == cslug), None)
    if not c:
        return None
    ins = docker(f"/containers/{c['id']}/json")
    hc, st = ins["Config"].get("Healthcheck") or {}, ins["State"]
    ports = [f'{v[0]["HostPort"]} → {k}' for k, v in (ins["NetworkSettings"].get("Ports") or {}).items() if v]
    mode = ins["HostConfig"].get("NetworkMode", "")
    rb, svc = rollbacks(c["name"], ins["Config"]["Image"])
    hlog = (st.get("Health") or {}).get("Log") or []
    try:
        logs, logs_error = container_logs(c["id"], ins["Config"].get("Tty")), None
    except Exception as e:  # noqa: BLE001 - shown on the page
        logs, logs_error = [], str(e)
    return {
        **c,
        "image_id": ins["Image"].split(":")[-1][:12], "created": utc_ms(ins["Created"]),
        "restart": (ins["HostConfig"].get("RestartPolicy") or {}).get("Name") or "no", "restarts": ins.get("RestartCount", 0),
        "ports": ports, "network_mode": mode, "networks": list((ins["NetworkSettings"].get("Networks") or {}).keys()),
        "mounts": [{"src": m.get("Source") or m.get("Name"), "dst": m["Destination"], "rw": m.get("RW", True)} for m in ins.get("Mounts", [])],
        "check": health_cmd(hc.get("Test")), "check_interval": (hc.get("Interval") or 0) // 1_000_000_000 or None,
        "failing": (st.get("Health") or {}).get("FailingStreak"),
        "health_log": [{"t": utc_ms(h.get("Start")), "exit": h.get("ExitCode"), "output": (h.get("Output") or "").strip()[:200]}
                       for h in hlog[-5:]][::-1],
        "workdir": (ins["Config"].get("Labels") or {}).get("com.docker.compose.project.working_dir"),
        "rollbacks": rb, "rollback_svc": svc,
        "logs": logs, "logs_error": logs_error,
        "history": beszel_container_history(c["bid"], c["name"], rng) if c["bid"] else {"t": [], "cpu": [], "mem": []},
    }


# ---------------------------------------------------------------- Minecraft and weather

def _varint(n):
    out = b""
    while True:
        b, n = n & 0x7F, n >> 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


def _recv(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("connection closed")
        buf += chunk
    return buf


def _read_varint(sock):
    n = shift = 0
    while True:
        b = _recv(sock, 1)[0]
        n |= (b & 0x7F) << shift
        shift += 7
        if not b & 0x80:
            return n


def _motd(d):
    if isinstance(d, str):
        return re.sub(r"§.", "", d)
    if isinstance(d, dict):
        return _motd(d.get("text", "")) + "".join(_motd(x) for x in d.get("extra", []))
    return ""


def minecraft():
    def load():
        try:
            with socket.create_connection((HOST_IP, MC_PORT), timeout=3) as s:
                s.settimeout(3)
                host = HOST_IP.encode()
                hs = b"\x00" + _varint(767) + _varint(len(host)) + host + struct.pack(">H", MC_PORT) + _varint(1)
                s.sendall(_varint(len(hs)) + hs + b"\x01\x00")
                _read_varint(s)
                _read_varint(s)
                j = json.loads(_recv(s, _read_varint(s)))
            p = j.get("players") or {}
            return {"online": True, "players": p.get("online", 0), "max": p.get("max", 0),
                    "names": [x.get("name") for x in p.get("sample") or [] if x.get("name")],
                    "version": (j.get("version") or {}).get("name"), "motd": _motd(j.get("description")).strip(),
                    "address": MC_ADDRESS}
        except OSError as e:
            return {"online": False, "error": str(e), "address": MC_ADDRESS}
    return cached("minecraft", 20, load)


WMO = {0: "Clear", 1: "Mostly clear", 2: "Partly cloudy", 3: "Cloudy", 45: "Fog", 48: "Fog", 51: "Light drizzle",
       53: "Drizzle", 55: "Heavy drizzle", 56: "Freezing drizzle", 57: "Freezing drizzle", 61: "Light rain", 63: "Rain",
       65: "Heavy rain", 66: "Freezing rain", 67: "Freezing rain", 71: "Light snow", 73: "Snow", 75: "Heavy snow",
       77: "Snow grains", 80: "Showers", 81: "Showers", 82: "Heavy showers", 85: "Snow showers", 86: "Snow showers",
       95: "Thunderstorm", 96: "Thunderstorm", 99: "Thunderstorm"}


def weather():
    """The header's short version; same fetch as the Weather page, so the two always agree."""
    f = forecast()
    c, now = f["current"], time.time() * 1000
    # header note: only rain that's likely (>= 40%) within the next 12 hours
    nxt = next((w for w in f["rain_windows"] if w["end"] > now and w["start"] < now + 12 * 3600_000 and w["peak"] >= 40), None)
    return {"temp": round(c["temp"]), "text": c["text"], "wind": round(c["wind"]), "humidity": c["humidity"], "place": WEATHER_NAME,
            "next_rain": nxt}


def wmo_group(code):
    """Icon family for a WMO weather code."""
    if code in (0, 1):
        return "clear"
    if code == 2:
        return "partly"
    if code == 3:
        return "cloudy"
    if code in (45, 48):
        return "fog"
    if 71 <= code <= 77 or code in (85, 86):
        return "snow"
    if code >= 95:
        return "storm"
    return "rain"


COMPASS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def rain_windows(t, chance, amount, group):
    """Stretches of rain: hours with a >= 50% chance or >= 0.01 in forecast. One dry hour inside a stretch
    doesn't split it. Times are epoch ms; end is the end of the last wet hour."""
    wet = [i for i in range(len(t)) if (chance[i] or 0) >= 50 or (amount[i] or 0) >= 0.01]
    runs = []
    for i in wet:
        if runs and i - runs[-1][-1] <= 2:
            runs[-1].append(i)
        else:
            runs.append([i])
    out = []
    for r in runs:
        span = range(r[0], r[-1] + 1)
        total = sum(amount[i] or 0 for i in span)
        groups = {group[i] for i in span}
        kind = ("Thunderstorms" if "storm" in groups else "Snow" if "snow" in groups
                else "Light rain" if total < 0.05 else "Rain")
        out.append({"start": t[r[0]], "end": t[r[-1]] + 3600_000, "kind": kind, "peak": max(chance[i] or 0 for i in span),
                    "total": round(total, 2), "hours": len(span)})
    return out


def forecast():
    def load():
        q = urllib.parse.urlencode({
            "latitude": WEATHER_LAT, "longitude": WEATHER_LON, "timezone": "America/New_York", "timeformat": "unixtime",
            "temperature_unit": "fahrenheit", "wind_speed_unit": "mph", "precipitation_unit": "inch",
            "current": "temperature_2m,apparent_temperature,relative_humidity_2m,weather_code,wind_speed_10m,wind_gusts_10m,"
                       "wind_direction_10m,pressure_msl,is_day",
            "hourly": "temperature_2m,apparent_temperature,precipitation_probability,precipitation,weather_code,"
                      "wind_speed_10m,relative_humidity_2m,is_day",
            "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum,"
                     "wind_speed_10m_max,sunrise,sunset,uv_index_max", "forecast_days": 5})
        with urllib.request.urlopen("https://api.open-meteo.com/v1/forecast?" + q, timeout=10) as r:
            j = json.load(r)
        c, d, h = j["current"], j["daily"], j["hourly"]
        groups = [wmo_group(x) for x in h["weather_code"]]
        return {
            "rain_windows": rain_windows([x * 1000 for x in h["time"]], h["precipitation_probability"], h["precipitation"], groups),
            "place": WEATHER_NAME, "updated": c["time"] * 1000,
            "current": {"temp": c["temperature_2m"], "feels": c["apparent_temperature"], "humidity": c["relative_humidity_2m"],
                        "code": c["weather_code"], "text": WMO.get(c["weather_code"], ""), "group": wmo_group(c["weather_code"]),
                        "is_day": bool(c["is_day"]), "wind": c["wind_speed_10m"], "gusts": c["wind_gusts_10m"],
                        "wind_dir": COMPASS[round(c["wind_direction_10m"] / 45) % 8], "pressure": c["pressure_msl"]},
            "days": [{"t": d["time"][i] * 1000, "code": d["weather_code"][i], "text": WMO.get(d["weather_code"][i], ""),
                      "group": wmo_group(d["weather_code"][i]), "high": d["temperature_2m_max"][i], "low": d["temperature_2m_min"][i],
                      "rain_chance": d["precipitation_probability_max"][i], "rain": d["precipitation_sum"][i],
                      "wind": d["wind_speed_10m_max"][i], "sunrise": d["sunrise"][i] * 1000, "sunset": d["sunset"][i] * 1000,
                      "uv": d["uv_index_max"][i]} for i in range(len(d["time"]))],
            # every hour of all 5 days (local midnight to midnight); the page picks out a day or the next 24 hours
            "hourly": {"t": [x * 1000 for x in h["time"]], "temp": h["temperature_2m"], "feels": h["apparent_temperature"],
                       "rain_chance": h["precipitation_probability"], "rain": h["precipitation"],
                       "code": h["weather_code"], "group": groups,
                       "text": [WMO.get(x, "") for x in h["weather_code"]], "wind": h["wind_speed_10m"],
                       "humidity": h["relative_humidity_2m"], "is_day": h["is_day"]},
        }
    return cached("forecast", 900, load)


# ---------------------------------------------------------------- lights (TP-Link Kasa plugs)
# HS103 v5 firmware only speaks KLAP v2: two HTTP handshakes prove both sides know
# sha256(sha1(user) + sha1(password)), then each request is AES-CBC with a counter IV.
# Same scheme as python-kasa's KlapTransportV2. Everything stays on the LAN.

class Klap:
    TTL = 20 * 60   # devices keep a session ~24 h; renew well before that

    def __init__(self, host):
        self.host, self.lock, self.exp = host, threading.Lock(), 0
        self.auth = hashlib.sha256(hashlib.sha1(KASA_USERNAME.encode()).digest()
                                   + hashlib.sha1(KASA_PASSWORD.encode()).digest()).digest()

    def _post(self, path, body, timeout=4):
        r = urllib.request.Request(f"http://{self.host}/app/{path}", data=body, method="POST")
        if self.exp:
            r.add_header("Cookie", self.cookie)
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            return resp.read(), resp.headers.get("Set-Cookie") or ""

    def _handshake(self):
        sha = lambda b: hashlib.sha256(b).digest()  # noqa: E731
        self.exp, ls = 0, secrets.token_bytes(16)
        d, ck = self._post("handshake1", ls)
        rs = d[:16]
        if sha(ls + rs + self.auth) != d[16:48]:
            raise RuntimeError("the plug rejected the Kasa login (check KASA_USERNAME/KASA_PASSWORD)")
        self.cookie = ck.split(";")[0]
        self.exp = time.time() + self.TTL
        self._post("handshake2", sha(rs + ls + self.auth))
        self.key = sha(b"lsk" + ls + rs + self.auth)[:16]
        iv = sha(b"iv" + ls + rs + self.auth)
        self.iv, self.seq = iv[:12], int.from_bytes(iv[-4:], "big", signed=True)
        self.sig = sha(b"ldk" + ls + rs + self.auth)[:28]

    def _send(self, obj):
        from cryptography.hazmat.primitives import padding
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        self.seq += 1
        sb = self.seq.to_bytes(4, "big", signed=True)
        aes = Cipher(algorithms.AES(self.key), modes.CBC(self.iv + sb))
        pad = padding.PKCS7(128).padder()
        enc = aes.encryptor()
        ct = enc.update(pad.update(json.dumps(obj).encode()) + pad.finalize()) + enc.finalize()
        d, _ = self._post(f"request?seq={self.seq}", hashlib.sha256(self.sig + sb + ct).digest() + ct)
        dec, unpad = aes.decryptor(), padding.PKCS7(128).unpadder()
        return json.loads(unpad.update(dec.update(d[32:]) + dec.finalize()) + unpad.finalize())

    def call(self, obj):
        with self.lock:
            for attempt in (0, 1):   # a stale session (plug rebooted, expired) gets one fresh handshake
                try:
                    if time.time() > self.exp:
                        self._handshake()
                    return self._send(obj)
                except Exception:
                    self.exp = 0
                    if attempt:
                        raise


_plugs = {h: Klap(h) for h in KASA_HOSTS}
_lights, _lights_lock = {}, threading.Lock()


def _light_state(host, info):
    return {"id": slug(host), "host": host, "name": info.get("alias") or host,
            "on": bool(info.get("relay_state")), "online": True, "model": info.get("model", ""),
            "since": int(time.time() * 1000) - int(info.get("on_time") or 0) * 1000 if info.get("relay_state") else None}


def poll_light(host):
    try:
        info = _plugs[host].call({"system": {"get_sysinfo": {}}})["system"]["get_sysinfo"]
        st = _light_state(host, info)
    except Exception as e:  # noqa: BLE001
        with _lights_lock:
            old = _lights.get(host, {"id": slug(host), "host": host, "name": host, "on": False})
        if old.get("online", True):
            log(f"lights: {host}: {e}")
        st = {**old, "online": False, "error": str(e)}
    with _lights_lock:
        _lights[host] = st
    return st


def lights_poller():
    while True:
        threads = [threading.Thread(target=poll_light, args=(h,), daemon=True) for h in KASA_HOSTS]
        for t in threads:
            t.start()
        for t in threads:
            t.join(10)
        time.sleep(10)


def lights():
    with _lights_lock:
        return [_lights[h] for h in KASA_HOSTS if h in _lights]


def set_light(lid, on):
    with _lights_lock:
        hosts = [h for h, s in _lights.items() if lid == "all" or s["id"] == lid]
    if not hosts:
        return {"error": "No light with that id."}
    errs = []

    def one(h):
        try:
            res = _plugs[h].call({"system": {"set_relay_state": {"state": 1 if on else 0}}})
            if res.get("system", {}).get("set_relay_state", {}).get("err_code", 0):
                raise RuntimeError(res["system"]["set_relay_state"].get("err_msg", "plug refused"))
        except Exception as e:  # noqa: BLE001
            with _lights_lock:
                errs.append(f"{_lights[h]['name']}: {e}")
        poll_light(h)
    threads = [threading.Thread(target=one, args=(h,), daemon=True) for h in hosts]
    for t in threads:
        t.start()
    for t in threads:
        t.join(12)
    return {"ok": not errs, "error": "; ".join(errs) or None, "lights": lights()}


# ---------------------------------------------------------------- activity (journal + Kuma)

def journal(since):
    cmd = ["journalctl", "-D", JOURNAL_DIR, "-o", "json", "--no-pager", "-q", "--since", f"@{int(since)}",
           "--output-fields=MESSAGE,SYSLOG_IDENTIFIER,_PID"]
    for tag in JOURNAL_TAGS:
        cmd += ["-t", tag]
    out = subprocess.run(cmd, capture_output=True, timeout=30, check=False).stdout
    entries = []
    for line in out.splitlines():
        try:
            j = json.loads(line)
        except ValueError:
            continue
        msg = j.get("MESSAGE")
        if isinstance(msg, list):
            msg = bytes(msg).decode("utf-8", "replace")
        if msg:
            entries.append({"t": int(j["__REALTIME_TIMESTAMP"]) // 1000, "tag": j.get("SYSLOG_IDENTIFIER"),
                            "pid": j.get("_PID"), "msg": msg.rstrip()})
    return entries


def ev(t, sev, cat, src, title, body="", lines=None, link=None, raw=None):
    """One activity event. The id is stable across reloads, so #event-<id> links keep working."""
    eid = hashlib.sha1(f"{src}|{t}|{title}".encode()).hexdigest()[:10]
    return {"id": eid, "t": t, "sev": sev, "cat": cat, "src": src, "title": title, "body": body,
            "lines": lines or [], "link": link, "raw": raw or []}


def raw_of(*entries):
    return [{"t": e["t"], "text": e["msg"]} for e in entries if e]


TITLE_RE = re.compile(r"^(✅|⚠️?|🚨)\s*(?:[\w.-]+:\s*)?(.*)$")


def health_events(es):
    out = []
    for ti in (e for e in es if TITLE_RE.match(e["msg"])):
        sym, text = TITLE_RE.match(ti["msg"]).groups()
        fails, warns, passed, sec = [], [], [], None
        run = sorted((e for e in es if abs(e["t"] - ti["t"]) <= 120_000 and e["pid"] != ti["pid"]), key=lambda e: e["t"])
        for e in run:
            m = e["msg"]
            if m.startswith("FAILURES"):
                sec = fails
            elif m.startswith("WARNINGS"):
                sec = warns
            elif m.startswith("PASSED:"):
                passed, sec = [p.strip() for p in m[7:].split(";") if p.strip()], None
            elif m.lstrip().startswith("- ") and sec is not None:
                sec.append(m.lstrip()[2:])
            elif not m.startswith(" "):
                sec = None
        sev = {"✅": "ok", "🚨": "bad"}.get(sym, "warn")
        body = "; ".join(fails + warns) if fails or warns else f"All {len(passed)} checks passed." if passed else ""
        lines = [{"sev": "bad", "text": x} for x in fails] + [{"sev": "warn", "text": x} for x in warns] + \
                [{"sev": "ok", "text": x} for x in passed]
        out.append(ev(ti["t"], sev, "report", "healthcheck", f"Health report: {text}", body, lines, None, raw_of(ti, *run)))
    return out


def svc_link(svc):
    names = {c["name"]: c["slug"] for c in containers()}
    for n in (svc, f"{svc}_app"):
        if n in names:
            return f"#container-{names[n]}"
    return None


def updater_events(es):
    out, started = [], {}
    for e in es:
        m, t = e["msg"], e["t"]
        head, _, rest = m.partition(": ")
        items = [x.strip() for x in rest.split(";") if x.strip()]
        if m.startswith("UPDATING "):
            started[m.split()[1]] = e
        elif m.startswith("UPDATED "):
            svc = head[8:]
            out.append(ev(t, "info", "update", "updater", f"Updated {svc}", "; ".join(items[:2]), [{"sev": "ok", "text": x} for x in items],
                          svc_link(svc), raw_of(started.pop(svc, None), e)))
        elif m.startswith("AVAILABLE "):
            svc = head[10:]
            out.append(ev(t, "warn", "waiting", "updater", f"Update waiting for you: {svc}",
                          f"{'; '.join(items)}. Run sudo homelab-updater apply {svc}", None, svc_link(svc), raw_of(e)))
        elif m.startswith("FAILED "):
            svc = head[7:]
            out.append(ev(t, "bad", "problem", "updater", f"Update problem: {svc}", rest, None, svc_link(svc), raw_of(started.get(svc), e)))
        elif m.startswith("ROLLEDBACK "):
            svc = m.split()[1]
            out.append(ev(t, "warn", "update", "updater", f"Rolled back {svc}", m, None, svc_link(svc), raw_of(e)))
        elif m.startswith("pull failed for "):
            svc = m[16:]
            out.append(ev(t, "warn", "update", "updater", f"Couldn't download the {svc} update", "It tries again at the next run.", None, None, raw_of(e)))
    return out


def watchdog_events(es):
    out = []
    for e in es:
        m = e["msg"]
        if m.startswith("FIXED "):
            out.append(ev(e["t"], "warn", "problem", "watchdog", f"Watchdog restarted {m[6:]}", "It was down; restarting it fixed it.", None, None, raw_of(e)))
        elif m.startswith("FAILED "):
            key, _, rest = m[7:].partition(": ")
            out.append(ev(e["t"], "bad", "problem", "watchdog", f"Watchdog couldn't fix {key}", rest, None, None, raw_of(e)))
        elif m.startswith("RECOVERED "):
            out.append(ev(e["t"], "ok", "problem", "watchdog", f"{m[10:]} is back up", "", None, None, raw_of(e)))
    return out


def backup_events(es):
    out, done, extra, run = [], None, [], []
    for e in sorted(es, key=lambda e: e["t"]):
        m = e["msg"]
        # a run starts at "players online" (when it warns players first) or at "backup started"
        if m.startswith("players online:") or m.startswith("backup started") and not (run and run[-1]["msg"].startswith("players online:")):
            run = []
        run.append(e)
        if m.startswith("backup done:"):
            done = m
        elif m.startswith("weekly integrity check OK"):
            extra.append({"sev": "ok", "text": "Weekly integrity check passed"})
        elif m.startswith("OK "):
            snap = re.search(r"snapshot (\w+) saved", done or "")
            n, size = re.search(r"snapshots=(\d+)", m), re.search(r"size=(\S+)", m)
            added = re.search(r"Added to the repository: ([\d.]+ \w+)", done or "")
            body = ", ".join(x for x in [f"Snapshot {snap.group(1)} saved" if snap else "Saved",
                                         f"{n.group(1)} snapshots kept" if n else "", f"{size.group(1)} total" if size else ""] if x)
            lines = extra + ([{"sev": "ok", "text": f"Added {added.group(1)} of changes"}] if added else [])
            out.append(ev(e["t"], "ok", "backup", "mc-backup", "Minecraft backup done", body, lines, "#minecraft", raw_of(*run)))
            done, extra, run = None, [], []
        elif m.startswith("FAILED:"):
            out.append(ev(e["t"], "bad", "problem", "mc-backup", "Minecraft backup failed", m[7:].strip(), None, "#minecraft", raw_of(*run)))
            run = []
        elif m.startswith("RESTORED"):
            out.append(ev(e["t"], "info", "backup", "mc-backup", "Minecraft world restored", m, None, "#minecraft", raw_of(*run)))
        elif m.startswith("warning:"):
            out.append(ev(e["t"], "warn", "backup", "mc-backup", "Backup warning", m[8:].strip(), None, "#minecraft", raw_of(e)))
    return out


def fmt_dur(ms):
    s = max(0, ms // 1000)
    if s < 90:
        return f"{s} s"
    if s < 5400:
        return f"{round(s / 60)} min"
    if s < 172800:
        return f"{s // 3600} h {s % 3600 // 60} min"
    return f"{s // 86400} d {s % 86400 // 3600} h"


def kuma_events(since):
    out, downs = [], {}
    with closing(db(KUMA_DB)) as c:
        names = {r["id"]: r["name"] for r in c.execute("select id, name from monitor")}
        for r in c.execute("select monitor_id, status, time, msg from heartbeat where important=1 and time>=? order by time",
                           (since_utc(time.time() - since),)):
            t, mid = utc_ms(r["time"]), r["monitor_id"]
            name = names.get(mid, f"Monitor {mid}")
            raw = [{"t": t, "text": f"{name}: {'DOWN' if r['status'] == 0 else 'UP'}" + (f" - {r['msg'].strip()}" if r["msg"] else "")}]
            if r["status"] == 0:
                downs[mid] = t
                out.append(ev(t, "bad", "problem", "Uptime Kuma", f"{name} is down", outage_reason(r["msg"]), None, f"#monitor-{mid}", raw))
            elif r["status"] == 1 and mid in downs:
                out.append(ev(t, "ok", "problem", "Uptime Kuma", f"{name} is back up", f"Down for {fmt_dur(t - downs.pop(mid))}", None, f"#monitor-{mid}", raw))
    return out


def activity():
    def load():
        since = time.time() - ACTIVITY_DAYS * 86400
        es = journal(since)
        by = {tag: [e for e in es if e["tag"] == tag] for tag in JOURNAL_TAGS}
        events = (health_events(by["homelab-healthcheck"]) + updater_events(by["homelab-updater"]) +
                  watchdog_events(by["homelab-watchdog"]) + backup_events(by["mc-backup"]) + kuma_events(since))
        events.sort(key=lambda e: e["t"], reverse=True)
        return events
    return cached("activity", 60, load)


def activity_summary(events):
    week = time.time() * 1000 - 7 * 86400_000
    waiting, done = {}, set()
    for e in events:  # newest first: an update applied after the "waiting" notice clears it
        if e["title"].startswith("Updated "):
            done.add(e["title"][8:])
        elif e["cat"] == "waiting":
            svc = e["title"].rsplit(": ", 1)[-1]
            if svc not in done and svc not in waiting:
                waiting[svc] = e
    report = next((e for e in events if e["cat"] == "report"), None)
    return {
        "problems": sum(1 for e in events if e["t"] >= week and e["sev"] == "bad"),
        "updates": sum(1 for e in events if e["t"] >= week and e["title"].startswith("Updated ")),
        "waiting": [{"svc": k, "body": v["body"], "t": v["t"], "link": v["link"]} for k, v in waiting.items()],
        "report": {"title": report["title"], "sev": report["sev"], "t": report["t"], "body": report["body"]} if report else None,
    }


# ---------------------------------------------------------------- Minecraft page and console

MC_PROPS = ["motd", "gamemode", "difficulty", "hardcore", "max-players", "white-list", "enforce-whitelist", "online-mode",
            "pvp", "allow-flight", "view-distance", "simulation-distance", "spawn-protection", "level-name"]
JOIN_RE = re.compile(r"^\[(\d\d:\d\d:\d\d)\] \[[^\]]+\]: (\w{2,16}) (joined|left) the game")


def mc_props():
    out = {}
    with open(os.path.join(MC_DIR, "server.properties"), encoding="utf-8") as f:
        for line in f:
            k, sep, v = line.strip().partition("=")
            if sep and k in MC_PROPS:
                out[k] = v
    return [[k, out[k]] for k in MC_PROPS if k in out]


def mc_names(fname):
    try:
        with open(os.path.join(MC_DIR, fname), encoding="utf-8") as f:
            return sorted((x.get("name") or x.get("ip") or "?") for x in json.load(f))
    except (OSError, ValueError):
        return []


def world_size():
    def load():
        total = 0
        for root, _, files in os.walk(os.path.join(MC_DIR, "world")):
            for name in files:
                try:
                    total += os.lstat(os.path.join(root, name)).st_size
                except OSError:
                    pass
        return total
    return cached("world_size", 600, load)


def todays_players():
    """Join/leave lines from today's log, newest first."""
    out = []
    try:
        with open(os.path.join(MC_DIR, "logs", "latest.log"), encoding="utf-8", errors="replace") as f:
            for line in f:
                m = JOIN_RE.match(line)
                if m:
                    out.append({"time": m.group(1), "name": m.group(2), "event": m.group(3)})
    except OSError:
        pass
    return out[::-1]


def minecraft_detail(authed):
    errors = {}
    mon = next((m for m in section(errors, "kuma", kuma_monitors, []) if m["kind"] == "Game server"), None)
    kd = section(errors, "kuma", lambda: kuma_detail(mon["id"], "24h"), None) if mon else None
    backups = [e for e in section(errors, "activity", activity, []) if e["src"] == "mc-backup"][:7]
    return {
        "status": minecraft(), "props": section(errors, "settings", mc_props, []),
        "ops": mc_names("ops.json"), "whitelist": mc_names("whitelist.json"),
        "banned": len(mc_names("banned-players.json")) + len(mc_names("banned-ips.json")),
        "world_size": section(errors, "world", world_size), "today": todays_players(),
        "monitor": {k: kd[k] for k in ("id", "uptime24", "uptime7", "uptime30", "outages")} if kd else None,
        "backups": backups, "authed": authed, "console_ready": bool(CONSOLE_PASSWORD_HASH or CONSOLE_PASSWORD), "bridge": os.path.exists(MC_SOCK),
        "errors": errors,
    }


def console_log(pos, ino):
    """New complete lines of latest.log after byte pos. pos=None: the last ~64 KB. A new file (restart or
    midnight rotation) changes the inode, so the client starts over."""
    path = os.path.join(MC_DIR, "logs", "latest.log")
    st = os.stat(path)
    reset = pos is None or ino != st.st_ino or pos > st.st_size
    start = max(0, st.st_size - 65536) if pos is None else 0 if reset else pos
    with open(path, "rb") as f:
        f.seek(start)
        data = f.read(min(st.st_size - start, 262144))
    cut = data.find(b"\n") + 1 if pos is None and start > 0 else 0
    body = data[cut:]
    end = body.rfind(b"\n") + 1
    return {"pos": start + cut + end, "ino": st.st_ino, "reset": reset,
            "lines": body[:end].decode("utf-8", "replace").splitlines()}


def console_send(cmd):
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.settimeout(8)
            s.connect(MC_SOCK)
            s.sendall((json.dumps({"cmd": cmd}) + "\n").encode())
            data = b""
            while not data.endswith(b"\n"):
                chunk = s.recv(4096)
                if not chunk:
                    break
                data += chunk
        return json.loads(data)
    except (OSError, ValueError):
        return {"ok": False, "error": "The console bridge isn't running on the server. Run: bash ~/Desktop/docker/dashboard/console-bridge/install.sh"}


_sessions, _fails, _auth_lock = {}, {}, threading.Lock()
_dash_sessions = {}   # token -> time of the last real user activity
_term_unlocked = set()   # dashboard session tokens that have also entered the terminal password


def _too_many(key, now):
    with _auth_lock:
        _fails[key] = [t for t in _fails.get(key, []) if now - t < 300]
        return len(_fails[key]) >= 5


def _failed(key, now):
    time.sleep(1)
    with _auth_lock:
        _fails.setdefault(key, []).append(now)


def check_password(stored, password, name):
    try:
        _, n, r, p, salt, want = stored.split(":")
        got = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=int(n), r=int(r), p=int(p),
                             maxmem=128 * 1024 * 1024, dklen=len(want) // 2)
        return hmac.compare_digest(got, bytes.fromhex(want))
    except ValueError:
        log(f"lock: {name} is malformed; run set-password.sh again")
        return False


def check_dashboard_password(password):
    return check_password(DASHBOARD_PASSWORD_HASH, password, "DASHBOARD_PASSWORD_HASH")


def dash_login(ip, password):
    now = time.time()
    if _too_many(("dash", ip), now):
        return None, "Too many wrong passwords. Try again in 5 minutes."
    if not DASHBOARD_PASSWORD_HASH:
        return None, "No dashboard password is set yet. On the server run: bash ~/Desktop/docker/dashboard/set-password.sh"
    if not check_dashboard_password(password):
        _failed(("dash", ip), now)
        return None, "Wrong password."
    tok = secrets.token_urlsafe(32)
    with _auth_lock:
        for k in [k for k, t in _dash_sessions.items() if now - t > LOCK_IDLE_MINUTES * 60]:
            del _dash_sessions[k]
            _term_unlocked.discard(k)
        _dash_sessions[tok] = now
    return tok, None


def dash_authed(tok, touch=False):
    now = time.time()
    with _auth_lock:
        last = _dash_sessions.get(tok)
        if last is None:
            return False
        if now - last > LOCK_IDLE_MINUTES * 60:
            del _dash_sessions[tok]
            _term_unlocked.discard(tok)
            return False
        if touch:
            _dash_sessions[tok] = now
        return True


def term_login(ip, dash_tok, password):
    now = time.time()
    if _too_many(("term", ip), now):
        return "Too many wrong passwords. Try again in 5 minutes."
    if not TERMINAL_PASSWORD_HASH:
        return "No terminal password is set yet. On the server run: bash ~/Desktop/docker/dashboard/set-password.sh terminal"
    if not check_password(TERMINAL_PASSWORD_HASH, password, "TERMINAL_PASSWORD_HASH"):
        _failed(("term", ip), now)
        return "Wrong password."
    with _auth_lock:
        _term_unlocked.add(dash_tok)
    return None


def term_authed(dash_tok):
    if not dash_authed(dash_tok):
        return False
    with _auth_lock:
        return dash_tok in _term_unlocked


def term_bridge(req, timeout=5):
    """Opens a connection to term-bridge and sends the first request line. Returns the socket."""
    s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    s.settimeout(timeout)
    s.connect(TERM_SOCK)
    s.sendall((json.dumps(req) + "\n").encode())
    return s


def read_line(s, limit=4096):
    line = b""
    while not line.endswith(b"\n") and len(line) < limit:
        chunk = s.recv(1)
        if not chunk:
            break
        line += chunk
    return line


def terminal_status(dash_tok):
    out = {"configured": bool(TERMINAL_PASSWORD_HASH), "unlocked": term_authed(dash_tok), "bridge": False, "session": False}
    try:
        with closing(term_bridge({"op": "status"})) as s:
            r = json.loads(read_line(s) or b"{}")
        out["bridge"], out["session"] = bool(r.get("ok")), bool(r.get("session"))
    except (OSError, ValueError):
        pass
    return out


# --- minimal WebSocket server side (RFC 6455), enough for one terminal stream
WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


def ws_read_frame(rfile):
    """Returns (opcode, payload) or None when the browser went away."""
    head = rfile.read(2)
    if len(head) < 2:
        return None
    opcode, masked, n = head[0] & 0x0F, head[1] & 0x80, head[1] & 0x7F
    if n == 126:
        n = struct.unpack(">H", rfile.read(2))[0]
    elif n == 127:
        n = struct.unpack(">Q", rfile.read(8))[0]
    if not masked or n > 1 << 20:   # browsers always mask; anything huge is not a keystroke
        return None
    mask = rfile.read(4)
    data = bytearray(rfile.read(n))
    if len(data) < n:
        return None
    for i in range(n):
        data[i] ^= mask[i & 3]
    return opcode, bytes(data)


def ws_frame(opcode, data):
    n = len(data)
    head = bytes([0x80 | opcode]) + (bytes([n]) if n < 126 else bytes([126]) + struct.pack(">H", n) if n < 65536
                                     else bytes([127]) + struct.pack(">Q", n))
    return head + data


def login(ip, password):
    now = time.time()
    if _too_many(("console", ip), now):
        return None, "Too many wrong passwords. Try again in 5 minutes."
    if not (CONSOLE_PASSWORD_HASH or CONSOLE_PASSWORD):
        return None, "No console password is set. On the server run: bash ~/Desktop/docker/dashboard/set-password.sh console"
    ok = (check_password(CONSOLE_PASSWORD_HASH, password, "CONSOLE_PASSWORD_HASH") if CONSOLE_PASSWORD_HASH
          else hmac.compare_digest(password.encode(), CONSOLE_PASSWORD.encode()))
    if not ok:
        _failed(("console", ip), now)
        return None, "Wrong password."
    tok = secrets.token_urlsafe(32)
    with _auth_lock:
        _sessions[tok] = now + SESSION_DAYS * 86400
    return tok, None


# ---------------------------------------------------------------- API

# ---------------------------------------------------------------- NYC subway trains (served by the trains app)

# The train code (MTA feeds, live map, trip planner) lives in its own app, ~/Desktop/docker/trains (README 3.15).
# The Trains tab still calls /api/trains* here, behind the lock screen, and this forwards them over the "trains" network.
TRAINS_URL = os.environ.get("TRAINS_URL", "http://trains:8400").rstrip("/")
HTTPS_URL = os.environ.get("HTTPS_URL", "")      # the tailnet https address; phones need it for "use my location"
TRAIN_STATIONS = [x for x in os.environ.get("TRAIN_STATIONS", "632,631").split(",") if x.strip()]
TRAIN_PATHS = {"/api/trains", "/api/trains/plan", "/api/trains/geocode", "/api/trains/map", "/api/trains/network", "/api/trains/stations"}


def trains_proxy(path, query):
    """(status, JSON) from the trains app. The dashboard keeps its own default stations and https address."""
    qs = urllib.parse.parse_qs(query)
    if path == "/api/trains" and not qs.get("s", [""])[0]:
        qs["s"] = [",".join(TRAIN_STATIONS)]
    url = TRAINS_URL + path + ("?" + urllib.parse.urlencode({k: v[0] for k, v in qs.items()}) if qs else "")
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            code, body = r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try:
            code, body = e.code, json.loads(e.read() or b"{}")
        except ValueError:
            code, body = e.code, {"error": f"trains app: HTTP {e.code}"}
    except (OSError, ValueError) as e:
        return 502, {"error": f"The trains app isn't answering ({e}). Check: docker ps | grep trains"}
    if path == "/api/trains/stations" and code == 200:
        body["https_url"] = HTTPS_URL                 # "open the secure page" links back to the dashboard, not the app
    return code, body


# ------------------------------------------------------------------ Wattson tab
WATTSON = {"version": 0, "items": [], "state": None}
_wattson_lock = threading.Lock()
WATTSON_KEEP = 20                 # pulled-up items kept (each up to ~600 KB of text)
WATTSON_TEXT = 700_000
WATTSON_IMAGE = 6_000_000         # base64 characters (a ~4.5 MB picture)
WATTSON_IMAGES_KEPT = 4           # older pictures drop their data (pull them up again to see them)
IMMICH_URL = os.environ.get("IMMICH_URL", "").rstrip("/")
IMMICH_API_KEY = os.environ.get("IMMICH_API_KEY", "").strip()
AUDIO_MIMES = {"audio/mpeg", "audio/ogg", "audio/wav", "audio/webm"}
IMAGE_MIMES = {"image/png", "image/jpeg", "image/gif", "image/webp", "image/svg+xml", "image/bmp", "image/x-icon", "image/avif"}
UUID = re.compile(r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}")


def _clip(v, n):
    return str(v)[:n] if v is not None else None


def wattson_show(body):
    kind = body.get("kind")
    if kind == "photos":
        return _wattson_add(_photos_item(body))
    if kind == "image":
        mime, data = body.get("mime"), body.get("data", "")
        if mime not in IMAGE_MIMES or not isinstance(data, str) or len(data) > WATTSON_IMAGE or not re.fullmatch(r"[A-Za-z0-9+/=]*", data):
            return {"error": "Not a picture I can show."}
        item = {"id": secrets.token_hex(4), "at": time.time(), "kind": "image", "mime": mime, "data": data,
                "text": str(body.get("text") or "")[:WATTSON_TEXT], "too_big": bool(body.get("too_big")),
                "project": _clip(body.get("project"), 100), "project_name": _clip(body.get("project_name"), 100),
                "path": _clip(body.get("path"), 500), "name": _clip(body.get("name"), 200), "line": None,
                "bytes": body.get("bytes") if isinstance(body.get("bytes"), int) else None, "lang": "html"}
        return _wattson_add(item)
    if kind == "audio":   # voice samples to compare: [{"label", "note", "mime", "data"}], at most 12, 6 MB in all
        clips, total = [], 0
        for c in (body.get("clips") or [])[:12]:
            if not isinstance(c, dict):
                continue
            mime, data = c.get("mime"), c.get("data", "")
            if mime not in AUDIO_MIMES or not isinstance(data, str) or not re.fullmatch(r"[A-Za-z0-9+/=]*", data):
                continue
            total += len(data)
            if total > WATTSON_IMAGE:
                break
            clips.append({"label": _clip(c.get("label"), 80), "note": _clip(c.get("note"), 300), "mime": mime, "data": data})
        if not clips:
            return {"error": "No sound I can play."}
        title = _clip(body.get("title"), 200) or "Sounds"
        return _wattson_add({"id": secrets.token_hex(4), "at": time.time(), "kind": "audio", "name": title, "title": title,
                             "text": _clip(body.get("text"), 2000), "clips": clips, "project": "wattson",
                             "project_name": "Wattson", "path": f"{len(clips)} clips", "line": None})
    if kind != "file" or not isinstance(body.get("text", ""), str):
        return {"error": "I can show files, pictures, photos and sounds."}
    item = {"id": secrets.token_hex(4), "at": time.time(), "kind": "file",
            "project": _clip(body.get("project"), 100), "project_name": _clip(body.get("project_name"), 100),
            "path": _clip(body.get("path"), 500), "name": _clip(body.get("name"), 200), "lang": _clip(body.get("lang"), 20),
            "text": body.get("text", "")[:WATTSON_TEXT], "binary": bool(body.get("binary")),
            "truncated": bool(body.get("truncated")) or len(body.get("text", "")) > WATTSON_TEXT,
            "bytes": body.get("bytes") if isinstance(body.get("bytes"), int) else None,
            "lines": body.get("lines") if isinstance(body.get("lines"), int) else None,
            "line": body.get("line") if isinstance(body.get("line"), int) and body["line"] > 0 else None}
    return _wattson_add(item)


def _photos_item(body):
    assets = []
    for a in (body.get("assets") or [])[:200]:
        if isinstance(a, dict) and isinstance(a.get("id"), str) and UUID.fullmatch(a["id"]):
            assets.append({"id": a["id"], "type": "VIDEO" if a.get("type") == "VIDEO" else "IMAGE",
                           "taken": _clip(a.get("taken"), 40), "city": _clip(a.get("city"), 80),
                           "duration": _clip(a.get("duration"), 20), "favorite": bool(a.get("favorite"))})
    title = _clip(body.get("title"), 200) or "Photos"
    url = str(body.get("immich_url") or "")
    return {"id": secrets.token_hex(4), "at": time.time(), "kind": "photos", "title": title, "name": title,
            "project": "immich", "project_name": "Immich", "path": f"{len(assets)} items", "line": None,
            "assets": assets, "smart": bool(body.get("smart")),
            "immich_url": url if re.fullmatch(r"https?://[\w.:-]+/?", url) else ""}


def _wattson_add(item):
    with _wattson_lock:
        items = [item] + WATTSON["items"][:WATTSON_KEEP - 1]
        pics = 0
        for it in items:   # keep memory small: only the newest few pictures keep their data
            if (it["kind"] == "image" and it.get("data")) or (it["kind"] == "audio" and it.get("clips")):
                pics += 1
                if pics > WATTSON_IMAGES_KEPT:
                    it["data"], it["dropped"] = "", True
                    if it["kind"] == "audio":
                        it["clips"] = []
        WATTSON["items"] = items
        WATTSON["version"] += 1
    log(f"wattson: showing {item['kind']} {item.get('project')}/{item.get('path')}")
    return {"ok": True, "id": item["id"]}


# talking to Wattson from the page: the page queues a request, Wattson (which only makes outgoing calls) collects
# it with a long poll on /api/wattson/inbox, answers on /api/wattson/reply, and the page collects the answer
_ask = {"queue": [], "replies": {}, "polled": 0.0}
_ask_cv = threading.Condition()
ASK_AUDIO = 2_000_000             # base64 characters: ~45 s of 16 kHz speech


def _queue(req):
    """Put a request on Wattson's inbox: {ok, id}, or an error when he isn't collecting."""
    with _ask_cv:
        if time.time() - _ask["polled"] > 60:
            return {"error": "Wattson isn't connected to the dashboard right now."}
        req["id"] = secrets.token_hex(6)
        req["at"] = time.time()
        _ask["queue"] = [q for q in _ask["queue"] if time.time() - q["at"] < 60][-4:] + [req]
        _ask_cv.notify_all()
    return {"ok": True, "id": req["id"]}


def wattson_record(body):
    """The Record page: one step (list the sets, a set's lines, keep a take, take one back), checked here first."""
    op = body.get("op")
    if op not in ("sets", "lines", "save", "undo"):
        return {"error": "Unknown step."}
    rec = {"op": op}
    try:
        if op in ("lines", "save"):
            rec["set"] = int(body.get("set"))
            if not 0 < rec["set"] < 100:
                raise ValueError
        if op == "save":
            rec["index"] = int(body.get("index"))
            if not 0 <= rec["index"] < 1000:
                raise ValueError
    except (TypeError, ValueError):
        return {"error": "Bad set or line."}
    req = {"record": rec, "phone": True}   # phone: Wattson makes no voice for it
    if op == "save":
        take = body.get("take")
        if not (isinstance(take, str) and 0 < len(take) <= ASK_AUDIO and re.fullmatch(r"[A-Za-z0-9+/=]+", take)):
            return {"error": "That recording didn't come through."}
        req["take"] = take
        rec["mic"] = _clip(body.get("mic"), 80) or ""
    if op == "undo":
        f = str(body.get("file", ""))
        if not re.fullmatch(r"laptop/(?:wake|other)/\d{1,5}\.wav", f):
            return {"error": "Not a recorded clip."}
        rec["file"] = f
    return _queue(req)


def wattson_ask(body, phone=False):
    audio, text = (None, body.get("text")) if phone else (body.get("audio"), body.get("text"))
    if isinstance(audio, str) and audio and len(audio) <= ASK_AUDIO and re.fullmatch(r"[A-Za-z0-9+/=]+", audio):
        req = {"audio": audio}
    elif isinstance(text, str) and text.strip():
        req = {"text": text.strip()[:500]}
    else:
        return {"error": "Say or type something."}
    with _ask_cv:
        if time.time() - _ask["polled"] > 60:
            return {"error": "Wattson isn't connected to the dashboard right now."}
        req["id"] = secrets.token_hex(6)
        req["at"] = time.time()
        if phone or (body.get("quiet") is True and "text" in req):
            req["phone"] = True   # Wattson skips making his voice: the phone reads the text out (and a panel button needs no voice)
            if not phone:
                req["quiet"] = True   # a panel button: Wattson doesn't count it as something asked
        _ask["queue"] = [q for q in _ask["queue"] if time.time() - q["at"] < 60][-4:] + [req]
        _ask_cv.notify_all()
    return {"ok": True, "id": req["id"]}


def wattson_inbox():
    end = time.time() + 25
    with _ask_cv:
        while True:
            _ask["polled"] = time.time()
            _ask["queue"] = [q for q in _ask["queue"] if time.time() - q["at"] < 60]
            if _ask["queue"]:
                return _ask["queue"].pop(0)
            left = end - time.time()
            if left <= 0:
                return None
            _ask_cv.wait(left)


def wattson_reply_in(body):
    rid = str(body.get("id", ""))
    if not re.fullmatch(r"[0-9a-f]{12}", rid):
        return {"error": "bad id"}
    audio = body.get("audio") if isinstance(body.get("audio"), str) and len(body["audio"]) <= 4_000_000 else ""
    with _ask_cv:
        _ask["replies"] = {k: v for k, v in _ask["replies"].items() if time.time() - v["at"] < 300}
        data = body.get("data") if isinstance(body.get("data"), dict) and len(json.dumps(body["data"])) <= 200_000 else None
        _ask["replies"][rid] = {"at": time.time(), "heard": _clip(body.get("heard"), 500) or "",
                                "said": _clip(body.get("said"), 2000) or "", "audio": audio,
                                **({"data": data} if data is not None else {})}   # the Record page's answer
        _ask_cv.notify_all()
    return {"ok": True}


def wattson_reply_out(rid):
    end = time.time() + 25
    with _ask_cv:
        while True:
            r = _ask["replies"].pop(rid, None)
            if r:
                return r
            left = end - time.time()
            if left <= 0:
                return {"pending": True}
            _ask_cv.wait(left)


def wattson_phone(body):
    """The iPhone Shortcut: ask, then wait for the answer (web answers take ~20 s). Always {said: ...} to speak."""
    res = wattson_ask(body, phone=True)
    if "error" in res:
        return {"said": res["error"]}
    end = time.time() + 45
    while time.time() < end:
        r = wattson_reply_out(res["id"])
        if not r.get("pending"):
            return {"said": r.get("said") or "Sorry, I didn't get an answer.", "heard": r.get("heard", "")}
    return {"said": "Sorry, that took too long. Try again in a moment."}


def wattson_asset_ok(aid):
    with _wattson_lock:
        return any(a["id"] == aid for it in WATTSON["items"] if it["kind"] == "photos" for a in it["assets"])


def immich_open(path, headers=None):
    req = urllib.request.Request(IMMICH_URL + "/api" + path, headers={"x-api-key": IMMICH_API_KEY, **(headers or {})})
    return urllib.request.urlopen(req, timeout=30)


def _wattson_panels(body):
    """The three panel dicts, rebuilt value by value: numbers as ints, text as short strings. Whoever holds
    VOICE_TOKEN can post here, and the page must never be handed anything it would show as markup."""
    def num(v):
        return max(0, min(int(v), 10 ** 6)) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0

    def text(v, n=80):
        return v[:n] if isinstance(v, str) else None
    out = {}
    cl = body.get("claude")
    if isinstance(cl, dict):
        days = [{"day": d["day"], **{k: num(d.get(k)) for k in ("heard", "claude", "saved", "learned", "garbled", "calls")}}
                for d in (cl.get("days") if isinstance(cl.get("days"), list) else [])[:14]
                if isinstance(d, dict) and isinstance(d.get("day"), str) and re.fullmatch(r"\d{4}-\d\d-\d\d", d["day"])]
        out["claude"] = {"calls": num(cl.get("calls")), "cap": num(cl.get("cap")), "days": days}
    ls = body.get("lists")
    if isinstance(ls, dict):
        out["lists"] = {k[:30]: [t for t in (text(x) for x in v[:100]) if t]
                        for k, v in list(ls.items())[:12] if isinstance(k, str) and isinstance(v, list)}
    tv = body.get("tv")
    if isinstance(tv, dict):
        out["tv"] = {"set": tv.get("set") is True, "paired": tv.get("paired") is True, "on": tv.get("on") is True,
                     "apps": [t for t in (text(a, 30) for a in (tv.get("apps") if isinstance(tv.get("apps"), list) else [])[:12]) if t]}
    return out


def wattson_state(body):
    def plain(row):   # flat rows of short text and numbers only; "due" and "at" must be numbers
        if not isinstance(row, dict):
            return None
        out = {str(k)[:30]: (v[:300] if isinstance(v, str) else v) for k, v in list(row.items())[:20]
               if v is None or isinstance(v, (str, int, float, bool))}
        num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
        if ("due" in row and not num(row["due"])) or (row.get("at") is not None and not num(row["at"])):
            return None
        if "text" in row and not isinstance(row.get("text"), str):
            return None
        return out
    keep = {k: [r for r in map(plain, body.get(k)[:100]) if r is not None]
            for k in ("timers", "schedules", "recent", "notes") if isinstance(body.get(k), list)}
    keep.update(_wattson_panels(body))   # Claude use, his lists, the TV: shown as panels on the tab
    keep["at"] = time.time()
    with _wattson_lock:
        WATTSON["state"] = keep
    return {"ok": True}


def _meta(it):
    return {k: it.get(k) for k in ("id", "at", "kind", "project", "project_name", "path", "name", "line")}


def wattson_page(item_id=None):
    with _wattson_lock:
        items, state = list(WATTSON["items"]), WATTSON["state"]
    cur = next((it for it in items if it["id"] == item_id), None) if item_id else (items[0] if items else None)
    return {"version": WATTSON["version"], "item": cur, "history": [_meta(it) for it in items], "state": state,
            "now": time.time(), "https_url": HTTPS_URL}


def wattson_version():
    with _wattson_lock:
        items, state = WATTSON["items"], WATTSON["state"] or {}
        latest = _meta(items[0]) if items else None
    now = time.time()
    nxt = sorted((t for t in state.get("timers") or [] if isinstance(t, dict) and (t.get("due") or 0) > now - 60),
                 key=lambda t: t.get("due") or 0)[:2]
    cl = state.get("claude") if isinstance(state.get("claude"), dict) else None
    return {"version": WATTSON["version"], "latest": latest, "next": nxt, "connected": bool(state) and now - state.get("at", 0) < 90,
            "claude": {"calls": cl.get("calls"), "cap": cl.get("cap")} if cl else None}


def section(errors, name, fn, default=None):
    try:
        return fn()
    except Exception as e:  # noqa: BLE001 - one broken source shouldn't blank the whole page
        log(f"{name}: {e}")
        errors[name] = str(e)
        return default


def summary():
    errors = {}
    cfg = section(errors, "config", load_config, {"apps": [], "shortcuts": []})
    machines = section(errors, "beszel", beszel_systems, [])
    monitors = section(errors, "kuma", kuma_monitors, [])
    ctrs = section(errors, "docker", containers, [])
    events = section(errors, "activity", activity, [])
    kuma_up = section(errors, "kuma", kuma_alive, None)
    beszel_up = section(errors, "beszel", beszel_fresh, None)
    by_name = {m["name"].lower(): m for m in monitors}

    apps = []
    for a in cfg.get("apps", []):
        st = "unknown"
        if a.get("check") == "kuma":
            st = {True: "up", False: "down"}.get(kuma_up, "unknown")
        elif a.get("check") == "beszel":
            st = {True: "up", False: "down"}.get(beszel_up, "unknown")
        elif a.get("monitor") and a["monitor"].lower() in by_name:
            st = {1: "up", 0: "down", 2: "pending", 3: "maintenance"}.get(by_name[a["monitor"].lower()]["status"], "unknown")
        apps.append({**a, "state": st})

    problems, warnings = [], []
    for m in machines:
        if m["status"] != "up":
            problems.append(f'{m["name"]} is {m["status"]}')
    for m in monitors:
        if m["status"] == 0:
            problems.append(f'{m["name"]} is down')
        elif m["status"] == 2:
            warnings.append(f'{m["name"]} is failing checks')
    for c in ctrs:
        if c["state"] != "running":
            problems.append(f'{c["name"]} is {c["state"]}')
        elif c["health"] == "unhealthy":
            problems.append(f'{c["name"]} is unhealthy')
    if errors:
        warnings.append("Some data couldn't be loaded")
    level = "bad" if problems else "warn" if warnings else "ok"
    text = {"ok": "All systems normal",
            "warn": f"{len(warnings)} thing{'s' if len(warnings) != 1 else ''} to look at",
            "bad": f"{len(problems)} problem{'s' if len(problems) != 1 else ''}"}[level]
    server = next((m for m in machines if m["id"] == "spencer-server"), machines[0] if machines else None)
    return {
        "now": int(time.time() * 1000),
        "health": {"level": level, "text": text, "items": problems + warnings},
        "uptime": server["uptime"] if server else None,
        "apps": apps, "shortcuts": cfg.get("shortcuts", []), "friend": cfg.get("friend"),
        "machines": machines, "monitors": monitors, "containers": ctrs,
        "minecraft": section(errors, "minecraft", minecraft),
        "weather": section(errors, "weather", weather),
        "lights": lights(),
        "activity": [brief(e) for e in events[:25]],  # the page shows 5, 12 or 25, by screen size
        "waiting": activity_summary(events)["waiting"],
        "errors": errors,
    }


def server_detail(sslug, rng):
    m = next((x for x in beszel_systems() if x["id"] == sslug), None)
    if not m:
        return None
    return {**m, "history": beszel_history(m["bid"], rng),
            "containers": [c for c in containers() if c["host"] == sslug]}


def brief(e):
    return {k: v for k, v in e.items() if k != "raw"} if e else None


def activity_page():
    events = activity()
    return {"events": [brief(e) for e in events], "summary": activity_summary(events), "days": ACTIVITY_DAYS}


def event_detail(eid):
    events = activity()
    e = next((x for x in events if x["id"] == eid), None)
    if not e:
        return None
    same = [x for x in events if x["src"] == e["src"] and x["cat"] == e["cat"]]
    i = same.index(e)
    return {**e, "newer": brief(same[i - 1]) if i > 0 else None, "older": brief(same[i + 1]) if i + 1 < len(same) else None}


STATIC = {"/favicon.svg": ("favicon.svg", "image/svg+xml"), "/favicon.ico": ("favicon.ico", "image/x-icon"),
          "/apple-touch-icon.png": ("apple-touch-icon.png", "image/png"), "/icon-192.png": ("icon-192.png", "image/png"),
          "/icon-512.png": ("icon-512.png", "image/png"), "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
          "/record": ("record.html", "text/html"),   # Wattson's training lines, recorded in the browser (no data in it: the API is locked)
          # xterm.js for the Terminal page, kept in the image (vendor/README) so the page loads no outside code
          "/vendor/xterm.js": ("vendor/xterm.js", "text/javascript"), "/vendor/xterm.css": ("vendor/xterm.css", "text/css"),
          "/vendor/addon-fit.js": ("vendor/addon-fit.js", "text/javascript")}


VOICE_POSTS = {"/api/lights", "/api/wattson/show", "/api/wattson/state", "/api/wattson/reply"}   # all that VOICE_TOKEN may post to


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def cookie(self, name):
        for part in (self.headers.get("Cookie") or "").split(";"):
            k, _, v = part.strip().partition("=")
            if k == name:
                return v
        return None

    def authed(self):
        tok = self.cookie("mcsess")
        with _auth_lock:
            exp = _sessions.get(tok)
        return bool(exp and exp > time.time())

    def dash_ok(self, touch=False):
        return dash_authed(self.cookie("dashsess"), touch)

    def voice_ok(self):
        """The voice assistant's bearer token; good for /api/lights and VOICE_POSTS only."""
        got = (self.headers.get("Authorization") or "").removeprefix("Bearer ").strip()
        return bool(VOICE_TOKEN and got) and hmac.compare_digest(got.encode(), VOICE_TOKEN.encode())

    def phone_ok(self):
        """The iPhone Shortcut's key (PHONE_TOKEN_HASH); good for /api/wattson/phone only. After PHONE_MAX_FAILS wrong
        keys in 10 minutes, every phone request is refused for 10 minutes (12 digits can't be guessed at that rate)."""
        with _auth_lock:
            _phone_fails[:] = [t for t in _phone_fails if time.time() - t < 600]
            if len(_phone_fails) >= PHONE_MAX_FAILS:
                log("wattson: phone route locked for a few minutes (too many wrong keys)")
                return False
        # forgiving about how it was typed on a phone: "Bearer <key>", "bearer<key>", the key alone, or the key with
        # spaces/line breaks from copying it out of the Terminal page (the key itself has none). The key must match exactly.
        got = re.sub(r"\s+", "", self.headers.get("Authorization") or "")
        got = re.sub(r"^bearer:?", "", got, flags=re.I)
        got = re.sub(r"[^0-9]", "", got)   # the key is 12 digits: spaces, dashes or anything else typed around them don't matter
        if not (PHONE_TOKEN_HASH and got) or len(got) > 200:
            names = sorted(k for k in self.headers.keys() if k.lower() not in ("cookie",))
            log(f"wattson: phone key {'too long (' + str(len(got)) + ' characters)' if got else 'missing'}; "
                f"header names sent: {', '.join(names)}")   # names only, never values
            return False
        ok = hmac.compare_digest(hashlib.sha256(got.encode()).hexdigest().encode(), PHONE_TOKEN_HASH.encode())
        if not ok:
            with _auth_lock:
                _phone_fails.append(time.time())
        if not ok:   # a hint for fixing the Shortcut, never the key itself
            log(f"wattson: phone key mismatch ({len(got)} digits after 'Bearer'; it should be 12)")
        return ok

    def locked(self):
        return self.send(401, {"error": "The dashboard is locked.", "locked": True})

    def terminal_ws(self):
        tok = self.cookie("dashsess")
        if not term_authed(tok):
            return self.send(401, {"error": "Unlock the terminal first."})
        # a page on another site can open a WebSocket here too (SameSite=Strict already keeps the cookie off
        # it, but check anyway): the Origin has to be this dashboard
        origin = urllib.parse.urlparse(self.headers.get("Origin") or "")
        same_http = origin.scheme == "http" and origin.netloc == (self.headers.get("Host") or "")
        via_serve = HTTPS_URL and origin.scheme == "https" and origin.netloc == urllib.parse.urlparse(HTTPS_URL).netloc   # tailscale serve
        if not (same_http or via_serve):
            return self.send(403, {"error": "Wrong origin."})
        key = self.headers.get("Sec-WebSocket-Key")
        if (self.headers.get("Upgrade") or "").lower() != "websocket" or not key:
            return self.send(400, {"error": "WebSocket only."})
        q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
        cols = int(q.get("cols", ["80"])[0]) if q.get("cols", [""])[0].isdigit() else 80
        rows = int(q.get("rows", ["24"])[0]) if q.get("rows", [""])[0].isdigit() else 24
        try:
            br = term_bridge({"op": "attach", "cols": cols, "rows": rows})
            first = read_line(br)
        except OSError:
            return self.send(503, {"error": "The terminal bridge isn't running on the server. Run: bash ~/Desktop/docker/dashboard/console-bridge/install.sh"})
        if first != b"ok\n":
            br.close()
            try:
                err = json.loads(first).get("error")
            except ValueError:
                err = None
            return self.send(503, {"error": err or "The terminal bridge refused."})
        accept = base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()
        self.wfile.write(("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                          f"Sec-WebSocket-Accept: {accept}\r\n\r\n").encode())
        self.wfile.flush()
        self.close_connection = True
        ip = self.client_address[0]
        log(f"terminal: opened from {ip}")
        wlock, done = threading.Lock(), threading.Event()

        def to_browser(opcode, data):
            with wlock:
                self.wfile.write(ws_frame(opcode, data))
                self.wfile.flush()

        def pump_out():   # bridge -> browser; also closes the terminal when the dashboard or terminal locks
            br.settimeout(None)
            try:
                while not done.is_set():
                    r, _, _ = select.select([br], [], [], 5)
                    if not term_authed(tok):
                        to_browser(8, struct.pack(">H", 4001) + b"locked")
                        break
                    if r:
                        out = br.recv(65536)
                        if not out:
                            to_browser(8, struct.pack(">H", 4000) + b"session ended")
                            break
                        to_browser(2, out)
            except OSError:
                pass
            finally:
                done.set()
                try:
                    self.connection.shutdown(socket.SHUT_RDWR)   # unblocks the reader below
                except OSError:
                    pass

        t = threading.Thread(target=pump_out, daemon=True)
        t.start()
        try:
            while not done.is_set():
                fr = ws_read_frame(self.rfile)
                if fr is None or fr[0] == 8:
                    break
                op, data = fr
                if op == 9:
                    to_browser(10, data)
                elif op == 2 or (op == 0 and data):
                    br.sendall(b"d" + struct.pack(">I", len(data)) + data)
                elif op == 1:
                    try:
                        c, r = json.loads(data)["resize"]
                        br.sendall(b"r" + struct.pack(">IHH", 4, max(10, min(int(c), 500)), max(4, min(int(r), 200))))
                    except (ValueError, KeyError, TypeError):
                        pass
        except OSError:
            pass
        finally:
            done.set()
            try:
                br.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            t.join(6)
            br.close()
            log(f"terminal: closed from {ip}")

    def immich_pass(self, kind, aid, size):
        """A thumbnail/preview or a video (with Range, so it can seek) from Immich, for an asset Wattson showed."""
        if not (IMMICH_URL and IMMICH_API_KEY):
            return self.send(503, {"error": "Immich isn't set up on the dashboard (IMMICH_URL / IMMICH_API_KEY)."})
        if not UUID.fullmatch(aid) or not wattson_asset_ok(aid):
            return self.send(404, {"error": "Not something Wattson showed."})
        path = (f"/assets/{aid}/thumbnail?size={'preview' if size == 'preview' else 'thumbnail'}" if kind == "photo"
                else f"/assets/{aid}/video/playback")
        rng = self.headers.get("Range")
        try:
            r = immich_open(path, {"Range": rng} if rng and kind == "video" else None)
        except urllib.error.HTTPError as e:
            return self.send(502 if e.code >= 500 else e.code, {"error": f"Immich said {e.code}"})
        except (urllib.error.URLError, OSError) as e:
            return self.send(502, {"error": f"Immich isn't answering: {e}"})
        with r:
            self.send_response(r.status)
            for h in ("Content-Type", "Content-Length", "Content-Range", "Accept-Ranges"):
                if r.headers.get(h):
                    self.send_header(h, r.headers[h])
            self.send_header("Cache-Control", "private, max-age=3600")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            try:
                while True:
                    chunk = r.read(64 * 1024)
                    if not chunk:
                        break
                    self.wfile.write(chunk)
            except (BrokenPipeError, ConnectionResetError):
                pass   # the browser stopped (seeking, closed the video)

    def send(self, code, body, ctype="application/json", headers=None, cache="no-store"):
        data = body if isinstance(body, bytes) else (json.dumps(body, ensure_ascii=False) if ctype == "application/json" else body).encode()
        self.send_response(code)
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.startswith(("text/", "application/json")) else ""))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        rng = urllib.parse.parse_qs(u.query).get("range", ["24h"])[0]
        rng = rng if rng in RANGES else "24h"
        p = u.path
        try:
            if p == "/":
                with open(os.path.join(HERE, "index.html"), "rb") as f:
                    return self.send(200, f.read(), "text/html")
            if p in STATIC:
                name, ctype = STATIC[p]
                with open(os.path.join(HERE, name), "rb") as f:
                    return self.send(200, f.read(), ctype)
            m = re.fullmatch(r"/icons/([a-z0-9-]+)\.svg", p)   # the quick links' icons (icons/README)
            if m:
                try:
                    with open(os.path.join(HERE, "icons", m.group(1) + ".svg"), "rb") as f:
                        return self.send(200, f.read(), "image/svg+xml", cache="max-age=86400")
                except FileNotFoundError:
                    return self.send(404, {"error": "not found"})
            if p == "/ping":
                return self.send(200, "ok", "text/plain")
            if p == "/api/auth/status":
                return self.send(200, {"authed": self.dash_ok(), "configured": bool(DASHBOARD_PASSWORD_HASH),
                                       "idle_minutes": LOCK_IDLE_MINUTES})
            if p == "/api/wattson/inbox" and self.voice_ok():
                req = wattson_inbox()
                return self.send(200, req) if req else self.send(204, b"", "text/plain")
            if p == "/api/lights" and (self.voice_ok() or self.dash_ok()):
                return self.send(200, {"lights": lights()})
            if p.startswith("/api/") and not self.dash_ok():
                return self.locked()
            if p == "/api/summary":
                return self.send(200, summary())
            if p == "/api/activity":
                return self.send(200, activity_page())
            if p == "/api/weather":
                return self.send(200, forecast())
            if p in TRAIN_PATHS:
                return self.send(*trains_proxy(p, u.query))
            if p == "/api/wattson":
                return self.send(200, wattson_page(urllib.parse.parse_qs(u.query).get("id", [None])[0]))
            if p == "/api/wattson/version":
                return self.send(200, wattson_version())
            m = re.fullmatch(r"/api/wattson/reply/([0-9a-f]{12})", p)
            if m:
                return self.send(200, wattson_reply_out(m.group(1)))
            m = re.fullmatch(r"/api/wattson/(photo|video)/([0-9a-f-]{36})", p)
            if m:
                return self.immich_pass(m.group(1), m.group(2), urllib.parse.parse_qs(u.query).get("size", ["thumbnail"])[0])
            if p == "/api/terminal":
                return self.send(200, terminal_status(self.cookie("dashsess")))
            if p == "/api/terminal/ws":
                return self.terminal_ws()
            if p == "/api/minecraft":
                return self.send(200, minecraft_detail(self.authed()))
            if p == "/api/console/log":
                if not self.authed():
                    return self.send(401, {"error": "Unlock the console first."})
                q = urllib.parse.parse_qs(u.query)
                pos, ino = q.get("pos", [""])[0], q.get("ino", [""])[0]
                return self.send(200, console_log(int(pos) if pos.isdigit() else None, int(ino) if ino.isdigit() else None))
            m = re.fullmatch(r"/api/(server|monitor|container|event)/([a-z0-9-]+)", p)
            if m:
                kind, key = m.groups()
                if kind == "event":
                    data = event_detail(key)
                    return self.send(200, data) if data else self.send(404, {"error": f"No activity with that id in the last {ACTIVITY_DAYS} days."})
                data = (server_detail(key, rng) if kind == "server" else
                        kuma_detail(int(key), rng) if kind == "monitor" and key.isdigit() else
                        container_detail(key, rng) if kind == "container" else None)
                return self.send(200, data) if data else self.send(404, {"error": f"No {kind} called {key}"})
            return self.send(404, {"error": "not found"})
        except Exception as e:  # noqa: BLE001
            log(f"{p}: {e!r}")
            return self.send(500, {"error": str(e)})

    def do_POST(self):
        p = urllib.parse.urlparse(self.path).path
        if not (self.headers.get("Content-Type") or "").startswith("application/json"):
            return self.send(415, {"error": "JSON only."})  # plain cross-site form posts can't set this
        voice_post = p in VOICE_POSTS and self.voice_ok()
        try:
            size = max(0, int(self.headers.get("Content-Length") or 0))   # -1 would read until the client hangs up
            cap = (WATTSON_IMAGE + 4 * WATTSON_TEXT if voice_post   # a picture + an SVG's escaped source
                   else ASK_AUDIO + 1000 if p in ("/api/wattson/ask", "/api/wattson/record") and self.dash_ok() else 4096)
            if voice_post and size > cap:
                return self.send(413, {"error": "Too big."})
            body = json.loads(self.rfile.read(min(size, cap)) or b"{}")
        except ValueError:
            body = {}
        ip = self.client_address[0]
        dash_cookie = "dashsess={}; HttpOnly; SameSite=Strict; Path=/; Max-Age={}"
        if p == "/api/auth/login":
            tok, err = dash_login(ip, str(body.get("password", "")))
            if err:
                log(f"lock: failed unlock from {ip}: {err}")
                return self.send(403, {"error": err})
            log(f"lock: dashboard unlocked from {ip}")
            return self.send(200, {"ok": True}, headers={"Set-Cookie": dash_cookie.format(tok, 30 * 86400)})
        if p == "/api/auth/logout":
            with _auth_lock:
                _dash_sessions.pop(self.cookie("dashsess"), None)
                _term_unlocked.discard(self.cookie("dashsess"))
            return self.send(200, {"ok": True}, headers={"Set-Cookie": dash_cookie.format("", 0)})
        if p == "/api/wattson/phone":   # only the phone's key; nothing else gets in this way
            if not self.phone_ok():
                log(f"wattson: refused a phone request from {ip} (bad or missing key)")
                return self.send(403, {"said": "That key isn't right. Check the Wattson shortcut's settings."})
            res = wattson_phone(body)
            log(f"wattson: phone request from {ip}")
            return self.send(200, res)
        if not (self.dash_ok(touch=(p == "/api/auth/active")) or voice_post):
            return self.locked()
        if p == "/api/wattson/show" and voice_post:
            res = wattson_show(body)
            return self.send(400 if "error" in res else 200, res)
        if p == "/api/wattson/state" and voice_post:
            return self.send(200, wattson_state(body))
        if p == "/api/wattson/reply" and voice_post:
            res = wattson_reply_in(body)
            return self.send(400 if "error" in res else 200, res)
        if p == "/api/wattson/ask":
            res = wattson_ask(body)
            if "error" not in res:
                log(f"wattson: {'spoken' if body.get('audio') else 'typed'} request from {ip}")
            return self.send(400 if "error" in res else 200, res)
        if p == "/api/wattson/record":
            res = wattson_record(body)
            if "error" not in res and body.get("op") in ("save", "undo"):
                log(f"wattson: record page {body.get('op')} from {ip}")
            return self.send(400 if "error" in res else 200, res)
        if p == "/api/auth/active":
            return self.send(200, {"ok": True})
        if p == "/api/terminal/login":
            err = term_login(ip, self.cookie("dashsess"), str(body.get("password", "")))
            log(f"terminal: {'unlocked' if not err else 'failed unlock: ' + err} from {ip}")
            return self.send(403, {"error": err}) if err else self.send(200, {"ok": True})
        if p == "/api/terminal/lock":
            with _auth_lock:
                _term_unlocked.discard(self.cookie("dashsess"))
            return self.send(200, {"ok": True})
        if p == "/api/console/login":
            tok, err = login(ip, str(body.get("password", "")))
            if err:
                return self.send(403, {"error": err})
            log(f"console unlocked from {ip}")
            return self.send(200, {"ok": True}, headers={
                "Set-Cookie": f"mcsess={tok}; HttpOnly; SameSite=Strict; Path=/; Max-Age={SESSION_DAYS * 86400}"})
        if p == "/api/console/logout":
            with _auth_lock:
                _sessions.pop(self.cookie("mcsess"), None)
            return self.send(200, {"ok": True}, headers={"Set-Cookie": "mcsess=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0"})
        if p == "/api/console/command":
            if not self.authed():
                return self.send(401, {"error": "Unlock the console first."})
            cmd = str(body.get("cmd", ""))
            res = console_send(cmd)
            log(f"console command from {ip}: {cmd!r} -> {'ok' if res.get('ok') else res.get('error')}")
            return self.send(200 if res.get("ok") else 400, res)
        if p == "/api/lights":
            if not isinstance(body.get("on"), bool):
                return self.send(400, {"error": "Say on: true or on: false."})
            res = set_light(str(body.get("id", "")), body["on"])
            log(f"lights from {ip}: {body.get('id')} -> {'on' if body['on'] else 'off'}{'' if res.get('ok') else ': ' + str(res.get('error'))}")
            return self.send(200 if res.get("ok") else 502, res)
        return self.send(404, {"error": "not found"})


if __name__ == "__main__":
    log(f"dashboard listening on :{PORT}")
    if KASA_HOSTS:
        if not (KASA_USERNAME and KASA_PASSWORD):
            log("lights: KASA_HOSTS is set but KASA_USERNAME/KASA_PASSWORD aren't; the plugs will show offline")
        threading.Thread(target=lights_poller, daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
