# Home Network & Services — Spencer-Server

Notes for future me: what's on the tailnet, what runs on this server, how traffic flows, and how to fix or rebuild things.

**➡ For just the commands, see [COMMANDS.md](COMMANDS.md)**, a cheat sheet grouped by task.

The drive lost power about 22 times a day from install until a faulty Molex-to-SATA power adapter was replaced on 2026-11-23; that dropout corrupted the new filesystem, which was reformatted (nothing irreplaceable was on it). The CPU's turbo was off from 2026-11-23 because the i7-4790K throttled at 100 °C on its stock cooler; a tower cooler went in on 2026-12-16 and turbo is back on (2). The dashboard shows the drive as **Storage** (3.14). Uptime Kuma gained **Immich** (13 monitors). Checked: 0 SATA resets after the adapter swap, the first backup and a test restore (folder identical, Kuma DB integrity ok), Samba `Files` share listed, Immich healthy with CPU caps applied, both new Kuma monitors up. Previously, 2026-11-19 22:30: **Trains split out of the dashboard into its own app** (3.17) at http://192.168.1.179:8400. That adds one container (`trains`), so the server runs **11 containers**. Uptime Kuma monitor **Trains** was added (11 monitors). The dashboard's Trains tab is unchanged and now forwards to the app. Checked: container healthy, `/health` ok, all six train APIs answer directly and through the dashboard (which still answers 401 while locked), Kuma monitor up, PC and phone layouts and the trip flow tested in headless Firefox. Previously, 2026-11-19 03:34 (plus, later that day: **Trains tracker** added to the dashboard, 3.14; dashboard rebuilt and healthy, not yet re-verified end to end): **Tidehold updated** (3.15): seven modes (new Seafarers, Inka and Inka Seafarers; Open Seas renamed Cities & Knights), a contributor note for the other developer and their agents, and an auto-pull timer (`tidehold-autoupdate.timer`) that pulls GitHub `main` every 2 minutes and rebuilds. Checked: all repos in `~/repos` and `~/Desktop/GolfApp` clean and level with GitHub; the container up and `/ping` ok. Previously, 2026-11-16 11:35: **Shared folder with the main PC** (7): Samba share `Shared` = `~/Desktop/Shared`, mapped as drive S: on the Windows PC, replacing `scp`. Checked: three files copied from the PC arrived, `smbd` active on 445 only (139 closed), installed `smb.conf` matches the source, SMB3 with encryption required. Previously, 2026-11-15 20:39: **Tidehold updated** (3.15): standard board-game vocabulary throughout, four modes, a non-affiliation notice, and `INVITE_URL` so "Copy link" gives out the tailnet address. Rebuilt with `docker compose up -d --build`, container up and serving the new page; code is in the private `tidehold` repo (no public copy), and `sync-repos.sh` doesn't touch it. Previously, 2026-11-14 02:50: **Tidehold board game added (3.15)** at http://192.168.1.179:8200: one new container (`tidehold`), so the server runs **12 containers**; Uptime Kuma monitor **Tidehold** added (9 monitors, all up, all on the `home` page) and a **Tidehold** link and stack on the dashboard. Checked: container healthy, `/ping` answers, monitor up, dashboard rebuilt and healthy. Previously, 2026-11-08 19:57: **Dawarich updated 1.21.0 → 1.22.0** by `sudo homelab-updater apply dawarich` (pg_dump in backup `20261108-195607`, updater point check 9,736 → 9,736). Compose unchanged upstream; the `ARCHIVE_ENCRYPTION_KEY` upgrade note doesn't apply (`ARCHIVE_RAW_DATA` not set). After: app healthy, `/api/v1/health` ok, 286 migrations up and none pending, time-zone boundaries loaded (5,968 rows), 11/11 containers up, app RAM ~420 MiB. Previously, 2026-11-05 01:30: **README and network diagram brought up to date with the dashboard** (Dashboard :7576 box, Homarr marked as the old dashboard, 6 Docker networks, 11 containers in the health-check steps). Dashboard features added since 00:15 are listed in 3.14 and the to-dos. Previously, 2026-11-05 00:15: **New dashboard (3.14)** at http://192.168.1.179:7576, built to replace Homarr: servers, Uptime Kuma monitors, containers, Minecraft and 30 days of activity, each with its own detail page, all from real data and no passwords. Two new containers (`dashboard`, `dashboard-docker-proxy`), so the server now runs **11 containers**. Checked: all API endpoints answer, every view renders, both containers healthy. Previously, 2026-10-31 20:40: **08:00 health report reworded** for the phone (3.6): labeled sections in plain words instead of the dense stats lines. Previously, 2026-10-31 20:25: **apt full-upgrade** (34 packages: Docker 29.9.1 → 29.9.2, containerd, compose 5.6.1, kernel 7.0.0-42 installed but not booted; GRUB still pinned to 6.14, reboot pending). The Docker upgrade restarted all containers at 20:17:15–42; Uptime Kuma logged one Dawarich down beat at 20:17:46 (Puma still booting) and it was back on the next check. After: 9/9 containers healthy, all web UIs and Minecraft answering, no pending migrations, 8,702 points, no SATA errors, installed updater matches source. Previously, 2026-10-31 20:15: **Dawarich updated 1.19.0 → 1.20.0** by `homelab-updater apply` (pg_dump + point check: 8,702 → 8,702). 9/9 containers up, health OK. The pending "Redis update" turned out to be a multi-arch index rebuild with an identical amd64 build, so compose (rightly) didn't recreate Redis; the updater now compares this machine's platform build (`docker image inspect --platform`) instead of the index id, so it won't see phantom updates (3.10). Earlier the same day: **Dawarich low-risk auto-updates** (3.10): patch releases and Redis/PostGIS rebuilds now apply on their own, with a pg_dump first and a point-count check (8,702 points) that rolls back if any go missing; minor/major releases still ask. Earlier the same day: **Updater:** "ask" updates (Dawarich, Minecraft) now send a daily low-priority 📦 "Still waiting" reminder at 04:00 to match the 08:00 report, and a stale wait (updated by hand) is cleared (3.10). The report had kept warning about a Redis image rebuild that was only pushed once on 10-29. Earlier the same day: **Docker Containers widget added to Homarr** through a new read-only `docker-proxy` container (3.1), so the server now runs **9 containers**. Proxy lists containers and refuses restarts (403), Homarr healthy. Previously, 2026-10-28 01:35: **Dawarich updated 1.18.1 → 1.19.0** (no compose changes). Database dump taken and test-restored first (3.4). App healthy, all 7,824 points present, 265 migrations, one-time background jobs (cell-tower recheck, country recount) running, 8/8 containers up. Same night: the docs folder was renamed `~/Desktop/Claud` → `~/Desktop/Claude`, and every path, installed service and the healthcheck config were updated. Previously, 2026-10-28 01:00: fixed a VS Code Remote-SSH connection error (stale server files after a VS Code update), turned Copilot off, and noted VS Code's RAM use (7). Previously, 2026-10-28 00:15: VS Code Remote-SSH set up from the main PC over the LAN (7). Check after: no failed system units, 8/8 containers up (Dawarich, Kuma, Redis, ships healthy), all web UIs answering (Homarr, Kuma, Beszel, Dawarich, GolfApp, ships, docs), Minecraft listening on 25565, Tailscale active, the 03:30 backup, 04:00 updater and 08:00 report all succeeded, no SATA errors on 6.14, disk 41 GB of 457 GB. DuckDNS failed 4 times in 2 days out of ~576 runs a day (temporary; the next run 5 minutes later worked). 22 package updates pending. Previously, 2026-10-27 18:00: **Dawarich updated 1.17.0 → 1.18.1** (no compose changes; Redis 7.4 kept). App healthy, all 7,774 points present, background jobs running. Disk cleanup: removed unused Docker images (an old 1.18.0 download, the 1.16.0 rollback copy, the old `homarr-rollback:v2.5.2`, test images) and `~/upgrade-2604`, freeing 7 GB (46 → 39 GB used). Previously, 2026-10-25 12:30: **Dawarich updated 1.16.0 → 1.17.0**. That release folds the background-jobs worker into the app container, so `dawarich_sidekiq` is gone (3.4) and the server now runs **8 containers**. Checked after: app healthy, all 6,917 points and 246 migrations present, embedded jobs running, app RAM ~300 MiB. Previously, 2026-10-20 15:50: **upgraded to Ubuntu 26.04.1 LTS** over SSH. The new 7.0 kernel caused SATA errors and a crash on this board, so the server is **pinned to the 6.14 kernel** (see the Kernel row in 2 and 6). After the fix: SSD SMART passed with 0 errors, packages clean, no damaged files, Docker 29.9.1 and Tailscale 1.104.2 from the `resolute` repos, exit node back on, firewall identical to before, 9/9 containers, all web UIs, Minecraft 26.3 and Plex up, restic check clean, and the health report showed 0 failures. Previously, 2026-10-19 17:00: Ship Tracker added and checked (3.13): container healthy, live NYC feed, map loads with no page errors, Kuma "Ship Tracker" up and on the `home` page (7 monitors, all up). Dawarich is on 1.16.0 with 6,329 points, and its Kuma monitor uses `/api/v1/health`. user@1000 lingering is on (see 6), so it no longer fails on logout. Previously, 2026-10-17 04:55: no failed units, 8/8 containers up, all web UIs answering (Homarr, Kuma, Beszel, Dawarich, Plex, docs :8000, GolfApp :8001), all 5 timers scheduled, and the 03:30 backup and 04:00 updater ran cleanly. Installed scripts and units all match the sources here, including the health check with its new GolfApp check (installed 04:49). Uptime Kuma has 6 monitors, all on the `home` status page and all up (GolfApp and Homarr added to the page that morning, 3.2). The GolfApp service, firewall rules and Homarr tile were added and checked that night (3.12). Still on Ubuntu 25.04 (end of life, see to-dos). Previously, 2026-10-16 16:05, after installing 151 package updates (incl. systemd) and rebooting: kernel 6.14.0-37, no reboot pending, dpkg clean, no failed units. 8/8 containers up (healthchecks healthy), all 5 web UIs answering, Minecraft 26.3 back up via `@reboot`, Plex 1.43.4 active. Exit node active (public IP = Pi), DuckDNS = home IP, rules 5208/5209 re-applied by the dispatcher, forwarding on and redirects off. All 5 timers scheduled (watchdog and DuckDNS already ran cleanly since boot), installed scripts and units match the sources here. Earlier the same day the 03:30 backup, 04:00 updater and 08:00 report (0 failures) all ran on schedule. On 2026-10-15 it rebooted and came back up on its own, and that evening gained the health check, watchdog, DuckDNS, the 6 GB Minecraft heap, the Samsung TV, the Homarr widgets and v2.6.0 update, the auto-updater with rollback, and nightly Minecraft backups with player warnings._

![Network diagram](network-diagram.svg)

**What's in `~/Desktop/Claude`:**
| Path | What |
|---|---|
| `COMMANDS.md` | Command cheat sheet: every homelab command grouped by task (health, maintenance, updates/rollback, backups/restore, Minecraft, DuckDNS, network, Docker, Plex, ntfy, the docs and GolfApp web servers). Its section numbers (§3–§9) are referenced by the diagram's Automation panel, so **if you renumber sections, update the diagram too**. |
| `README.md` | This file. The daily health check also feeds it to Claude as context, so keep it accurate. |
| `network-diagram.svg` | The network diagram: dark mode, and it scales to the browser window. Shows the internet side (Minecraft players, DuckDNS, ntfy), the apartment LAN, the server's services (including the Dashboard :7576, Docs :8000 and GolfApp :8001), the tailnet, numbered paths ①–⑩ with a legend, and an **Automation panel** at the bottom with every timed job (recurring, the nightly 03:30 → 04:00 → 08:00 sequence, and at boot; each card points to its `COMMANDS.md` section, e.g. "→ COMMANDS.md §6"), the **ntfy flow** (⑥): health report, watchdog, updater, backups and Uptime Kuma → ntfy.sh → iPhone app and Homarr widget, and a **Documentation** box (plus a matching "Docs" legend entry) pointing to `COMMANDS.md`, `README.md` and the tool folders. Open it in any browser (see 7 → *Viewing the network diagram*, or COMMANDS.md §13). |
| `healthcheck/` | Sources plus `install.sh` for the daily health check (3.6) and watchdog (3.7). The `.conf` here is a template; the real one is `/etc/homelab-healthcheck.conf`. |
| `duckdns/` | Sources plus `install.sh` for the DuckDNS updater (3.8). |
| `updater/` | Sources plus `install.sh` for the auto-updater and rollback tool (3.10). |
| `mc-backup/` | Sources plus `install.sh` for the nightly Minecraft world backups (3.11). |
| `UPGRADE-26.04.md` | The Ubuntu 25.04 → 26.04.1 LTS upgrade plan, done 2026-10-20, with notes on the kernel 7.0 SATA crash. Keep it until the kernel issue is resolved. |
| `golf-server/` | `golf-serve` (a web server that hides `.git`), unit and `install.sh` for `homelab-golf.service`, which serves a friend's golf app from `~/Desktop/GolfApp` on port 8001 to the LAN and tailnet (3.12). |
| `github/` | `sync-repos.sh` copies this folder, the Docker Compose files and the Minecraft start scripts to two GitHub repos: **`SpencerMaginsky1/homelab-private`** (private; the real files) and **`SpencerMaginsky1/homelab`** (public, linked on the resume; IPs, domains and names swapped for placeholders, with `PUBLIC-README.md` as its front page). It never copies `.env` files or data, blanks the Dawarich signing key, and refuses to commit if a secret or personal detail slips through. The ship tracker goes only to the private repo. After editing docs or scripts, run `~/Desktop/Claude/github/sync-repos.sh` to preview the changes, then `… --push "message"`. The working copies are in `~/repos/`. |
| `pi-routing/` | TV-only exit node (4.1, 4.3): the routing dispatcher source `50-policy-routing` and `tv-only-routing.sh` (`try` with 10-minute auto-undo, `keep`, `undo`, `test`; run with sudo). |
| `docs-server/` | Unit plus `install.sh` for `homelab-docs.service`, the localhost-only web server for this folder (7 → *Viewing the network diagram*). |

---

## 1. Tailscale network (tailnet `tailnet-name.ts.net`)

| Device | Tailscale IP | OS | Role |
|---|---|---|---|
| **spencer-server** (this machine) | `100.64.0.10` | Ubuntu 26.04.1 LTS (kernel 6.14, pinned) | Main server: Minecraft, Plex, Docker services, GolfApp, LAN gateway. **Uses the Pi as its exit node.** |
| **raspberrypi** | `100.64.0.20` | Raspberry Pi OS, Debian 12 "bookworm" (checked 2026-10-27) | **Exit node.** All of this server's internet traffic leaves from its location. WAN IP `198.51.100.20`. Runs a Beszel agent. |
| **spencer** | `100.64.0.30` | Windows | Desktop PC |
| **iphone-15-pro** | `100.64.0.40` | iOS | Phone. Use it to reach the dashboards when away from home. |
| **friend-pc** | `100.64.0.50` | Linux | A node **shared from another account** (`a-friend@`, tailnet `other-tailnet`). Not mine to manage. |

MagicDNS works: `spencer-server`, `raspberrypi` and so on resolve on any tailnet device.

### Public IPs, used to tell which path traffic took
- `198.51.100.20`: the **Pi's** WAN. This is what this server should show (`curl -4 ifconfig.me`).
- `203.0.113.10`: the **home** WAN. If the server shows this, the exit node isn't being used.
- `example.duckdns.org` → **home** WAN (currently `203.0.113.10`), kept current by `duckdns-update` (see 3.8). Check with `getent hosts example.duckdns.org`.

---

## 2. Spencer-Server at a glance

| | |
|---|---|
| Hostname | `Spencer-Server` |
| LAN IP | `192.168.1.179/24` on `enp2s0`, from DHCP. **Reserve this IP on the router.** Lots of things depend on it. |
| Router / LAN gateway | `192.168.1.1` |
| Samsung TV | `192.168.1.153`, Samsung CU7000 65" (Tizen). Plex client: streams straight from `192.168.1.179:32400` over the LAN, allowed by the ufw "plex LAN" rule. **Tunneled through the Pi on purpose**: manual IP, gateway `192.168.1.179`, DNS `8.8.8.8`. **IPv6 is turned off on the router** (the TV has no IPv6 setting). With IPv6 on, the TV's IPv6 traffic bypassed this gateway, so its traffic flipped between the Pi and the home connection. Fixed and checked 2026-10-25: the TV's browser shows the Pi's IP at ifconfig.me. Don't turn IPv6 back on at the router. Plex also discovers it as a DLNA renderer via SSDP. |
| OS | **Ubuntu 26.04.1 LTS** (upgraded 2026-10-20, supported until 2031). Docker and Tailscale come from their `resolute` repos (`/etc/apt/sources.list.d/docker.sources`, `tailscale.sources`). |
| Kernel | **Pinned to `6.14.0-37-generic`** via `GRUB_DEFAULT="Advanced options for Ubuntu>Ubuntu, with Linux 6.14.0-37-generic"` in `/etc/default/grub` (original saved as `grub.bak-2604`), and the 6.14 packages are marked manual so they're never auto-removed. **Why:** 26.04's kernel 7.0 throws SATA "host bus error" exceptions on this board's Intel 9-series AHCI controller (`ata4`, the SSD) and crashed mid-update. 6.14 has 0 errors. **Downside:** 6.14 gets no security updates on 26.04, so fixing 7.0 is a to-do (9). |
| CPU / RAM / Disk | Intel i7-4790K, 15 GiB RAM, system disk 457 GB (PNY CS900 SSD on `ata4`, SMART healthy) |
| Storage drive | **8TB Seagate ST8000DM004** on `ata1`, one ext4 partition (label `storage`, quotas on) at **`/mnt/storage`**, fstab by UUID with `nofail`. The empty folder underneath on the SSD is `chattr +i`, so nothing can write to the SSD if the drive is missing. Powered through a **Molex-to-SATA adapter** (the only power available): the first adapter cut out ~22 times a day (SMART `Power_Cycle_Count` 205 at 222 hours) and corrupted the filesystem; replaced 2026-11-23. **Baseline after the fix: `Power_Cycle_Count` 208, `Power-Off_Retract_Count` 205.** If these climb without reboots, it's power again (6). Device names (`sda`/`sdb`) can swap between boots; always use `/dev/disk/by-id/ata-ST8000DM004-2U9188_ZR16NCRZ`. |
| Cooling | **Tower cooler** (since 2026-12-16; the stock Intel cooler hit 94–100 °C and throttled) on an 88 W i7-4790K. **Turbo is on**: all 8 threads at full load run 4.2 GHz, 74–79 °C, peak 83 °C, no throttling (90 s test, 2026-12-16). `cpu-no-turbo.service` (source `~/Desktop/Claude/cpu-cool/`, max 4.0 GHz) is installed but disabled; `sudo systemctl enable --now cpu-no-turbo` turns turbo off again if it ever runs hot. Heavy containers keep CPU caps (Immich 3 threads each, raised from 1.5). |
| User | `spencer` (in the `sudo` and `docker` groups) |

---

## 3. Services

| Service | URL | Runs as | Location | Auto-start |
|---|---|---|---|---|
| **Dashboard** (custom; replaced Homarr 2026-11-11) | http://192.168.1.179:7576 (3.14) | Docker (2 containers: `dashboard` + read-only `dashboard-docker-proxy`, built locally) | `~/Desktop/docker/dashboard/` | `restart: unless-stopped` |
| **Uptime Kuma** (up/down monitoring) | http://192.168.1.179:3001 | Docker, host network | `~/Desktop/docker/uptime-kuma/` | `restart: unless-stopped` |
| **Beszel** (CPU/RAM/temp/disk/network graphs) | http://192.168.1.179:8090 | Docker hub + agent, host network | `~/Desktop/docker/beszel/` | `restart: unless-stopped` |
| **Dawarich** (location history) | http://192.168.1.179:3000 | Docker (3 containers) | `~/Desktop/docker/docker-compose.yml` | `always` / `unless-stopped` |
| **Minecraft server** | `192.168.1.179:25565` (LAN) · **`example.duckdns.org`** (internet) | Native Java in tmux session `minecraft` | `~/Desktop/MineCraft Server/` | crontab `@reboot` |
| **GolfApp** (friend's golf web app, `a-friend/GolfApp`) | http://192.168.1.179:8001 (3.12) | systemd `homelab-golf.service` (Python `golf-serve`) | `~/Desktop/GolfApp/` (git clone) | systemd |
| **Ship Tracker** (live AIS map of ships around NYC and Long Island) | http://192.168.1.179:8100 (3.13) | Docker (`ships`, built locally) | `~/Desktop/docker/ships/` | `restart: unless-stopped` |
| **Tidehold** (browser board game for friends) | http://192.168.1.179:8200 (3.15) | Docker (`tidehold`, built locally) | `~/repos/tidehold/` | `restart: unless-stopped` |
| **Wattson** (voice assistant: "hey Wattson, turn on the Christmas lights") | no web page; logs `journalctl --user -u wattson -f` (3.21) | systemd user service `wattson.service` (Python, faster-whisper) | `~/repos/voice-assistant/` | systemd user (lingering) |
| **Trains** (NYC subway arrivals, live map, trip planner) | http://192.168.1.179:8400 · https://spencer-server.tailnet-name.ts.net:8401 (3.17) | Docker (`trains`, built locally) | `~/Desktop/docker/trains/` | `restart: unless-stopped` |
| **Docs** (this folder: README, COMMANDS, diagram) | http://localhost:8000 via SSH tunnel (7) | systemd `homelab-docs.service` (Python, localhost only) | `~/Desktop/Claude/` | systemd |
| **Plex** | http://192.168.1.179:32400/web | snap `plexmediaserver` | `~/Desktop/Plex_Server/` | snap service |
| SSH | port 22 | system | | system |
| **Immich** (photos and videos, phone backup) | http://192.168.1.179:2283 (3.19) | Docker (4 containers: `immich_server`, `immich_machine_learning`, `immich_postgres`, `immich_redis`) | `~/Desktop/docker/immich/`, photos in `/mnt/storage/photos` | `restart: always` |
| Samba | port 445, shares `Shared` = `~/Desktop/Shared` (7, "Shared folder with the main PC") and `Files` = `/mnt/storage/files/spencer` (3.19) | system `smbd` | `~/Desktop/Claude/samba/` → `/etc/samba/smb.conf` | system |

Over Tailscale, replace `192.168.1.179` with `spencer-server` or `100.64.0.10`.
Dawarich only accepts the hostnames listed in its `APPLICATION_HOSTS` setting: `localhost, 127.0.0.1, 192.168.1.179, 100.64.0.10`.

### Automation at a glance
| When | What | Section |
|---|---|---|
| Every 5 min | `duckdns-update`: keeps `example.duckdns.org` on the home IP | 3.8 |
| Every 15 min | `homelab-watchdog`: restarts what doesn't restart itself | 3.7 |
| **03:30** | `mc-backup`: live Minecraft world backup (5-min player warning if anyone is online) | 3.11 |
| **04:00** | `homelab-updater`: auto-updates Kuma and Beszel; auto-applies low-risk Dawarich updates; 📦 asks about Minecraft and major Dawarich releases; pulls GolfApp from GitHub | 3.10, 3.12 |
| **05:00** | `homelab-backup`: full-server backup to the 8TB drive + second copy of the Minecraft backups | 3.18 |
| **08:00** | `homelab-healthcheck`: daily ✅/⚠️/🚨 report to ntfy (Claude summary on problems) | 3.6 |
| Continuous | Uptime Kuma checks every 60 s and pushes down/up alerts | 3.2 |

All times are New York time. Every push goes to the same private ntfy topic, and the dashboard's Activity page (3.14) shows the same events straight from the system journal, going back 30 days.

### 3.1 Homarr (retired 2026-11-11)
- Replaced by the custom dashboard (3.14, :7576). Containers `homarr` and `docker-proxy` and the `br-homarr` network were removed, along with the image and its updater rollback copies. It's no longer in the updater, health check, watchdog, Uptime Kuma or ufw.
- **Archive:** `~/Desktop/docker/_retired/homarr-2026-11-11/` holds `compose.yml`, `.env` (`SECRET_ENCRYPTION_KEY`, needed to decrypt the saved integrations) and `appdata/` (board, integrations). To bring it back: move the folder back to `~/Desktop/docker/homarr`, `docker compose up -d`, then re-add the `br-homarr` ufw rules and the updater, health check, watchdog and Kuma entries (see git history in `homelab-private`). Delete the archive once you're sure you won't want it.
- Its link in the dashboard's top bar was removed from `config.json` the same day. The "VS Code (Server)" tile it had is already a dashboard shortcut.

### 3.2 Uptime Kuma (monitoring)
- Image `louislam/uptime-kuma:2`, `network_mode: host`, data in `./data` (SQLite).
- Current monitors:

| Monitor | Type | Target |
|---|---|---|
| Minecraft Server | GameDig (Minecraft) | `127.0.0.1:25565` |
| Exit Node - Pi Reachable | Ping | `100.64.0.20` |
| Exit Node - Traffic via PI | HTTP keyword | `https://ifconfig.me/ip` must contain `198.51.100.20` |
| Dawarich | HTTP | `http://127.0.0.1:3000/api/v1/health` (changed 2026-10-19) |
| GolfApp | HTTP | `http://127.0.0.1:8001` (added 2026-10-17) |
| Ship Tracker | HTTP | `http://127.0.0.1:8100/health` (added 2026-10-19; goes down if the ship feed stops, not only the page) |
| Tidehold | HTTP | `http://127.0.0.1:8200/ping` (added 2026-11-14) |
| Trains | HTTP | `http://127.0.0.1:8400/health` (added 2026-11-19; goes down if no MTA feed answers) |
| Immich | HTTP | `http://192.168.1.179:2283/api/server/ping` (added 2026-11-23) |

- Status page: **`/status/home`**. It has all 14 monitors (Wattson added 2026-12-11; Dashboard and Plex added 2026-11-05; Homarr removed 2026-11-11; Tidehold added 2026-11-14; Trains 2026-11-19; Immich and MET capture 2026-11-23). **When you add a monitor, also add it to this status page** to keep it complete.
- Because it uses host networking, local services are checked at `127.0.0.1`.
- If the Pi's ISP changes its WAN IP, "Traffic via PI" will go red. Update the keyword when that happens.
- **Notifications:** "Phone (ntfy)" is on for **all monitors** and is "Default enabled", so new monitors get it too. It uses the same private topic as the health check (see 3.6). It pushes once when a monitor goes **down** (after 3 failed checks, about 3 min, because retries = 2) and once when it comes back **up**. It's silent while healthy. Test it from Settings → Notifications → Phone (ntfy) → Test.

### 3.3 Beszel (system metrics)
- **Hub** (`henrygd/beszel`, host network, :8090) and **agent** (`henrygd/beszel-agent`, host network).
- The local agent talks to the hub over a **Unix socket**, `./beszel_socket/beszel.sock`, so no TCP port is opened. In the Beszel UI, the system's host field is `/beszel_socket/beszel.sock`.
- The agent has the Docker socket mounted read-only, so it shows per-container CPU and RAM. CPU temperatures come from `coretemp`.
- `.env` holds `BESZEL_KEY`, the hub's **public** key (not secret). The hub's private key is `beszel_data/id_ed25519`.
- **Raspberry Pi agent:** installed as a binary systemd service on the Pi (`beszel-agent`), port **45876**. The hub reaches it over Tailscale at `100.64.0.20:45876`. The Pi has **no firewall** (ufw isn't installed). Logs: `journalctl -u beszel-agent` on the Pi.

### 3.4 Dawarich
- Compose project `docker` in `~/Desktop/docker/` with app, redis and postgis. Since 1.17.0 the background jobs (Sidekiq) run **inside `dawarich_app`** (`SIDEKIQ_EMBEDDED: 'true'`, `WEB_CONCURRENCY: '0'`, 2 job threads, 1 CPU). There is no `dawarich_sidekiq` container any more: don't add it back. Network `docker_dawarich` (172.18.0.0/16).
- Monitored by an Uptime Kuma HTTP monitor.
- **Health URL:** `http://127.0.0.1:3000/api/v1/health` (returns `{"status":"ok"}`). Since 1.16.0, `/` redirects to the sign-in page, so the updater, the 08:00 health check and the Uptime Kuma monitor use the health URL (changed 2026-10-19).
- **Extra database dumps** before risky updates: `docker exec dawarich_db pg_dump -U postgres -d dawarich_development -Fc > ~/dawarich-backups/dawarich-<version>-<date>.dump` (owner-only, ~8 MB). Restore into an empty database with `pg_restore`. A dump of 1.15.3 (6,174 points, 2026-10-07 → 2026-10-18) was taken on 2026-10-19 before the 1.16.0 update. A dump of 1.16.0 (6,917 points, 2026-10-06 → 2026-10-22) was taken on 2026-10-25 before 1.17.0, along with the old compose file (`docker-compose-1.16.0.yml`). A dump of 1.17.0 (7,774 points) was taken on 2026-10-27 before 1.18.1, along with `docker-compose-1.17.0.yml`. A dump of 1.18.1 (7,824 points, 2026-10-07 → 2026-10-28) was taken on 2026-10-28 before 1.19.0, along with `docker-compose-1.18.1.yml`, and test-restored into a scratch database (all points present). **1.19.0 has a migration that can't be rolled back** (geofence events kept after their place is deleted), so a rollback from it needs that dump restored. The previous version's image is kept as `freikin/dawarich:1.18.1-rollback` (the 1.16.0 and 1.17.0 ones were removed). **To roll back by hand:** set the `image:` line to that tag and run `docker compose up -d`. A database written by a newer version may need the matching dump restored. 1.18 runs one-time background jobs (Areas become Places, visits are re-detected) that a rollback doesn't undo.

### 3.5 Minecraft
- `java -Xms4G -Xmx4G -XX:+UseG1GC -XX:+AlwaysPreTouch -jar server.jar nogui`. The heap was cut from 8 GB to 6 GB on 2026-10-15 (sized for a peak of 5 players on vanilla), then to **4 GB** on 2026-11-11 because less is needed for now. Backups of the old scripts: `start.sh.bak-8G`, `start.sh.bak-6G`. `AlwaysPreTouch` claims about 4.5 GB at startup, so RAM use is flat from the start rather than creeping up for days.
- Started at boot by **crontab**: `@reboot sleep 30 && /bin/sh "/home/spencer/Desktop/MineCraft Server/minecraftServer.sh"` (full path: `~` doesn't expand inside quotes). That script creates the tmux session `minecraft` and runs `start.sh`.
- Console: `tmux attach -t minecraft`. Detach with `Ctrl-b` then `d`. Don't press Ctrl-C, which stops the server.
- `server.properties` has `enable-status=true`, which the Uptime Kuma GameDig monitor relies on.
- ufw allows port 25565.
- **How players connect:**
  - **Friends on the internet** use **`example.duckdns.org`**. The DNS name points at the home IP (3.8), and the **router port-forwards TCP 25565** to `192.168.1.179`. Replies leave via the home WAN thanks to rule 5209 (4.3).
  - **On the home LAN**, use **`192.168.1.179`**. Connecting to the DuckDNS name from inside only works if the router supports NAT loopback.
- **Backups:** nightly at 03:30, live, keeping up to 17 restore points (7 daily / 4 weekly / 6 monthly). Online players get a 5-min warning and a 10 s countdown. Restore with `sudo mc-backup restore` (see **3.11**).
- **Updates:** new stable releases are **not** applied automatically. You get a 📦 push; apply with `sudo homelab-updater apply minecraft` (0 players online; friends must update their game too). See **3.10**.
- **Auto-restart:** the watchdog (3.7) restarts Minecraft within about 15 min if the process dies. **Before stopping it on purpose,** run `touch ~/.homelab-maintenance` (remove it afterwards). Otherwise the watchdog will start it again.

### 3.6 Daily health check (ntfy)
- **Added 2026-11-23:** the 8TB drive (fails if `/mnt/storage` isn't mounted, warns over 85% / fails over 95% full, SMART health and sectors) and the full-server backup's age (3.18), shown as "🗄️ 8TB drive" and in the 💾 Backups line.
- Runs **every day at 08:00 New York time** from the systemd timer `homelab-healthcheck.timer`. `Persistent=true`, so if the server was off at 8:00 it runs at the next boot. Source files are in `~/Desktop/Claude/healthcheck/`.
- **Checks:**
  - **System:** disk usage, free RAM, load, CPU temperature, failed systemd units, SSD SMART health, recent reboot, pending updates, and **reboot required** (`/var/run/reboot-required`, with the packages that need it).
  - **Network:** Tailscale up, exit node online, public IP is the Pi's `198.51.100.20`, rules 5208/5209, IP forwarding, ICMP redirects off, ufw active, gateway NAT rule, router ping, DNS, and **`example.duckdns.org` resolves to the current home IP** (home IP looked up via `curl --interface 192.168.1.179`; the stats line shows `Home: <ip>`).
  - **Tailnet:** Pi ping, Pi's Beszel agent port.
  - **Services:** every Docker container running and healthy, web UIs (Uptime Kuma, Beszel, Dawarich, Plex), GolfApp on :8001 (⚠️ warning only, not a failure), Plex service, Minecraft tmux session and port, and any Uptime Kuma monitor that is currently down.
  - **Automation:**
    - the **Minecraft backup** (warns if the last good one is over 26 h old, fails over 72 h or if it never succeeded)
    - **updater activity** from its own history file: updated in the last 24 h (including GolfApp GitHub pulls), waiting for your approval, on hold, or failed, plus a ⚠️ if a GitHub pull failed
    - anything the **watchdog** restarted or failed to fix in the last 24 h
  - **Message format** (made easier to read 2026-10-31): the title says `✅ all good`, `⚠️ N things to look at` or `🚨 N problems, N warnings`. On problems, Claude's plain-English explanation comes first, then **Needs fixing:** / **Heads up:** lists, then six labeled lines: 🖥️ Server (uptime, disk, RAM, CPU temp and % busy), 🌐 Internet (through the Pi? Minecraft address correct?), 🧩 Apps (containers, Kuma checks, Minecraft), 💾 Backups, 🆙 Updated overnight, 📦 Ubuntu updates. Raw IPs and load averages are left out of the phone message but still go to Claude. A waiting update shows the exact `apply` command.
- **Pushes:**
  - **All good:** one "✅ all checks passed" push with stats.
  - **Warnings:** a ⚠️ push at priority 4.
  - **Failures:** a 🚨 push at priority 5. Claude Code (headless, `--model haiku`, **all tools disabled**) reads the report plus this README and writes a short "what's wrong, likely cause, first fix" summary. If Claude is unavailable, the raw list is sent instead.
- **Files:**
  - `/usr/local/bin/homelab-healthcheck` (the script)
  - `/etc/homelab-healthcheck.conf` (root-only: topic, expected IPs, disk)
  - `/etc/systemd/system/homelab-healthcheck.{service,timer}`
- **Commands:**
  - Run now (sends a push): `sudo systemctl start homelab-healthcheck`
  - Preview without sending: `sudo homelab-healthcheck --dry-run`
  - Next run time: `systemctl list-timers homelab-healthcheck.timer`
  - Logs: `journalctl -u homelab-healthcheck -n 50`
- **To update after editing the source:** run `sudo bash ~/Desktop/Claude/healthcheck/install.sh`. It doesn't overwrite an existing `/etc` config.
- **If the Pi's WAN IP changes,** update `EXPECTED_EXIT_IP` in `/etc/homelab-healthcheck.conf`, and also the Uptime Kuma keyword.
- **New Docker containers and new Uptime Kuma monitors are picked up automatically.**

### 3.7 Watchdog (auto-restart, every 15 min)
- `homelab-watchdog.timer` runs `/usr/local/bin/homelab-watchdog` every 15 minutes, as root. **It doesn't use Claude.** It only fixes what doesn't fix itself:

| Problem | Why nothing else handles it | Watchdog action |
|---|---|---|
| Minecraft not running | It only starts at boot (crontab `@reboot`) | Waits 60 s, then sends `cd … && ./start.sh` into tmux session `minecraft`, creating the session if needed |
| Minecraft running but port 25565 not answering for 2 runs | — | **Alert only.** Never killed automatically, because that could damage the world |
| Docker, Tailscale or Plex in systemd state **failed** | systemd gave up after its start limit | `systemctl reset-failed` + `start` |
| Plex active but `/identity` not answering for 2 runs | Hangs aren't crashes | `systemctl restart` Plex |
| Beszel running but web UI dead for 2 runs | They have no Docker healthcheck | `docker restart` |
| Any container **unhealthy** for 2 runs | Docker never restarts unhealthy containers | `docker restart` |

- **Left alone on purpose:**
  - services that are stopped (inactive) and containers that are exited, because those were stopped deliberately
  - crashes, which Docker and systemd restart by themselves
  - the firewall, routing and disks, which the daily report covers
- **Pauses itself** while `/run/homelab-updating` exists. The updater (3.10) and `mc-backup restore` (3.11) set it while they deliberately stop services, so the watchdog doesn't "fix" them mid-job.
- **Limits:** at most **3 restart attempts per service per 6 h**. After that it sends one 🚨 "limit reached" push and stops trying. It skips its first 10 minutes after a boot, and runs never overlap (`flock`).
- **Pushes** (same ntfy topic) are sent only when something changes:
  - **🔧 "X was down, restarted"** (priority 4) when a fix works.
  - **🚨 "restart didn't help"** (priority 5), sent once per incident, when a fix fails.
  - **✅ "X is back up"** when it later recovers.
- **Maintenance mode:** `touch ~/.homelab-maintenance` pauses all repairs. This is useful before stopping Minecraft or Plex on purpose. Remove it with `rm ~/.homelab-maintenance`. It's ignored once it's older than 24 h, so it can't be forgotten forever.
- **Commands:**
  - Preview without changing anything: `sudo homelab-watchdog --dry-run`
  - Logs: `journalctl -t homelab-watchdog`
  - State (strike counters, attempts): `/var/lib/homelab-watchdog/`
- The **8 AM daily report** lists anything the watchdog restarted (⚠️) or failed to fix (🚨) in the previous 24 h.

### 3.8 DuckDNS: `example.duckdns.org` (Minecraft address for friends)
- **Friends join with `example.duckdns.org`** (port 25565 is the default), so the home IP changing no longer matters.
- Set up 2026-10-15 and verified: the name resolves to `203.0.113.10`, and `api.mcsrvstat.us` sees the server online (26.3) at that name. The account is on duckdns.org, where you signed in and claimed the subdomain `example`.
- `taken.duckdns.org` was already taken by someone else.
- **It must point at the HOME IP, not the Pi.** This server's traffic normally exits via the Pi (`198.51.100.20`), so a normal DuckDNS update would register the wrong IP. `duckdns-update` binds its request to the LAN IP (`curl --interface 192.168.1.179`), so rule 5209 sends it out the home WAN and DuckDNS sees the home IP (`203.0.113.10` at setup).
- **Files:**
  - `/usr/local/bin/duckdns-update`
  - `duckdns-update.{service,timer}`, which runs 2 min after boot and then every 5 min
- **Logs:** run `journalctl -t duckdns`. It's quiet when nothing changes, and logs "updated …" when the home IP changes or "FAILED" on errors.
- The **daily health check** fails if `example.duckdns.org` doesn't match the current home IP.

### 3.9 Plex
- snap `plexmediaserver` (1.43.x), web UI at http://192.168.1.179:32400/web. Claimed by the Plex account.
- **Library folder:** `~/Desktop/Plex_Server/Movies`. It was **empty** as of 2026-10-15, and will move to a new drive (see to-dos). The snap can read under `/home`. A drive mounted under `/mnt` or `/media` may need the snap's `removable-media` permission (`sudo snap connect plexmediaserver:removable-media`).
- **Samsung TV** (`192.168.1.153`, CU7000) uses the Plex app and streams directly over the LAN (see 2). It uses this server as its gateway, but Plex is LAN-to-LAN, so the tunnel isn't involved.
- **Remote Access (outside home) probably won't work:** plex.tv sees this server's public IP as the **Pi's** (`198.51.100.20`, because of the exit node), so a router port-forward at home won't line up. Away from home, use the Plex app over Tailscale instead. That also needs the optional Tailscale ufw rule in the to-dos.
- **Jellyfin is not installed.** On 2026-10-15 the Jellyfin TV app froze on its logo because there was no Jellyfin server. The decision was to use Plex.
- **Sizing for a future library** (a 2-hour film):
  - 720p: about 1–3 GB
  - 1080p WEB-DL: about **4–8 GB**
  - 1080p x265: about 2–4 GB
  - 1080p remux: about 20–40 GB
  - 4K WEB-DL: about 15–25 GB
  - 4K remux: about 50–80 GB

  With about 350 GB usable on the SSD, that's roughly 55–60 movies at 1080p, or about 115 using x265.
- **CPU:** transcoding (converting on the fly for a device that can't play the file directly) takes about 1 core per 1080p stream on the i7-4790K. Avoid 4K files unless the TV supports 4K, so it can play them without transcoding.

### 3.10 Updates: `homelab-updater` (daily 04:00) and `homelab-rollback`
- `homelab-updater.timer` runs daily at **04:00 New York time** (`Persistent=true`). Results show in the 8 AM report. **It doesn't use Claude.**

| Service | Policy | What happens when a new version appears |
|---|---|---|
| Uptime Kuma, Beszel (hub + agent) | **auto** | Backup, update, health check, push **🆙 "Updated X: old → new"** |
| Dawarich (app, redis, postgis) | **auto if low-risk, else ask** | **Applied automatically** (🆙 push "automatic: low-risk"): Dawarich patch releases (`1.19.0 → 1.19.1`) and rebuilds of the pinned `redis:7.4-alpine` / `postgis:17-3.5-alpine` images. **Asks first** (📦 "Update available", then a low-priority 📦 "Still waiting" each 04:00 until applied): minor/major releases (`1.19 → 1.20`; these have changed containers before, e.g. 1.17.0 removed sidekiq) and any version it can't parse (`-rc`, missing label). **Every Dawarich update** (automatic or `sudo homelab-updater apply dawarich`) first takes a `pg_dump` into the backup folder (`dawarich.dump`, restore with `pg_restore`) and aborts if that fails, counts location points before and after, and **rolls back automatically if any are missing**. The 🆙 push shows the before → after point count |
| Minecraft (vanilla, stable releases only, no snapshots) | **ask** | Push 📦. Apply with `sudo homelab-updater apply minecraft`. It refuses while players are online (use `--force` to override). **Players must update their game to the same version.** |
| Plex | snap (updates itself about 4×/day) | The updater only notices the change and pushes 🆙 with the rollback command |
| GolfApp (`~/Desktop/GolfApp`) | **git** | Fast-forward pull of `main` from GitHub, run as `spencer`. Low-priority 🆙 push listing the new commits. **Skipped** (logged, nothing lost) if the clone is on another branch or has uncommitted edits. A failed pull sends ⚠️ and the 8 AM report warns. No backup or rollback, because GitHub is the source of truth. Pull now: `sudo homelab-updater apply golfapp`. See 3.12 |
| Ubuntu packages | unattended-upgrades (security) | The daily report flags pending updates and "reboot required" |

- **Every update** (auto or approved):
  1. Pauses the watchdog (`/run/homelab-updating`).
  2. **Stops the service and backs up its data:** bind dirs or Docker volumes for stacks; for Minecraft, the world plus jar plus settings (about 3.6 GB, which takes a few minutes).
  3. Tags the running images as `homelab-rollback:<svc>.<container>.<timestamp>`.
  4. Updates and **waits for it to be healthy:** all containers running or healthy and the web UI answering. For Minecraft, the port is up and the log shows the new version (up to 10 min for the world conversion).
  5. **If it's unhealthy, it rolls back automatically** (🚨/↩️ push).
  6. Keeps the last **3** backups per service (**2** for Minecraft) in `/var/backups/homelab/<svc>/<YYYYmmdd-HHMMSS>/` (root-only).
  - Minecraft downloads come straight from Mojang and are **SHA1-verified**.
- **Rollback:** `sudo homelab-rollback <svc>` restores the **latest backup's data plus the previous version**, then puts the service **on hold** so tomorrow's run doesn't redo the same update. Resume with `sudo homelab-updater unhold <svc>`.
  - A specific backup: `sudo homelab-rollback <svc> <YYYYmmdd-HHMMSS>`.
  - ⚠️ A rollback restores data **as of the update**. For Minecraft that means **anything built since the update is lost**; for Dawarich, any location points recorded since.
  - For Plex it runs `snap revert` plus `snap refresh --hold`.
- **Commands:**
  - Status (versions, holds, backups): `sudo homelab-updater status`
  - What's out of date (pulls images, changes nothing running): `sudo homelab-updater check`
  - Update one thing now: `sudo homelab-updater apply <svc>`. `--force` re-runs the whole backup and update even when it's current, which is a good way to test.
  - Logs: `journalctl -t homelab-updater`. The 8 AM report reads the updater's own history file, `/var/lib/homelab-updater/history.log` (`timestamp|message`), so test runs with a different state dir never count as real events.
- **Tested 2026-10-15** on Uptime Kuma:
  - A forced update (backup 617 KB, healthy in 11 s).
  - A manual rollback (data plus image restored, healthy in 10 s, hold and unhold).
  - A simulated failed update, which **rolled back automatically**.
  - The Minecraft download of 26.3 was SHA1-verified and byte-identical to the installed jar.

### 3.11 Minecraft world backups: `mc-backup` (restic, nightly 03:30)
- **What:** a **live, deduplicated** snapshot of `world/` plus `server.properties`, `whitelist.json`, `ops.json`, `banned-*.json` and `start.sh`, taken every night at **03:30 New York time** (`mc-backup.timer`, `Persistent=true`). That's before the 04:00 updater.
- **Player warning:** if anyone is online at 03:30, players get a gold chat message *"[Backup] Server backup in 5 minutes. You may notice a brief lag spike…"*. Then there's a **10-second countdown** on the action bar, then *"Backing up now"*, and afterwards *"Backup complete - thanks for your patience!"*. With nobody online it backs up immediately. `sudo mc-backup now` skips the warnings.
- **Live, so no downtime:** it sends `save-off` and `save-all flush` to the console, waits for *"Saved the game"*, takes the snapshot, then **always** sends `save-on` again (even if something fails). Saving is paused for about 20 s and players aren't disconnected.
- **Retention:** 7 daily, 4 weekly and 6 monthly restore points (`restic forget --prune` after each run). On **Sundays** it also runs an integrity check that reads 10% of the data.
- **Size:** much smaller than the world, because restic compresses the empty padding inside region files.
  - Tested 2026-10-15: the 3.52 GiB world was stored as **1.22 GiB**. The first backup took 23 s.
  - A second backup took 6 s and added **2 KB**.
  - Expect a few GB in total even after months.
- **Repository:** `/var/backups/minecraft-restic` (root-only, **on the same SSD**). This protects against griefing, corruption and bad updates, **not** against the SSD dying. Add the new drive as a second copy when it arrives (to-dos).
- **Commands:**
  - Restore points: `sudo mc-backup list`
  - Back up now: `sudo mc-backup` (warns online players 5 min ahead), or `sudo mc-backup now` (immediate, no warnings)
  - **Restore:** `sudo mc-backup restore latest`, or `sudo mc-backup restore <ID>` with an ID from `list`. It asks you to type `restore`, then:
    1. Warns players in chat, then stops the server.
    2. Restores into a temp folder and checks it.
    3. **Moves the current world aside** to `world.before-restore-<time>` (nothing is deleted; remove that folder yourself once you're happy).
    4. Starts the server and pushes ♻️.
    - The watchdog is paused during a restore.
  - Integrity: `sudo mc-backup check`. Size: `sudo mc-backup stats`. Logs: `journalctl -t mc-backup`.
- **Alerts:**
  - A failed backup sends a 🚨 push.
  - The 8 AM report shows `MC backup: Xh ago · snapshots=N size=…`. It warns if the last good backup is over 26 h old, and fails if it's over 72 h or has never succeeded.
- **Tested 2026-10-15** (sandbox repository, live server):
  - The `save-off` → flush → `save-on` sequence was confirmed in the server log.
  - Restoring to a temp folder gave **3,276 files, 3.52 GiB in 16 s, with 0 differences from the live world** and ownership preserved.
  - A bug where the include path didn't match was found and fixed in that test.
- **Separate from the updater's backups:** `homelab-updater apply minecraft` takes its own one-off full archive before a version upgrade (3.10).

### 3.12 GolfApp (friend's golf web app)
- **What:** Caddie Voice, a single-file web app (`index.html`) from **`a-friend/GolfApp`** on GitHub, owned by a friend. `SpencerMaginsky1` is a collaborator with push access. The friend's live copy is on Netlify; this server only runs a local copy for viewing and testing.
- **Runs as** `homelab-golf.service`: `/usr/local/bin/golf-serve` (Python's web server, but it **never serves hidden paths like `.git` and never lists folders**) on **port 8001, all interfaces**, as `spencer`, read-only, started at boot. Sources and installer: `~/Desktop/Claude/golf-server/`.
- **Open it at** http://192.168.1.179:8001 on the home LAN (PC, phone on Wi-Fi), or http://spencer-server:8001 from any tailnet device (iPhone away from home). ufw allows 8001 **only from the LAN and tailscale0** (4.4). The router doesn't forward it, so it's **not on the internet**. Plain HTTP, so once the app gains GPS, phones will block location here (GPS needs HTTPS). Test GPS on the Netlify site, or add HTTPS on the tailnet later with `tailscale serve`.
- **Clone:** `~/Desktop/GolfApp`, with git identity set repo-locally to the GitHub noreply address. GitHub login: `gh auth status` (account `SpencerMaginsky1`, HTTPS via the gh credential helper).
- **Kept current automatically** by the 04:00 updater (3.10). The web server reads the files directly, so a pull is live on :8001 straight away with no restart.
- **Working on it:** pull first, use a **branch plus pull request**, and never push to `main`, because every push to `main` goes live on the friend's Netlify site. The repo's own `CLAUDE.md` has the friend's rules: test before pushing (Indian Island → Start round → next hole → End round, no page errors) and write commit messages as a summary line plus bullets. Leave the clone on `main` with no uncommitted edits when you're done, or the nightly pull skips it.
- **Monitoring:** Uptime Kuma HTTP monitor "GolfApp" (down/up pushes, on the `home` status page), and a ⚠️ in the 08:00 health check if it isn't answering. The watchdog does **not** restart it; systemd restarts it only if it crashes.
- **Commands:** `systemctl status homelab-golf` · `sudo homelab-updater apply golfapp` (pull now) · `journalctl -t homelab-updater | grep golfapp`.

### 3.13 Ship Tracker (live AIS map, added 2026-10-19)
- **What:** a live map of ships around New York City and Long Island (position, heading, speed, type, destination), from the free **Open Waters AIS** feed (openwaters.io; aisstream.io until it closed on 2026-12-31). There's no radio on this server; the data comes over the internet.
- **Open it at** http://192.168.1.179:8100, or http://spencer-server:8100 over Tailscale.py`) holds one websocket to Open Waters (`/v1/stream`, no key or account; the free tier allows 2 streams, 20 messages/s, personal use only), keeps each ship's latest report for 60 min, and serves the map (`index.html`, Leaflet plus Esri dark tiles), `/api/ships` (JSON), `/health` and `/ping`. Ship type and destination arrive about every 6 min, so new ships show as "Other / unknown" at first. Ships are kept in memory only; after a restart the feed replays the ones it already knows, so the map refills at once.
- **Coverage:** the free feed only has ships that volunteer receivers hear. Coverage is good from NYC through western Long Island (both shores, to about Port Jefferson) and offshore, but there's almost nothing for eastern Long Island (Peconic, Montauk, the eastern Sound). The map's **"Open this view on MarineTraffic ↗"** button (added 2026-10-19) opens MarineTraffic at the same spot and zoom for those areas. It's only a link; MarineTraffic's data is paid and can't be pulled into this map. A local USB AIS receiver would fill the gap (not set up).
- **Files:** `~/Desktop/docker/ships/`: `app.py`, `index.html`, `Dockerfile`, `compose.yml`, `.env.example`, and `.env` (owner-only; holds `BBOX`; the old `AISSTREAM_API_KEY` line is unused). Nothing to back up except `.env`; ships are kept in memory only.
- **Area:** `BBOX=south,west,north,east` in `.env`. Currently `39.90,-74.30,41.35,-71.50` (widened 2026-10-19): all of Long Island and Long Island Sound up to the Connecticut shore, from Newark Bay out past Montauk and Block Island, and south to the offshore shipping lanes off the Jersey Shore. The first NYC-only box was `40.45,-74.30,40.88,-73.70`. After changing it, run `docker compose up -d` in that folder.
- **Container:** `ships` (image `homelab-ships:local`, python 3.13-alpine): read-only, no capabilities, non-root, 128 MB memory cap, Docker healthcheck on `/ping`.
- **Feed history:** aisstream.io stalled from 2026-12-19 and shut down for good on 2026-12-31, so the app moved to Open Waters that day. Reports carry the time the ship sent them, and the map and `/health` use that time, so replayed old reports can't look live. If the feed goes silent with the socket open, the app reconnects after `FEED_IDLE_SEC` (default 120 s) and logs `no data for 120s ... (stalled feed)`; if that repeats every few minutes, check https://status.openwaters.io, since nothing here needs restarting. Open Waters loses its AISHub source on 2027-01-01: on 2026-12-31 about 160 to 195 ships in our box came from volunteer receivers and the rest from AISHub, so expect fewer ships after that. Tests: `test_app.py` (run command in its header). Rollback image: `homelab-ships:rollback-20261231` (the old aisstream version, which has no feed).
- **Monitoring:** Uptime Kuma "Ship Tracker" checks `/health`, which returns 503 if the feed is disconnected or no ship report has arrived for 15 min. It's on the `home` status page. The 08:00 health check covers it through its "every container healthy" check.
- **Updates:** **not** handled by `homelab-updater` (it's built locally). Refresh the base image now and then: `cd ~/Desktop/docker/ships && docker compose build --pull && docker compose up -d`.
- **Commands:** `docker logs ships` (feed connects and errors) · `curl -s localhost:8100/health`.

### 3.14 Dashboard (custom, added 2026-11-05)
- **Storage meter (2026-11-23):** the Spencer-Server card, its detail tiles and its Disk panel show the 8TB drive as **Storage** (`0.0 / 7.4 TB` style, yellow at 85%, red at 95%), from the Beszel agent's `efs` stats (`drives` in `/api`).
- **What:** one page with the servers, Uptime Kuma monitors, Docker containers, Minecraft and recent activity, plus quick links. Clicking a server, monitor or container opens a detail page with history graphs (1 h / 12 h / 24 h / 7 days); "See all" opens 30 days of activity, and each activity message opens its own page (`#event-<id>`: full report, raw journal lines, a copy button for any `sudo` command in it, links to the related monitor/container and the older/newer message of the same kind). Built to replace Homarr (3.1).
- **On a PC** (1001 px and wider, since 2026-12-31): the page fills the screen edge to edge and top to bottom (big screens show 6 trains each way and up to 25 activity messages), the sections are a sidebar on the left under the top bar, and Home keeps only the quick links, Servers, Trains, Lights and Activity. Containers and Uptime have their own pages (`#containers`, `#uptime`). A red badge in the sidebar ("1 down", "off") says when something on a tab needs a look, since those cards aren't on Home. Narrower windows and phones still show every card on Home.
- **A friend's tab** (`#friend`, 2026-12-31): the `friend` part of `config.json` (`name`, `links`, `monitors` by their Uptime Kuma names) moves a friend's links and monitors off Home and the Uptime page to their own tab; on a phone it's the last link in Shortcuts. The header's counts and the alert banner still include them.
- **Quick-link icons:** `icon` in `config.json` names a file in `icons/` (without `.svg`; sources in `icons/README`); a link without one shows `glyph`, or the first two letters of its name. A new icon file needs an image rebuild. The dot on a server link's icon is its Uptime Kuma status.
- **Layout tests:** `test_layout.py` (a real browser with a made-up API; the run command is in its header). Rollback image: `homelab-dashboard:rollback-20261231` (its `config.json` is `config.json.bak-20261231`).
- **On a phone** the same address switches to a phone layout by itself (bottom tab bar: Home, Servers (pops up a picker for spencer-server or raspberrypi), Weather, Minecraft, Terminal (added 2026-11-11), Activity; container cards; swipeable links). Safari's Share → **Add to Home Screen** (or Chrome's "Add to Home screen") installs it as a full-screen app with the dashboard icon (`manifest.webmanifest`).
- **Trains** (added 2026-11-19; **moved into its own app the same night, 3.17**): a **Trains** card on the home page (next three trains each way at the first saved station) and a **Trains** tab (`#trains`: planner, live map, saved stations), unchanged. The train code now lives in the trains app; `app.py` forwards the tab's `/api/trains*` calls to it over the `trains` Docker network (`TRAINS_URL`), behind the lock screen as before, and keeps its own default stations (`TRAIN_STATIONS`) and https address. If the trains app is down, the tab shows "The trains app isn't answering".
- **Open it at** http://192.168.1.179:7576, or http://spencer-server:7576 over Tailscale, or **https://spencer-server.tailnet-name.ts.net** (added 2026-11-19: `sudo tailscale serve --bg --https=443 http://127.0.0.1:7576`, tailnet only, Let's Encrypt certificate that Tailscale renews; browsers only share location with https pages, so the trip planner's 📍 button needs this address, and the iPhone home-screen icon should point here). Links to the other apps always use plain http (they don't speak https), and the terminal's WebSocket accepts this https origin (`HTTPS_URL` in `compose.yml`). Links on the page use whatever address you opened it with, so they work over Tailscale too. **One address for home and away (2026-11-19):** the iPhone home-screen icon points at **http://spencer-server:7576** with Tailscale's *Connect On Demand* on, so the same icon works on home Wi-Fi (Tailscale connects directly over the LAN) and away. Home-screen icons remember one address, and the lock-screen login is per address, so re-add the icon and sign in once after changing it. HTTPS (`tailscale serve`) was considered and skipped: traffic is already WireGuard-encrypted, and it needs Serve enabled in the Tailscale admin console and publishes the machine name in public certificate logs.
- **Where the data comes from** (all read-only and no passwords, except the Minecraft console and the Lights card below):

| Data | Source |
|---|---|
| Servers, history graphs, per-container CPU/RAM | Beszel's SQLite database (`../beszel/beszel_data`, mounted read-only). Ranges map to Beszel's 1 m / 10 m / 20 m / 120 m records |
| Monitors, response times, uptime %, outages | Uptime Kuma's SQLite database (`../uptime-kuma/data`, read-only). Kuma keeps every check for ~2 days, then only alerts plus hourly/daily rollups |
| Container state, health, settings, logs, rollback images | Its own `dashboard-docker-proxy` (`CONTAINERS=1`, `IMAGES=1`, `POST=0`) on an internal network only the dashboard can reach |
| Activity | The system journal (`homelab-healthcheck`, `homelab-updater`, `homelab-watchdog`, `mc-backup`) via `journalctl` (container gets the `adm` group), plus Kuma's down/up alerts |
| Minecraft | A server-list ping to `192.168.1.179:25565` |
| Weather for **Murray Hill, NYC** (40.7479, -73.9757; `WEATHER_*` in `compose.yml`). Click it in the header for current conditions, a 5-day forecast and the next 24 hours; click a day for its hour-by-hour page (`#weather-day-0`…`4`). **Rain timing:** hours with ≥ 50% chance or ≥ 0.01 in are grouped into windows (one dry hour doesn't split a window), listed as "When it'll rain", shown on each day card, and shaded on the graphs; windows peaking under 40% are labeled "Possible". The header adds "rain 2 PM" / "rain until 5 PM" when likely rain (≥ 40%) is within 12 hours | Open-Meteo (no key), fetched every 15 min |

- **Link dots** come from the Uptime Kuma monitor with the same name. Plex shows a hollow dot (not monitored) until a Kuma monitor named **Plex** exists. The docs server isn't linked because it only listens on localhost.
- **Files:** `~/Desktop/docker/dashboard/`: `app.py` (Python; one apt package, `python3-cryptography`, for the lights), `index.html`, `Dockerfile` (Ubuntu 26.04, so `journalctl` matches the host's systemd), `compose.yml`, `config.json` (links and shortcuts; edit, then `docker compose restart`). Nothing to back up; it stores no data of its own.
- **Updates:** **not** handled by `homelab-updater` (built locally). After a base-image refresh or a code change: `cd ~/Desktop/docker/dashboard && docker compose build --pull && docker compose up -d`. If Beszel or Kuma change their database layout in an update, a section shows "Couldn't load …" at the top; the rest of the page keeps working.
- **Monitoring:** the 08:00 health check covers it through "every container healthy", and the Uptime Kuma monitor **Dashboard** checks `/ping` every 60 s (added 2026-11-05).
- **Commands:** `docker logs dashboard` · `curl -s localhost:7576/api/summary | jq .health`.
- **Minecraft page and console** (`#minecraft`, added 2026-11-05): status, players, ops/whitelist, settings, backups, plus a **live console**: the server log (`logs/latest.log`, folder mounted read-only) and a command box.
  - **How commands get in:** the container never touches tmux. It writes one JSON line to a Unix socket (`run/mc-console.sock`, group `adm`, mode 0660), and **`mc-console-bridge`**, a systemd **user** service running as spencer, types it into the `minecraft` tmux session with `tmux send-keys -l` (the same way mc-backup and the updater do). It refuses multi-line or over-256-character input, and refuses everything unless a `java` process is in the tmux pane's foreground job (checked with `ps -t <pane tty>`, not tmux's pane name, which shows `sh` because `start.sh` doesn't `exec` Java), so a stopped server's shell prompt can never receive a command.
  - **Install / update the bridge:** `bash ~/Desktop/docker/dashboard/console-bridge/install.sh` (no sudo). Status and the list of sent commands: `systemctl --user status mc-console-bridge` · `journalctl --user -u mc-console-bridge`. The dashboard also logs each command: `docker logs dashboard | grep 'console command'`.
  - `stop`, `op`, `deop`, `ban`, `ban-ip`, `kill` and `whitelist off` ask for confirmation first. After `stop`, the watchdog (3.7) starts the server again within 15 minutes.
- **Terminal** (`#terminal`, added 2026-11-11): a real shell on Spencer-Server **as spencer** in the browser (xterm.js, so colors, `htop`, `nano`, tab-completion and copy/paste work), starting in `~/Desktop/Claude`. A **Terminal** card on Home links to it and shows whether a session is running. On a phone there's a row of extra keys (Esc, Tab, Ctrl+C/D/L, arrows, and since 2026-12-07 **Scroll**, PgUp, PgDn). **Scroll** is an on/off button for tmux's scroll mode (on = Ctrl+B [, off = q, back at the prompt); PgUp/PgDn turn it on by themselves, and none of the three bring up the phone keyboard. The bridge starts the session with `assume-paste-time 0` (only the `dashboard` session), because tmux otherwise ignores key bindings that arrive bunched together, which happens when the network delivers two taps at once; real pastes still work since xterm.js sends them bracketed. **Copy and paste on a phone** (2026-12-07): the phone's own long-press Select / Copy / **Paste** work anywhere on the terminal, keyboard up or down. On touch screens the rendered rows (xterm.js draws real text) are made a `contenteditable` field and become the input instead of xterm's hidden 1-character textarea (while that had the keyboard the phone wouldn't select anything else, and it was too small to long-press for Paste). Every edit is cancelled and sent to the shell (`beforeinput` → text, Enter, Backspace; `paste` → xterm's bracketed paste; a hardware keyboard's arrows/Tab/Esc/Ctrl+letter via keydown), so typing never changes what xterm drew. xterm's own mouse and paste listeners are kept out on phones. Selection uses iOS's own blue highlight and drag handles (iOS tints them with the caret colour, which is hidden only while nothing is selected or held). **Double-tap anywhere** pastes the clipboard into the shell, so it lands at the prompt wherever you tap (`navigator.clipboard.readText()`, so only on the **https** address; iOS may show its small Paste button to confirm; on http the page says to long-press → Paste). The cursor doesn't blink on phones (a blink redraws its row and would drop a selection), and the page caps zoom (`maximum-scale=1`) while the terminal is open so iOS doesn't zoom into the small text on focus. Only what's on screen can be selected; for older output tap **Scroll**, page up to it, then select.
  - **Keeps running:** it's the tmux session **`dashboard`**, so closing the page only detaches. Reopening it (from any device) picks up where you left off, and the same session is reachable over SSH with `tmux attach -t dashboard`. Typing `exit` ends it; the next open starts a fresh one.
  - **Install / update the bridge:** `bash ~/Desktop/docker/dashboard/console-bridge/install.sh` (installs both bridges; no sudo). Status: `systemctl --user status term-bridge` · `journalctl --user -u term-bridge` (each attach/detach). The dashboard logs unlocks, failed tries and each open/close: `docker logs dashboard | grep terminal:`.
- **Lights card** (added 2026-11-05): an on/off switch for each TP-Link Kasa plug, plus **All off / All on**. It sits above Minecraft on a computer and at the top of Home on a phone. The plugs are **Desk Lamp** `192.168.1.184` (MAC 00-00-5E-00-53-01) **Couch Lamp** `192.168.1.185` (MAC 00-00-5E-00-53-02) and **Christmas lights** `192.168.1.187` (MAC 00-00-5E-00-53-03, added 2026-11-22), all HS103(US).
  - **How:** `app.py` talks to the plugs directly on the LAN; nothing goes through TP-Link's cloud. Their firmware only accepts **KLAP** (encrypted, logged in with the Kasa account), so the Kasa app login is in `.env` as `KASA_USERNAME` / `KASA_PASSWORD`. The list of plugs is `KASA_HOSTS` in `compose.yml`. A background thread reads both plugs every 10 s, and a switch takes effect in under a second (`POST /api/lights`, JSON only). Names come from the Kasa app, so renaming a lamp there renames it here. AES comes from the `python3-cryptography` apt package in the image.
  - **Add a plug:** set it up in the Kasa app, find its IP (Kasa app → plug → ⚙️ → Device Info), add it to `KASA_HOSTS`, then `docker compose up -d`. A plug that doesn't answer shows "Not answering" and its switch is disabled.
  - **Logs:** `docker logs dashboard | grep lights` (each switch, plus a plug going offline).

---

### 3.15 Tidehold (board game, added 2026-11-14)
- **What:** an original hex-map board game for 2–6 players, played in the browser. One player creates a room and shares the 4-letter code or link; empty seats can be filled with computer players (easy, medium, hard). Five resources (grain, wool, lumber, brick, ore), a robber, ports, a deck of development cards, first to 10 victory points. Seven modes, picked in the lobby: **Standard** (the default, the base table rules), **Seafarers** (ships and islands on top of Standard), **Cities & Knights** (ships, islands, knights, city improvements and a barbarian fleet; called Open Seas until 2026-11-19), **Inka** (three tribes in turn, goods to trade, 11 culture points; for 3 or 4 players), **Inka Seafarers** (Inka with ships and island maps) and, under the **Tidehold+** button, **Classic** (adds guilds, charters and a different card deck) and **Storm Season** (first to 13, with storms, watchtowers, city workshops and crafts). The Inka modes are built from the rules of a published board game for private use, so they are not in any public copy. Rules are in the repo README and under "How to play" on the page. The game uses generic board-game terms only (no CATAN name, artwork or trademarks) and says on the page and in its README that it is not affiliated with CATAN GmbH.
- **Open it at** http://192.168.1.179:8200, or http://spencer-server:8200 over Tailscale, or from the dashboard's **Tidehold** link.
- **Where:** `~/repos/tidehold/` (its own private GitHub repo, `tidehold`, **no public copy**; the homelab sync script doesn't cover it, so commit and `git push` from that folder): `game.py` (rules), `bots.py` (computer players), `app.py` (web + websocket server), `index.html` (client). One container, `tidehold`, so the server now runs **12 containers**. Games are saved in the `tidehold-data` volume after every move and dropped after 14 days untouched; a rules update that changes the saved format (`VERSION` in `game.py`) drops games in progress, so newer fields are filled in by `game.migrate()` instead of a version bump. A new Python file must be added to the `COPY` line in the `Dockerfile` or the container crash-loops. **Two people edit this repo** (the owner and a friend, each with an AI agent): `CLAUDE.md` / `AGENTS.md` in the repo say "pull before changing anything and before pushing" and keep a "Recent changes" list that every push should add a line to.
- **Monitoring:** Uptime Kuma monitor **Tidehold** checks `http://127.0.0.1:8200/ping` every 60 s with ntfy alerts, and is on the `home` status page (added 2026-11-14). The 08:00 health check covers it through "every container healthy". The dashboard (3.14) shows it as a quick link and as its own container stack. Not in `homelab-updater`, but **auto-pulled**: the user timer `tidehold-autoupdate.timer` (every 2 min, `~/bin/tidehold-autoupdate.sh`, same pattern as `hunt-autoupdate`) fast-forwards `~/repos/tidehold` to GitHub `main` and runs `docker compose up -d --build` when game code changed. It does nothing while the folder has uncommitted changes or unpushed commits, so a push made from this server still needs `docker compose up -d --build` by hand; a push from anywhere else goes live within 2 minutes.
- **Config:** `compose.yml` sets `INVITE_URL` (the address the **Copy link** button hands out, the tailnet one, so links work for friends off the LAN). Saved games are keyed by internal names that stay the same when display names change, so renames don't drop games in progress.
- **Commands:** `docker logs tidehold` · `curl -s localhost:8200/ping` · rebuild after a change: `cd ~/repos/tidehold && docker compose up -d --build`.


### 3.17 Trains (NYC subway app, split out of the dashboard 2026-11-19)
- **What:** live NYC subway arrivals, a live map of every train on every line, and a trip planner, as its own web app. It started as the dashboard's Trains tab (3.14), which still works as before: the dashboard forwards its `/api/trains*` calls here.
- **Open it at** http://192.168.1.179:8400, http://spencer-server:8400 over Tailscale, or **https://spencer-server.tailnet-name.ts.net:8401** (tailnet https through `tailscale serve`, needed for 📍 location; see the to-do). On the iPhone, add it to the home screen from the https address (Share → Add to Home Screen); it opens full screen as **Trains**.
- **Layout:** on a PC, the planner and My stations are on the left and the live map fills the right. On a phone there are two screens with a tab bar: **Plan** (the planner, then My stations) and **Map**. Tapping a trip option jumps to the Map screen with the trip drawn and fitted. Each saved station has a **Map** button that centres the map on it and opens its arrivals card. The app remembers the last screen. Saved stations and recent destinations are kept per browser, and this app's storage is separate from the dashboard's, so pick stations again here.
- **Features** (built in the dashboard on 2026-11-19 and moved into this app the same night; the dashboard's Trains card and tab show the same data): next trains each way at up to 4 saved stations, plus active MTA service alerts. Data is the MTA's free GTFS-realtime subway feeds (8 feeds, no API key, fetched through the Pi like all outbound traffic and cached 20 s; alerts 60 s). The app decodes the protobuf itself (no extra packages) and station names come from `stations.json` (496 stations from the MTA's static GTFS; regenerate from `stops.txt` if the MTA renumbers them). Default stations are `TRAIN_STATIONS` in `compose.yml` (`632` = 33 St, `631` = Grand Central-42 St); the search box under My stations adds or removes stations and saves the choice **in that browser only** (localStorage), so the phone and the PC can differ. Directions are labelled **Uptown / Downtown** (the feed's N/S) except on lines where that reads wrong, which use rider names: 7 and J/Z Queens-/Manhattan-bound, L Manhattan-/Brooklyn-bound, G Queens-/Brooklyn-bound, the 42 St shuttle Westbound/Eastbound, the Franklin and Rockaway shuttles and the SIR "To <terminal>". A station served only by such lines uses those names as its column headings; at a mixed station (e.g. Grand Central) the odd-one-out trains carry a small tag. The feed's shuttle ids `GS`/`FS`/`H` show as **S** and `SI`/`SS` as **SIR**. Times are the MTA's predictions. **Trip planner** (added 2026-11-19): From / To boxes take a station name (matched locally), an address or a place (looked up on OpenStreetMap's free **Nominatim** service, NYC only, at most 1 request a second, results cached an hour: **what you type is sent to Nominatim** from the server), or **📍 your location** (browsers only share location with https pages, so this needs the https address). It finds the fastest trip on the **live** MTA predictions: a connection scan over every upcoming train hop, with walking at ~3 mph × 1.3 for street detours to/from any station within ~1 mile (+2 min to get down to the platform, +1 to get out), transfers of 2 min on the same platform group and walk + 3 min to another platform group of the complex or any station within 350 m. It shows the fastest trip with its steps (walk, train with times/direction/stops, change, walk), then up to two real alternatives, and the walk-only time. **Alternatives** are found by searching again without the lines the earlier options start on (after "D/N from Herald Sq" comes "Q, change to the R", then "R, no changes"); each card is tagged Fastest or "+N min" and with its number of changes, and alternatives more than 20 min slower or with 10+ min more walking are left out. **Tap an option** to draw it on the live map: each ride in its line's colour along the real track, dotted walks, a blue start pin and a red end pin, the rest of the map faded, the trip's stations and the actual trains you'd ride highlighted, and the view zoomed to fit; tap it again or "✕ Clear trip" to go back. Clean-up rules (2026-11-19, after a "walk to Bryant Park for the D" suggestion from 40 Park Ave): if the first train also stops at another station near the start, you board where you can leave latest and walk least (Herald Sq, not Bryant Park, for a southbound D); trips that use the same stations (the 4 or the 5 Grand Central → Barclays, the 7 or the shuttle to Times Sq) are one option with "also 5 at 5:41, 4 at 5:44"; alternatives that ride back through a station they already passed (4 uptown to 59 St then the 5 back down) are dropped; when two trains on the same stations get you there at the same time, the one that leaves later leads (N at 5:58 rather than the D at 5:56, both in at 6:23). Recent destinations are kept in that browser. **Planning ahead** (added 2026-12-12): under From/To, **Leave now / Leave at / Arrive by** with a date and time. Within ~50 minutes it uses the live predictions as above; further ahead (up to about 8 days) it uses the **MTA timetable**: the supplemented static GTFS (`gtfs_supplemented.zip`, ~20 MB, planned service changes for the next week included), downloaded into memory at start and every 12 hours, with today's and tomorrow's trains built in the background (~1 s a day in the container; other days on first use) and the same connection scan run over a 4-hour slice. "Arrive by" finds the latest start that still gets there (halving the gap over the 3 hours before). Results then show the trip length and "leave 6:06 PM" instead of "leave in N min", and a note that live delays aren't known that far ahead. Wattson asks the same thing by voice ("how long to get to my friend's at 6 pm", "tomorrow at 9", "by 9 tomorrow"). API: `/api/trains/plan?from=lat,lon|<complex id>&to=...[&at=<epoch ms>|&arrive_by=<epoch ms>]` (answers say `"source": "live"` or `"timetable"`), `/api/trains/geocode?q=`. **Dashboard tab on a phone** (2026-11-19): the map comes first (subtitle hidden, line filters in one swipeable row, map 68% of the screen tall, bigger +/− buttons) and "My stations" with the search box sits under it above the arrival lists; the starting zoom is set in screen pixels, so a phone opens at the same street scale as a PC instead of three times further out; station taps get a finger-sized 20 px reach; iOS page-pinch is blocked on the map so pinch zooms the map; long direction tags wrap onto their own line. **Live map** (added 2026-11-19): every running train on every line (~700 at a time, from the feeds' vehicle entries), drawn as dots on the line network (Web Mercator, so the tiles line up), with filter buttons per line group, pan/zoom (drag, wheel, pinch, +/−) and tap-a-train for its destination and next stop. It sits on a real street map (Esri's free light/dark gray basemap, tiles fetched **by the browser** straight from `server.arcgisonline.com`, so the viewer's IP and the area they look at go to Esri; every station **complex** is one small subway-train icon, so the three Union Sq platforms are a single dot (grouping from the MTA's open Subway Stations dataset, saved in `complexes.json`; a complex whose platforms are more than **250 m apart** (about an avenue) is split, so Times Sq and 42 St-Port Authority, and the 7 Av and 6 Av 14 Sts, are separate places, while Union Sq and Grand Central stay one; same-named neighbours get their lines added, e.g. "34 St-Penn Station (A C E)" and "(1 2 3)"; 496 platform groups become 447 places); your saved stations get a blue outline; a train standing at a station (the feed says so, or the clock puts it within 3% of the stop) is drawn as a tiny dot (half a moving train's size, at least 1.6 px) just outside the rim of that station's icon, up to 8 around it, so it never covers the icon; taps go to the nearest station icon within reach first, then to a train, so a train on top can't steal a station tap; no names are drawn until you tap a station: a small card pops up on the map with its name and, for every line that stops there, the next two trains uptown and downtown (green when within 2 minutes; it refreshes with the map and closes with × or a tap on empty map), and the panel under the map adds the coordinates, an Open-in-Maps link, an Add-to-my-stations button and the next trains each way; express trains get a rounded-square badge instead of a circle). Station pickers and saved stations use complexes too, so a saved "Grand Central-42 St" now also shows the 7 and the shuttle; old saved ids still work. The MTA gives times, not coordinates, so a train is placed between its previous and next station by how far through that gap the clock says it is; positions are approximate. Every line has a thin white (dark-mode: black) outline so it stands off the basemap, and the two gray lines are drawn darker on the light map and lighter on the dark one (S shuttles `#4a4e53`, L `#6f7378`; official grays everywhere else). Lines and moving trains follow the **real track curves**: `build-network.py` cuts each stretch between neighbouring stations out of the MTA's `shapes.txt` (578 of 578 station pairs, simplified to ~4 m), and each piece is stretched at both ends to the station icons (an icon sits in the middle of its complex, so lines would otherwise stop short at big stations like Grand Central). Trains don't slide between updates any more: the map sends each moving train's stretch (station a → b) and the times it left a and reaches b, and the page re-places every dot along that track twice a second, so dots stay on the line through curves (straight line only if a piece is ever missing). Line geometry and the previous-station table come from `network.json`, built with `build-network.py` from the MTA's static GTFS (the same script rebuilds `stations.json` and, by downloading the open dataset, `complexes.json`). API: `/api/trains?s=632,631[&n=40]` (n = arrivals per direction, default 8), `/api/trains/stations`, `/api/trains/alerts` (every alert in effect now; Wattson's briefing), `/api/trains/network`, `/api/trains/map`.
  - **Fixed 2027-01-02:** after one question about a day later in the week, today's timetable was rebuilt for every trip (3-8 s each). The app now keeps the four days used last, so a planned trip takes about 0.1 s. Test: `python3 test_app.py` in the app's folder.
- **Files:** `~/Desktop/docker/trains/` holds:
  - `app.py` (Python standard library only);
  - `index.html` (the app; its train code is a copy of the dashboard Trains tab's code, so copy a fix in one to the other);
  - `stations.json`, `network.json`, `complexes.json` and `build-network.py` (moved here from the dashboard);
  - icons and `manifest.webmanifest`;
  - `Dockerfile` (`python:3.13-alpine`) and `compose.yml`.
- **How the dashboard reaches it:** this compose file creates the Docker network **`trains`**. The dashboard joins it as an external network and calls `http://trains:8400`. After a full `docker compose down` here, start this app before the dashboard, because the network has to exist. A normal reboot is fine; Docker restores both.
- **Container:** read-only filesystem, no capabilities, non-root (uid 65534), 512 MB memory cap (256 MB until 2026-12-12; the timetable for planning ahead keeps ~40 MB a day in memory, ~170 MB used in all), Docker healthcheck on `/ping`.
- **Monitoring:** Uptime Kuma monitor **Trains** checks `http://127.0.0.1:8400/health` every 60 s, with ntfy alerts, on the `home` page (added 2026-11-19). It goes down when no MTA feed answers, not only when the page is down. The dashboard has a **NYC Trains** quick link and a **Trains** container stack. `homelab-updater` doesn't manage it (built locally).
- **Commands:**
  - `docker logs trains` · `curl -s localhost:8400/health`
  - Rebuild after a change: `cd ~/Desktop/docker/trains && docker compose up -d --build`.
  - Rebuild the station and track data: `python3 build-network.py` in that folder (downloads the MTA's static GTFS), then rebuild.

### 3.18 Full-server backup: `homelab-backup` (restic, nightly 05:00, built 2026-11-23)
- **What:** an encrypted, deduplicated restic snapshot of everything needed to rebuild Spencer-Server, to **`/mnt/storage/backups/server`** on the 8TB drive. Source: `~/Desktop/Claude/backup/` (script, `homelab-backup.conf`, units, `install.sh`).
- **In it:** `/etc`, `/usr/local/bin` + `sbin`, the systemd units, `/var/lib/tailscale`, cron, `~/Desktop/Claude`, `~/Desktop/docker` (compose files, `.env`s, Kuma/Beszel/dashboard data), `~/Desktop/GolfApp`, `~/Desktop/Shared`, `~/repos`, `~/bin`, `~/.ssh`, `~/.config`, `~/.claude`, `~/dawarich-backups`, the Minecraft server folder **minus `world/`**, and Plex's data folder minus caches and thumbnails. The list is `PATHS`/`EXCLUDES` in the conf.
- **Databases, consistent copies:** before each snapshot it writes to `/var/lib/homelab-backup/staging/`: a `pg_dump` of Dawarich, a `pg_dumpall` of Immich, SQLite copies (backup API, nothing stopped) of Kuma, Beszel and the scavenger hunt, plus package lists (`apt-mark showmanual`, dpkg selections, snaps), crontabs, the container list and `lsblk`. Restore databases from these, not from the raw files.
- **Not in it:** Docker images (re-pulled), media, the Immich photos themselves (same drive; see 3.19), the Minecraft world (next point).
- **Retention:** 7 daily, 4 weekly, 12 monthly. **Size budget 100 GB** (`BUDGET_GB` in the conf): over it, the oldest snapshots are dropped (never below 7) with a ⚠️ push. First snapshot 2026-11-23: 490 MB stored.
- **Checks:** Sundays a `restic check` of both repositories, and on the first Sunday of the month it also reads 5% of the data. The 08:00 report warns if the last good backup is over 26 h old, fails over 72 h, and shows its size.
- **Safety:** if `/mnt/storage` isn't mounted it stops with a 🚨 push instead of writing to the SSD. `nice`/`ionice` idle; runs after the 03:30 Minecraft backup and 04:00 updates.
- **Commands:** `sudo homelab-backup list` · `sudo homelab-backup restore latest /home/spencer/Desktop/docker` (restores into `/var/tmp/homelab-restore-<time>`, never over the live files; add a target folder as a 4th argument) · `sudo homelab-backup mount` (browse every snapshot under `/mnt/restic`) · `sudo homelab-backup stats` · `sudo homelab-backup check` · `sudo homelab-backup` (back up now). Logs: `journalctl -t homelab-backup`.
- **Tested 2026-11-23:** first backup, then a restore of `~/Desktop/Claude/backup` (identical to the original) and of the database dumps (Kuma's restored copy passed `pragma integrity_check`).

### 3.19 NAS: Immich photos + Samba `Files` (8TB drive, Spencer only, built 2026-11-23)
- **One account for now** (Spencer's call 2026-11-23): no friend access, quotas or Tailscale sharing yet. The plan for adding the friend is in 9.
- **Folders on `/mnt/storage`:** `photos/` (Immich's library, root 700, never edit by hand), `files/spencer/` (Samba), `media/` (Plex movies later), `backups/` (3.18, root 700). Created by `sudo bash ~/Desktop/Claude/nas/setup.sh` (safe to re-run; also installs Samba and the backup).
- **Immich v3.4.2** (`~/Desktop/docker/immich/`): the release's official `docker-compose.yml` with local changes marked "Spencer-Server": **CPU caps 3 threads** (1.5 until the tower cooler, 2026-12-16) and 3 GB RAM each on `immich_server` and `immich_machine_learning`, ML workers 1 / threads 3. `.env` (not synced to GitHub) sets `UPLOAD_LOCATION=/mnt/storage/photos`, the database on the SSD (`./postgres`), the time zone, a random `DB_PASSWORD` and **pins `IMMICH_VERSION=v3.4.2`**: update by hand (read the release notes, change the line, `docker compose pull && docker compose up -d`). It's not in the 04:00 updater.
  - **Job concurrency is 1 for every job** (Administration → Settings → Job Settings), so the first big phone backup can't heat the CPU. Keep it that way on this cooler.
  - Admin account: Spencer's. Phone app server URL: `http://192.168.1.179:2283` at home or `http://spencer-server.tailnet-name.ts.net:2283` over Tailscale. Start it again with `docker compose up -d` once the drive is back.
  - Its database is dumped into the nightly server backup (3.18). The photos themselves have **no second copy** (single drive, no offsite yet): don't delete originals from the phone or iCloud.
- **Samba `Files`** = `/mnt/storage/files/spencer`, user `spencer` (same Samba password as `Shared`), SMB3 encrypted, LAN and tailnet only. On the PC: `net use F: \\192.168.1.179\Files /user:spencer /persistent:yes`. iPhone: Files → ⋯ → Connect to Server → `smb://192.168.1.179/Files`.
- **Monitoring:** Kuma monitor **Immich**; the 08:00 report fails if the drive isn't mounted, warns over 85% full and checks its SMART; the dashboard shows it as **Storage** (3.14), from the Beszel agent's extra filesystem (`/mnt/storage` mounted read-only as `/extra-filesystems/sda1__Storage` in `~/Desktop/docker/beszel/compose.yml`).


### 3.21 Wattson (voice assistant: lights, trains, weather, timers, scenes; built 2026-12-10)
- **What:** say **"Hey Wattson, turn on the Christmas lights"** (or "desk light off", "turn off everything except the Christmas lights", "is the couch lamp on?") and the Kasa plug switches about 1.4 s after you stop talking. Everything runs on this server; no cloud speech service.
- **Trains (added 2026-12-10):** "Hey Wattson, when is the next uptown 6 from Grand Central?" (any line, direction and station; no station = 33 St / Grand Central) is answered out loud in the headset from the trains app (3.17), with a heads-up when that line has a service alert there. Spoken answers use **Piper** (local text-to-speech; British "Northern English Male" voice at 1.2x, butler wording: "Certainly, sir. The Christmas lights are on.").
- **Weather, timers and scenes (added 2026-12-10):** "do I need an umbrella?", "what's the weather tomorrow?" (Open-Meteo, same place as the dashboard); "set a timer for 10 minutes", "remind me at 6 pm to call Mom", "turn off the Christmas lights in 30 minutes" (kept in `~/.local/share/wattson/timers.json` across restarts); scenes "movie mode", "cozy", "work mode", "goodnight", "leaving", "home" (edit `~/repos/voice-assistant/scenes.json`).
- **Morning briefing (added 2026-12-10):** "hey Wattson, good morning" / "brief me": the date, weather, any trouble on the subway lines near home (delays or suspensions on the lines within ~0.6 km of 33 St / Grand Central, other changes only at those stations; otherwise "running normally"; from the trains app's `/api/trains/alerts`), today's timers and reminders, and server health read from Uptime Kuma's public `home` status page (3.2), including anything briefly down in the last 12 hours.
- **Time, date, maths and server status (added 2026-12-10):** "what time is it", "how many days until Christmas", "what's 15 percent of 80", "a 20 percent tip on 64 dollars" (all local, arithmetic only); "how's the server" (Kuma services, CPU temperature, drives, uptime), "is Plex up?", "disk space", "who's on Minecraft" (a read-only server-list ping, the same as the game's server list). Wattson's wording is also lenient now: near-miss words ("whether", "timmer") are corrected and retried. Tone (2026-12-10): relaxed butler, "sir" at most once per reply and once per exchange, varied natural wording ("The Christmas lights have been turned on."), occasional personal touches. The repo README's **Progress log** and **Where we left off** sections are the running notes for this project. **Light schedules and follow-ups (2026-12-10):** "turn on the Christmas lights at sunset every day" (clock times or local sunrise/sunset, listed and cancelled by voice, run quietly from `~/.local/share/wattson/schedules.json`); for 8 s after a reply a follow-up needs no wake word ("and downtown?", "what about tomorrow?", "and the couch lamp too"). **Trip planner and fun (2026-12-10):** "how do I get to Union Square" / "when do I need to leave to get to Times Square by 11 pm" through the trains app's planner (place names it doesn't know as stations go to OpenStreetMap Nominatim, as with the trains app's search box); coin, dice, numbers, unit conversions and butler jokes. **Ask Claude anything (2026-12-10):** anything no skill understands goes to Claude Haiku 5.5 through the server's logged-in `claude` command (Spencer's subscription, no API key): stripped down (no tools, MCP, settings or saved sessions), just-the-answer replies of one or two sentences; questions go to Anthropic under that account. Since 2026-12-10 Claude also turns loose requests into Wattson commands ("it's a bit dark in here" → lights on), run through Wattson's own skills so it can't do anything new; what needed help is logged on the server (`~/.local/share/wattson/misses.jsonl`, owner-only, 90 days) for tune-ups (`misses.py`). Misheard light names ("dust glide" for desk light, 2026-12-10) are mapped by the matcher, and Claude picks the closest light instead of refusing. **Tune-ups (2026-12-10):** from `misses.py` and the journal (polite follow-ups, "crisp mess" = Christmas, local small talk). **Wake-word model, shadow mode (2026-12-11):** an openWakeWord model for "Watson" (trained in Google Colab's free tier, ~200 KB, ~4% of one core) plus a voice check trained on Spencer's own recordings (`~/.local/share/wattson/wake-clips/` and `wake-verifier.pkl`, owner-only, not in git) scores the mic alongside the transcript check but only logs (`~/.local/share/wattson/wake-shadow.jsonl`, 30 days); `wake/report.py` decides when it can take over. Off with `WAKE_SHADOW=0` in `.env`.
- **How:** the HyperX Cloud II Wireless headset (USB dongle, ALSA card `Wireless`) → speech cut out by loudness → **faster-whisper `base.en`** on the CPU (~0.6 s) → acted on only if the sentence starts with "(hey) Wattson" → `intent.py` turns the sentence into on/off/toggle/status for named plugs → the dashboard's lights API (3.14), which owns the plugs. Replies are spoken. **Speaker (since 2026-12-11):** a Bose on the motherboard's green rear line-out jack (`SPEAKER_DEVICE=plughw:CARD=PCH,DEV=0`, `SPEAKER_VOLUME=85%` set at each start in `~/repos/voice-assistant/.env`); the headset stays the mic. The pink rear jack is mic-in: a speaker there is silent.
- **Runs as** the systemd **user** service `wattson.service` (lingering, starts at boot, `Restart=always`, `CPUQuota=400%`, ~220 MB RAM, idle near 0% CPU because the headset sends silence until you talk). Install/update: `~/repos/voice-assistant/install.sh`. Logs: `journalctl --user -u wattson -f`. Stop: `systemctl --user stop wattson`.
- **Code:** private repo `SpencerMaginsky1/voice-assistant` (clone in `~/repos/voice-assistant`; its README has the design, tuning knobs and restore steps). `test_intent.py` holds 50 phrasings that must parse right.
- **Pull up files** (2026-12-11): "pull up the tidehold readme" / "show me intent.py at line 45" finds a file in any project folder (`~/repos`, `~/Desktop/docker/*`, `~/Desktop/Claude` and its subfolders, GolfApp, the Minecraft server; secret files like `.env` never) and shows it on the dashboard's Wattson tab (3.14) and, when a VS Code window is connected over Remote-SSH, in VS Code too (remote `code` CLI + the newest live `/run/user/1000/vscode-ipc-*.sock`). Details in the repo README.
- **Audio group:** `spencer` was added to `audio` on 2026-12-10 for mic access. The user service manager predates that, so `ExecStart` runs through `sg audio` (harmless after a reboot).
- **Limits:** the headset mic is a close-range mic; lying on the desk it still works across part of the room, but its noise gate clips quiet speech, so far-away commands sometimes need repeating. A room mic or USB speakerphone is the fix (set `MIC_DEVICE` in `.env`). The motherboard mic jacks don't work with the headset's detachable boom mic.

## 4. How traffic flows (the important, non-obvious part)

### 4.1 Exit node: only the TV goes through the Pi (since 2026-12-08)
```
tailscale set --exit-node=raspberrypi --exit-node-allow-lan-access=true
```
- **`--exit-node-allow-lan-access=true` is required.** Without it, Tailscale's routing table 52 sends replies to LAN devices into the tunnel. **SSH from the LAN drops instantly.**
- The setting is saved by Tailscale and survives reboots.
- **Since 2026-12-08 only forwarded LAN clients (the TV) use the Pi.** Traffic this server and its containers start goes out the home connection (public IP = home WAN), through rules 5259-5263 (4.3). A Pi outage now only takes the TV offline. The server uses the home router for DNS (`tailscale set --accept-dns=false`), because with an exit node Tailscale's DNS is forwarded through the Pi; so MagicDNS names (`raspberrypi`) don't resolve on this server, use the 100.x IPs. Switch or check with `sudo bash ~/Desktop/Claude/pi-routing/tv-only-routing.sh test|undo`; `undo` and `try` restart `cloudflared-hunt` and `ships`, whose open connections don't survive a route change.
- **Before 2026-12-08: when the Pi was unreachable, this server had no outbound internet at all** (nothing falls back to the home connection). Inbound connections (Minecraft), LAN services and the DuckDNS updater keep working, because they use the home connection (4.3). Anything that reaches out stops: the ship tracker's live feed, package and image updates, and name lookups.
- **Pi outages seen so far** (from Uptime Kuma and the Tailscale log): **2026-11-06 about 08:30 to 08:34** and **2026-11-16 05:37 to 06:22**. Both times the three alerts were one event, in the order Kuma checks them: *Exit Node - Pi Reachable* (the real failure), *Exit Node - Traffic via PI* (no internet, so the lookup of `ifconfig.me` failed), *Ship Tracker* (its `/health` goes 503 when the live feed is disconnected; it recovered 3 minutes after the Pi). The Pi did **not** reboot (36 days of uptime on 2026-11-16), came back on the same WAN IP, and is wired (`eth0`), so the internet at the Pi's location dropped (provider or router there). Not narrowed further: this server has no login on the Pi to read its log.
- **2026-12-08 14:03 onward:** the internet at the Pi's location got flaky (Pi tunnel fine at ~20 ms, but 700-1,100 ms and dropped connections beyond it), which is what pushed the TV-only switch. The Pi also has no working IPv6, which caused steady IPv6 timeouts in the tailscaled log; now the server's own IPv6 fails at once instead.

### 4.2 LAN devices → this server → Pi → internet (gateway mode)
This server is a "one-armed" gateway: it has a single NIC, on the same subnet as its clients.

**Per-client setup (manual, on each device you want tunneled):**
- Gateway: `192.168.1.179`
- DNS: `1.1.1.1` or `9.9.9.9`. Keeping `192.168.1.1` would send DNS lookups to the ISP outside the tunnel.

**What makes it work:**
1. **`/etc/sysctl.d/99-gateway.conf`** turns on `net.ipv4.ip_forward=1` and turns off `send_redirects` (all, default and enp2s0). Redirects must be off. Otherwise the server tells clients to "go straight to 192.168.1.1", which bypasses the tunnel.
2. **`/etc/ufw/before.rules`** has a block, marked `# --- LAN gateway via Tailscale exit node ---`, above `*filter`:
   - `nat POSTROUTING -s 192.168.1.0/24 -o tailscale0 -j MASQUERADE`. The Pi only accepts traffic from this server's Tailscale IP, so LAN addresses have to be rewritten.
   - `mangle FORWARD -o tailscale0 ... TCPMSS --clamp-mss-to-pmtu`. Tailscale's MTU is 1280 versus 1500 on the LAN. Without this, some HTTPS sites hang.
   - Original file backed up at `/etc/ufw/before.rules.bak-gateway`.
3. **ufw route rule**: `ufw route allow in on enp2s0 out on tailscale0 from 192.168.1.0/24`. The forward policy stays DROP, so this is the only forwarding path, and clients can't leak out through enp2s0.

### 4.3 Policy routing (tables 128 and 52)
```
5208: from all to 172.16.0.0/12 lookup main     # replies to Docker networks
5209: from 192.168.1.179 lookup 128              # LAN-IP-sourced traffic goes out the home WAN, not the tunnel
5210-5250: Tailscale's own fwmark rules
5259: iif lo to 34.160.111.145 lookup 52           # ifconfig.me stays on the Pi path: Kuma "Traffic via PI" + health check test the TV's route
5260: iif lo lookup 52 suppress_prefixlength 0     # this server -> tailnet peers (table 52 without its default route)
5261: from 172.16.0.0/12 lookup 52 suppress_prefixlength 0   # containers -> tailnet peers
5262: iif lo lookup main                           # this server -> everything else: home connection
5263: from 172.16.0.0/12 lookup main               # containers -> everything else: home connection
5270: Tailscale's table 52 (exit node): only forwarded LAN clients (the TV) still reach it
IPv6: 5260 + 5262 as above, then 5263 iif lo unreachable (no home IPv6; fail fast)
```
- **Table 128** has `192.168.1.0/24 dev enp2s0` and `default via 192.168.1.1`. Rule **5209** makes anything sent *from* the LAN IP use the normal home connection. That keeps inbound connections (for example the router's port-forward to Minecraft) answered from the same IP they arrived on, instead of the replies going out through the Pi.
- Rule **5208** exists because of 5209. Containers on Docker bridges (such as the dashboard and Dawarich) that connect to `192.168.1.179:<port>`. The replies are sent *from* 192.168.1.179, and without 5208 table 128 would send them to the router instead of back to the bridge. Symptom: a container gets "connect timeout" on Uptime Kuma or Beszel.
- **Made persistent by** the NetworkManager dispatcher script **`/etc/NetworkManager/dispatcher.d/50-policy-routing`** (root:root 755). It runs on `enp2s0` up, DHCP renewals and reapply. It reads the current IP, gateway and subnet, then re-adds the rules at **fixed priorities 5208/5209 and 5259-5263** (source: `pi-routing/50-policy-routing`; the pre-2026-12-08 version is `/etc/NetworkManager/dispatcher.d.bak-tv-only-50-policy-routing`), so they always sit above Tailscale's. It logs with tag `policy-routing`.


---

## 5. Health check (run after a reboot or when something seems off)
*Full command list: [COMMANDS.md](COMMANDS.md) §1.*
```bash
tailscale status | grep raspberrypi          # "active; exit node"
curl -4 -s ifconfig.me; echo                 # 198.51.100.20 = via Pi
ip rule | grep -E '520[89]'                  # both policy rules present
journalctl -t policy-routing -b              # "applied: ..." line from this boot
sysctl net.ipv4.ip_forward net.ipv4.conf.enp2s0.send_redirects   # 1 and 0
tmux ls                                      # minecraft session
systemctl list-timers 'homelab-*' mc-backup.timer duckdns-update.timer   # all 5 automation timers scheduled
sudo homelab-updater status                  # versions, holds, backups
sudo mc-backup list                          # Minecraft restore points (newest should be from ~03:30 today)
journalctl -t homelab-watchdog --since -24h  # anything the watchdog restarted
ls ~/.homelab-maintenance 2>/dev/null        # should NOT exist unless you're doing planned work
getent hosts example.duckdns.org            # must equal the home IP below
curl -4 -s --interface 192.168.1.179 ifconfig.me; echo   # home IP (203.0.113.10 at setup)
journalctl -t duckdns -n 5                   # updater: 'updated' / 'FAILED' lines only
docker ps --format '{{.Names}}\t{{.Status}}' # 9 containers up (Homarr + its proxy retired 2026-11-11)
systemctl is-active homelab-docs homelab-golf  # docs :8000 + GolfApp :8001 web servers
systemctl --user is-active mc-console-bridge   # dashboard's Minecraft console (no sudo)
```
Then open the dashboard (http://192.168.1.179:7576): the header should say **All systems normal**, with every container running and every monitor up. A yellow or red banner under the header lists what's wrong.

## 6. Troubleshooting
*The commands for every fix below are in [COMMANDS.md](COMMANDS.md), grouped by tool.*

| Symptom | Likely cause / fix |
|---|---|
| VS Code: "Failed to connect to the remote extension host server (AsyncPipeFailed … NotFound)" | Stale VS Code server files after an update. Run **Remote-SSH: Uninstall VS Code Server from Host** and reconnect, or see the manual fix in 7 ("Working on the server from the main PC"). |
| SSH drops when the exit node is turned on | LAN access is off. Run `sudo tailscale set --exit-node-allow-lan-access=true` (from the server's own console). |
| Disk use creeps up a few GB a week | Normal. Each update keeps the old image for rollback (up to 3 per service; Uptime Kuma is about 2.5 GB and Dawarich about 3 GB each), and the total levels off. Check with `docker system df`. Safe cleanup: `docker image prune -f` (untagged leftovers only) and any hand-made `*-rollback` tags you no longer need. Leave the `homelab-rollback:*` images to the updater. |
| Server's public IP shows `203.0.113.10` | Exit node isn't active. Check `tailscale status`, and check that the Pi is online. |
| A container gets "connect timeout" to Uptime Kuma or Beszel | Rule 5208 missing, so run the dispatcher manually (below). Or that bridge has no ufw rule. |
| A Kuma monitor shows 100% packet loss | Check the target IP for typos. The Pi is `100.64.0.20`. |
| A tunneled client loads some sites but not others | MSS clamp missing from `before.rules` (needs `sudo ufw reload`). |
| Minecraft didn't start after reboot | Check `crontab -l` and `tmux ls`. Start it by hand with `/bin/sh "/home/spencer/Desktop/MineCraft Server/minecraftServer.sh"`. The watchdog also starts it 10–25 min after boot if cron didn't. |
| Minecraft (or another service) keeps coming back after you stopped it | That's the watchdog. Run `touch ~/.homelab-maintenance` before planned work, and `rm` it afterwards. |
| 🚨 "auto-restart limit reached" push | The watchdog tried 3 times in 6 h and gave up. Check `journalctl -t homelab-watchdog -n 30` and the service's own logs (for Minecraft: `tmux attach -t minecraft`). |
| Friends can't join `example.duckdns.org` | 1) `getent hosts example.duckdns.org` must equal the home IP (`curl -4 --interface 192.168.1.179 ifconfig.me`). If not, check `journalctl -t duckdns` and run `sudo duckdns-update`. 2) Check the router's port-forward (TCP 25565 → 192.168.1.179). 3) Check the player is on the whitelist. |
| You can't join via `example.duckdns.org` from home | The router doesn't do NAT loopback. Use `192.168.1.179` on the LAN. |
| DuckDNS points to the Pi's IP (`198.51.100.20`) | The updater went out via the exit node. It must use `--interface <LAN IP>`; check that rule 5209 exists (`ip rule`). |
| An auto-update broke something | `sudo homelab-rollback <svc>` restores the previous version plus data and holds it. Check `journalctl -t homelab-updater` for what changed. |
| 📦 "Update available" / "Still waiting" for Minecraft or Dawarich | Not applied on purpose. Read the release notes, then `sudo homelab-updater apply <svc>` (Minecraft: with 0 players online, and tell friends to update their game). |
| A service never updates any more | It's probably **on hold** after a rollback: run `sudo homelab-updater status`, then `sudo homelab-updater unhold <svc>`. |
| Need to undo griefing, corruption or a mistake in the world | `sudo mc-backup list`, pick the last good point, then `sudo mc-backup restore <ID>`. The current world is kept as `world.before-restore-*`. |
| 🚨 "Minecraft backup failed" | `journalctl -t mc-backup -n 30`. If it says saving wasn't confirmed, check the server is responsive (`tmux attach -t minecraft`). Saving is always switched back on. |
| GolfApp doesn't show your friend's latest changes | The 04:00 pull skips the clone if it's on another branch or has uncommitted edits: `journalctl -t homelab-updater \| grep golfapp`, then `git -C ~/Desktop/GolfApp status`. Pull now with `sudo homelab-updater apply golfapp`. |
| Daily report: "Failed systemd units: user@1000.service" | Your per-user systemd manager got stuck stopping after the last login session closed. The snap desktop helper's `xdg-document-portal` doesn't exit within Ubuntu's 5 s stop limit, so it was killed and marked failed. This happened on every logout. Fixed 2026-10-19 with `loginctl enable-linger spencer` (no sudo needed), which keeps the user manager running all the time. Check it with `loginctl show-user spencer -p Linger`. If it ever shows up again: `sudo systemctl reset-failed user@1000.service`. |
| `/mnt/storage` not mounted; kernel log shows `ata1: link is slow to respond` / `hard resetting link` every ~45 s; `fsck` "Block bitmap checksum does not match" | The 8TB drive is losing power (2026-11-23: a bad Molex-to-SATA adapter). Confirm with `sudo smartctl -A /dev/disk/by-id/ata-ST8000DM004-2U9188_ZR16NCRZ \| grep -E "^ *(12\|192\|199) "`: rising 12/192 (power cycles, emergency retracts) = power, rising 199 (CRC) = data cable. Fix the power, then watch for 10 min with no resets before writing. Before repairing, stop every timer/service with `RequiresMountsFor=/mnt/storage` (`grep -l RequiresMountsFor /etc/systemd/system/*`) and run `sudo systemctl cancel`: each start retries the boot-time fsck, which holds the device ("apparently in use"). A quota-feature filesystem that e2fsck won't repair ("Error initializing quota context") needs `debugfs -w -n -R "feature -quota"` first, or a reformat with the same UUID (`mkfs.ext4 -U <uuid> -O quota,project`). |
| CPU at 94–100 °C, `package_throttle_count` rising | Not expected since the tower cooler (full load peaks ~83 °C, 2). Check the cooler's fan spins and is seated; turn turbo off with `sudo systemctl enable --now cpu-no-turbo` (`/sys/devices/system/cpu/intel_pstate/no_turbo` reads 1); avoid big parallel `docker pull`s. |
| Kernel log shows `ata4.00: exception ... host bus error`, `failed command: WRITE FPDMA QUEUED`, or `EXT4-fs ... I/O error` | The server booted the 7.0 kernel, which has SATA errors on this board (see the Kernel row in 2). Check with `uname -r`. Go back to 6.14 straight away: `sudo grub-reboot 'Advanced options for Ubuntu>Ubuntu, with Linux 6.14.0-37-generic' && sudo reboot`. Then check `grep GRUB_DEFAULT /etc/default/grub` still names 6.14 and run `sudo update-grub`. |

Re-apply the routing rules by hand:
```bash
sudo /etc/NetworkManager/dispatcher.d/50-policy-routing enp2s0 up
```

## 7. Common tasks
*More in [COMMANDS.md](COMMANDS.md): updates and rollback §5, backups and restore §6, the Minecraft console §7, Docker §10.*

- **Update a service:** this is automatic for Uptime Kuma and Beszel at 04:00. Otherwise run `sudo homelab-updater apply <svc>`, which backs up, updates, health-checks and rolls back if needed (3.10). Avoid a bare `docker compose pull && up -d`, because it skips the backup and rollback tag.
- **Add a service to monitoring:** add an Uptime Kuma monitor (use `127.0.0.1:<port>` for local services), add it to status page `home`, and optionally add a quick link on the dashboard.
- **Add another machine to Beszel:** Beszel → Add System → Binary → copy the command and run it on the machine. If you add it over Tailscale, use its `100.x` IP and port 45876.
- **Turn the exit node off temporarily:** `sudo tailscale set --exit-node=`. Turn it back on with `sudo tailscale set --exit-node=raspberrypi --exit-node-allow-lan-access=true`.
- **Planned maintenance (stopping Minecraft or Plex on purpose):** run `touch ~/.homelab-maintenance` first, do the work, then `rm ~/.homelab-maintenance`.
- **Change the Minecraft RAM:** edit `-Xms`/`-Xmx` in `~/Desktop/MineCraft Server/start.sh` (currently 4G; 6G and 8G versions saved as `start.sh.bak-6G` and `start.sh.bak-8G`). Then, with no players online, run `stop` in the tmux console and start `./start.sh` again in the same session.

### Working on the server from the main PC (VS Code Remote-SSH, set up 2026-10-27)
The Windows main PC edits this server with VS Code's **Remote - SSH** extension, and the Claude Code extension runs on the server in `~/Desktop/Claude`, so it uses this folder's project memory. Login is with the PC's ed25519 key, which is in `~/.ssh/authorized_keys`, so no password is needed.

**First-time setup on a Windows PC** (to redo it on a new PC):
1. Install **VS Code**, then in Extensions install **Remote - SSH** (Microsoft) and **Claude Code** (Anthropic).
2. Make an SSH key in PowerShell: `ssh-keygen -t ed25519` (press Enter for the defaults). It creates `C:\Users\<user>\.ssh\id_ed25519` and `.pub`.
3. Copy the public key to the server (one password prompt):
   `type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh spencer@192.168.1.179 "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"`
4. Create `C:\Users\<user>\.ssh\config` with the two hosts below. Test with `ssh spencer-server`: it should log in without a password.
5. In VS Code: F1 → **Remote-SSH: Connect to Host…** → `spencer-server` → platform **Linux**. The first connect installs the VS Code server in `~/.vscode-server` (about 1 GB on disk).
6. File → Open Folder → `/home/spencer/Desktop/Claude`. Claude Code then installs into the remote window on its own. If it doesn't, go to Extensions → Claude Code → **Install in SSH: spencer-server**. Sign in to Claude when it asks.
7. Optional: Settings → **Disable AI Features** (turns off the built-in Copilot, about 230 MB less RAM on the server; see below).
8. Save the workspace to the PC's desktop for one-click opening (see "One-click open" below).

- **PC `~/.ssh/config`** (`C:\Users\<user>\.ssh\config`):
  ```
  Host spencer-server          # LAN, the normal one at home
      HostName 192.168.1.179
      User spencer
  Host spencer-server-ts       # Tailscale, for away from home or if the LAN route is down
      HostName 100.64.0.10
      User spencer
  ```
- **One-click open:** a `.code-workspace` file saved on the PC's desktop (File → Save Workspace As… → **Show Local**). It stores the `spencer-server` host and the `/home/spencer/Desktop/Claude` folder, so the server needs no copy of it. File → Open Recent works too, as long as you pick the entry with the folder in it, not the bare host.
- **Check which path a session uses:** `echo $SSH_CONNECTION` in the VS Code terminal. It shows `192.168.1.x` on the LAN and `100.x` on Tailscale.
- If the LAN IP ever changes, update `HostName` (see the DHCP reservation to-do in 9).
- **RAM use while connected:** about **2 GB** in total, so Beszel shows a jump when the window opens. VS Code's server is about 1.1 GB and Claude Code about 1.2 GB. This is normal, and about 6.5 GB stays available with Minecraft's 4 GB reserved. The VS Code server **keeps running for up to 3 hours after you disconnect** (in case you reconnect). To free it right away, run **Remote-SSH: Kill VS Code Server on Host**, which also ends any Claude Code chat open in VS Code.
- **Copilot is off** (2026-10-28): the PC's VS Code setting **Disable AI Features** (`chat.disableAIFeatures`) is on, followed by Developer: Reload Window. That lowered Beszel's RAM reading by about 1.5% (~230 MB). The small built-in `copilot-sdk` process (~96 MB) belongs to the VS Code server and only goes away when the server restarts. It doesn't affect Claude Code.
- **Error "Failed to connect to the remote extension host server (… AsyncPipeFailed … NotFound)"** (seen 2026-10-28 after a VS Code update): leftover server versions, several copies of the "agent host" process, and stale sockets. Fix: on the server, stop the VS Code server processes, remove old versions from `~/.vscode-server/cli/servers/` and old `code-<hash>` binaries, and delete `/tmp/code-*` and `/run/user/1000/vscode-*.sock`. Then reconnect from the PC. The simpler option: **Remote-SSH: Uninstall VS Code Server from Host**, then reconnect (extensions reinstall). Don't run `pkill -f` with the `.vscode-server` path from a shell whose own command contains that path, because it kills that shell too.

### Shared folder with the main PC (Samba, set up 2026-11-16)
Replaces `scp` for moving files between the Windows PC and the server. The server folder **`~/Desktop/Shared`** (on the SSD) shows up on the PC as a network drive; anything dropped in on either side is on the other straight away.

- **On the PC, once** (PowerShell): `net use S: \\192.168.1.179\Shared /user:spencer /persistent:yes`, then type the Samba password. Or File Explorer → This PC → **Map network drive** → `\\192.168.1.179\Shared`, tick "Reconnect at sign-in" and "Connect using different credentials", user `spencer`, tick "Remember my credentials". It's drive **S:** from then on.
- **Away from home** (Tailscale connected): `\\100.64.0.10\Shared` works the same way.
- **Config:** `~/Desktop/Claude/samba/smb.conf`, installed to `/etc/samba/smb.conf` by `sudo bash ~/Desktop/Claude/samba/install.sh` (edit the source and re-run; the pre-2026-11-16 file is kept as `/etc/samba/smb.conf.bak-pre-shared`). To share another folder, copy the `[Shared]` block with a new name and `path`.
- The NAS shares on `/mnt/storage` (9) will be added to the same `smb.conf` when the 8TB drive is set up; `Shared` stays on the SSD and doesn't depend on it.

### Viewing the network diagram (and this README) from another computer
`homelab-docs.service` serves this folder with Python's built-in web server on port 8000, **bound to localhost only**. Nothing is exposed to the network and no ufw change is needed. It **starts at boot** and restarts if it crashes. It runs as `spencer` with read-only access to `/home`. (Before 2026-10-16 it was started by hand with `nohup`, which didn't survive reboots; after a reboot the tunnel gave *"channel 3: open failed: connect failed: Connection refused"*.)

1. **On the server**, check it's running: `systemctl status homelab-docs`. At the server itself, open http://127.0.0.1:8000/network-diagram.svg
2. **On your other computer**, open an SSH tunnel and leave that terminal open:
   ```bash
   ssh -L 8000:127.0.0.1:8000 spencer@192.168.1.179     # or spencer@spencer-server over Tailscale
   ```
   Then browse to **http://localhost:8000/network-diagram.svg**. `http://localhost:8000/` lists the folder.
3. **Closing the tunnel** (closing that terminal or typing `exit`) only closes the tunnel; the web server keeps running.
4. **Turn it off for good:** `sudo systemctl disable --now homelab-docs`. Turn it back on with `sudo systemctl enable --now homelab-docs`.
5. **Install or reinstall:** `sudo bash ~/Desktop/Claude/docs-server/install.sh` (it also stops any old hand-started `nohup` copy).
6. **"Connection refused" through the tunnel** means nothing is listening on port 8000 on the server. Check `systemctl status homelab-docs` and `journalctl -u homelab-docs -n 20`.

**Run the tunnel command on the PC**, not inside an SSH session on the server; otherwise the server tunnels to itself and the browser says "refused". (The GolfApp on 8001 doesn't need a tunnel: it's open to the LAN and tailnet, see 3.12.)

**On the phone:** `localhost` on the phone means the phone itself, so the tunnel approach doesn't work there. Share it to the tailnet only with `sudo tailscale serve --bg --https=8443 8000`, then open `https://spencer-server.tailnet-name.ts.net:8443/network-diagram.svg` with Tailscale connected. Stop sharing with `sudo tailscale serve --https=8443 off`. (Not currently enabled. Port 443 is the dashboard's and 8401 the trains app's, so don't use the plain `--bg 8000` form: it would replace the dashboard.)

**Load:** next to nothing. Measured at 0.0% CPU while idle and about 19 MB of RAM, so it's fine to leave running.
**Why localhost only:** binding to `0.0.0.0` would make it reachable from the whole LAN and tailnet, and it would also need a ufw rule for port 8000. The SSH tunnel avoids both.

## 8. Undo the gateway / exit-node setup
To go back from TV-only to everything through the Pi: `sudo bash ~/Desktop/Claude/pi-routing/tv-only-routing.sh undo` (also reinstall the pre-12-08 health check, which expects the Pi IP). To remove the gateway entirely:
```bash
sudo tailscale set --exit-node=
sudo rm /etc/sysctl.d/99-gateway.conf && sudo sysctl --system
sudo cp /etc/ufw/before.rules.bak-gateway /etc/ufw/before.rules
sudo ufw route delete allow in on enp2s0 out on tailscale0 from 192.168.1.0/24
sudo ufw reload
```
Leave the policy-routing dispatcher in place unless you also remove whatever needed rule 5209.

## 9. Open to-dos
- [x] ~~**PRIORITY: change how the exit node works so a Pi outage stops taking everything down.**~~ Done 2026-12-08: option 1, TV only (4.1, 4.3). Applied with `pi-routing/tv-only-routing.sh try` then `keep`; health check reinstalled (server = home IP, ifconfig.me = Pi IP; a Pi outage is now a warning). Checked: server and containers exit as the home IP, ifconfig.me as the Pi, DNS, tailnet and LAN fine, IPv6 fails fast, Cloudflare tunnel and Ship Tracker reconnected, all 13 Kuma monitors up, TV checked by Spencer.
  - Still worth doing: give this server an SSH key on the Pi (read-only use), so the next outage at the Pi's location can be diagnosed from the Pi's own log.
- [x] ~~**Upgrade to Ubuntu 26.04.1 LTS.**~~ Done 2026-10-20 over SSH ([UPGRADE-26.04.md](UPGRADE-26.04.md)).
- [ ] **Get off the pinned 6.14 kernel.** It gets no security updates on 26.04. Test kernel 7.0 with SATA link power management off (`ahci.mobile_lpm_policy=1` added to `GRUB_CMDLINE_LINUX_DEFAULT`), booting it once with `grub-reboot` so a bad boot falls back to 6.14. Watch `journalctl -k | grep ata4` under disk load. If it's clean, make 7.0 the default again. Otherwise try `libata.force=4.00:noncq`, or wait for a newer 7.0 point release. Take fresh backups first.
- [ ] **Dawarich 1.22.0 follow-up (added 2026-11-08):** on the map (http://192.168.1.179:3000/map), click the gear icon on the left edge to open Settings. Under **Track generation**, optionally turn on **Split Tracks at midnight** and press **Apply Settings**, then press **Recalculate tracks & stats**. Under **GPS Noise Filtering**, press **Re-evaluate past data** (press Apply Settings first if you changed a filter). Both run as background jobs, and settings stay locked until they finish.
- [x] **Trains app HTTPS (3.17, added 2026-11-19; serving on :8401, checked 2027-01-01):** run `sudo tailscale serve --bg --https=8401 http://127.0.0.1:8400` (Serve is already enabled), then on the iPhone open https://spencer-server.tailnet-name.ts.net:8401 and Add to Home Screen. Until then the app works over http, but the 📍 location button doesn't.
- [ ] **Wattson (3.21, added 2026-12-10; updated 2026-12-11):** in order: (1) score the 10k-example wake model (Colab run started 2026-12-11) on Spencer's recordings and switch shadow mode to it if it wins; (2) read shadow mode after a few days, then let the model wake Wattson; (3) tune-ups every week or two; (4) TV control step 1, free: the Samsung TV's network control (open apps, keys, power); (5) a "show me" viewer on the dashboard (photos/videos from Immich, files from `Files`); (6) decide a TV box for a custom TV "OS" (comparison in the voice-assistant README: Samsung + our own TV app free, or Nvidia Shield + our launcher); (7) room mic (speakerphone), then the distance test; later: Whisper tuned to Spencer's voice, shopping list, phone reminders. Plans and details live in the voice-assistant README's Where we left off.
- [ ] Remove the two unused packages: `sudo apt autoremove --purge` (`slirp4netns`, `libslirp0`).
- [ ] Reserve `192.168.1.179` for this server in the router's DHCP settings.
- [ ] **Dashboard (3.14): where we left off (2026-11-05 01:20).** Built and running at :7576 with real data everywhere: servers (picker for spencer-server/raspberrypi), Uptime Kuma, containers, activity with a page per message, Minecraft page + password console, weather for Murray Hill (5-day, hour-by-hour per day, rain times), 12-hour times, phone layout with a 6-tab bar (Terminal added 2026-11-11), Home Screen app. **Still open:**
  1. ~~Test the Minecraft console end to end.~~ Done 2026-11-05 18:15: **list** works from the dashboard. It first failed with "isn't running in its tmux session" because `start.sh` runs Java as a child, so tmux names the pane `sh`; the bridge now checks for Java in the pane's foreground job instead.
  2. ~~Check the phone layout on a real phone~~ Done 2026-11-05: looks and works fine on Spencer's phone.
  3. ~~Homarr retirement~~ Done 2026-11-11 (3.1).
  4. **Reserve the light plugs' IPs** in the router (Desk Lamp `192.168.1.184` / 00-00-5E-00-53-01, Couch Lamp `192.168.1.185` / 00-00-5E-00-53-02, Christmas lights `192.168.1.187` / 00-00-5E-00-53-03). If any one gets a new IP, its switch shows "Not answering" until `KASA_HOSTS` is updated.
- [x] ~~**Dashboard (3.14):** Kuma HTTP monitors **Dashboard** (`http://127.0.0.1:7576/ping`) and **Plex** (`http://127.0.0.1:32400/identity`)~~ added 2026-11-05: 60 s checks, ntfy alerts on, both on the `home` status page (9 monitors, all up). Plex's link dot is now green.
- [x] ~~**Retire Homarr**~~ Done 2026-11-11 (3.1). Folder archived in `~/Desktop/docker/_retired/`; delete it once you're sure.
- [x] ~~Uptime Kuma status page `home`: add the Homarr and GolfApp monitors~~ (done 2026-10-17; all 6 monitors on the page).
- [x] ~~Install the updated health check (GolfApp check)~~ (done 2026-10-17).
- [ ] **GolfApp (friend's repo):** course details for courses other than Indian Island (only it is built in; others depend on OpenStreetMap coverage). Ask which courses the owner plays; work on a branch plus pull request (3.12).
- [x] ~~Uptime Kuma notifications~~ (ntfy on all monitors, 2026-10-15).
- [ ] Beszel alerts (Pi offline, high temperature, and so on). Optional, since the health check and Uptime Kuma cover most of this.
- [x] ~~Second restic copy of the Minecraft backups on the new drive~~ (2026-11-23, part of `homelab-backup`, 3.18).
- [x] **Better CPU cooler** for the i7-4790K: tower cooler fitted 2026-12-16, turbo back on (`cpu-no-turbo` disabled), Wattson and Immich caps raised (2).
- [ ] **Proper SATA power for the 8TB drive** instead of a Molex-to-SATA adapter (the first one failed, 2): a SATA power cable for the PSU or a crimped-pin adapter. Check SMART 12/192 against the baseline (208/205) now and then.
- [x] ~~Install the 151 pending package updates~~ (done 2026-10-16; only `gnome-shell` asked for a reboot).
- [ ] **Seerr + Radarr** (on hold, researching). What was decided or found on 2026-10-15:
  - **Expected load:** Seerr :5055 (~150–250 MB RAM), Radarr :7878 (~200–350 MB). With a downloader added, also Prowlarr :9696 (~150–250 MB) and qBittorrent :8080 (~150–400 MB, 5–20% of a core while downloading). That's about **0.7–1.2 GB RAM** in total. Ports 5055/7878/9696/8080 were free.
  - **Radarr needs a download client plus indexers.** Options: qBittorrent + Prowlarr (torrents), SABnzbd + Prowlarr (Usenet, paid), or Seerr + Radarr only (library management, e.g. for ripped discs).
  - **⚠️ Legal/routing:** Docker traffic currently exits via the **Pi's** connection, so torrent activity would be attributed to whoever pays for the internet at the Pi's location. Use the home WAN (a policy rule like 5209 for the downloader's subnet), or a paid VPN with a kill switch. A VPN does **not** make downloading copyrighted content legal.
  - **Folder plan:** one `DATA_ROOT` (now `~/Desktop/Plex_Server`, later the new drive) holding `Movies/` and `downloads/` on the **same filesystem**, so Radarr hardlinks instead of copying. Set Radarr quality size limits (e.g. 1080p ≤ 10 GB).
- [ ] New drive for media: move `~/Desktop/Plex_Server/Movies`, then update the Plex library path. The old WD My Passport (Mac HFS+, 128 GB of 2011–2014 data, 4 unreadable metadata sectors) needs a Mac before it can be reused.
- [ ] **NAS / cloud storage on the new 8TB drive, shared with a friend** (planned 2026-11-09, decisions final 2026-11-13). **Built for Spencer only on 2026-11-23 (3.19)**: drive, Immich, Samba `Files`, backups, monitoring. **Still to do for the friend:** security checklist, quotas, his Immich + Samba accounts, Tailscale sharing; and moving the Plex movies to `media/`. Plan:
  - **Decided 2026-11-13:** Immich for photos and videos; Samba for files; internal SATA drive; the friend gets photos, videos and files; **500 GB each** to start; separate logins per person; no offsite backup for now.
  - **Drive:** internal SATA (6 ports on the board, only the SSD in use; needs a SATA data cable, a free power connector and a 3.5" bay). Mount point `/mnt/storage`, ext4 with quotas enabled at format time (`-O quota,project`), fstab by UUID with `nofail` and `prjquota`.
  - **Layout:** `media/` (Plex movies + downloads on the same filesystem, for hardlinks), `photos/` (Immich's library, managed by Immich, never edited by hand), `files/spencer/`, `files/<friend>/`, `files/shared/` (Samba), `backups/` (`server/`, `minecraft/`, `immich-db/`, root only).
  - **Photos and videos: Immich** (Docker, port 2283, folder `~/Desktop/docker/immich`). Its Postgres database and compose files stay on the SSD; only `photos/` is on the 8TB drive. Each person has their own Immich account and the phone app backs up the camera roll automatically. Expect about 2–4 GB RAM (15 GB total, about 8 GB free on 2026-11-13). Hardware transcoding through Quick Sync (`/dev/dri/renderD128`, Haswell: H.264 only) is optional.
  - **Files: Samba** (already installed, 445). Shares: `spencer` (Spencer only), `<friend>` (friend only), `shared` (both). Works as a network drive on Windows and Linux and in the iPhone Files app. File Browser is optional, only if Samba alone turns out to be awkward. No Nextcloud.
  - **Logins:** each person gets two accounts, one in Immich and one in Samba (they are separate systems; the same username and password can be used for both). The friend's Linux user exists only for Samba: `nologin` shell, no sudo, no docker.
  - **Space, 500 GB each:** split as **400 GB Immich quota** (set per user in Immich's admin page) **+ 100 GB files quota** (ext4 project quota on `files/<name>/`). Both are one-line changes later. Immich's quota counts originals only; thumbnails and transcoded videos add roughly 10–20 % on top. `shared/` gets its own 100 GB project quota.
  - **One drive means no redundancy, and no offsite copy for now** (decided 2026-11-13). Tell the friend. Until an offsite copy exists, nobody deletes photos from their phone or iCloud just because Immich has them. Revisit later (Backblaze B2 for `photos/` + `files/` only, or a swap with the friend).
  - **Order on drive day:**
    1. Before powering off, confirm the kernel pin is in the built boot menu: `sudo grep -E 'set default=|menuentry .*6.14.0-37' /boot/grub/grub.cfg` must show the 6.14 default and a matching entry (`/etc/default/grub` was last edited 5 minutes after the 2026-10-20 boot, so the pin in its current form has not been through a reboot yet; checked 2026-11-13: both lines present, re-check if a kernel update lands before drive day). Power off, install the drive, boot. **First thing after boot: `uname -r` must say `6.14.0-37-generic`**; if it says 7.0, write nothing, reboot holding Shift/Esc and pick 6.14 under Advanced options. Then run the section 5 health check (the dashboard and its two bridges were added after the last reboot, so this is their first one) and confirm the drive appears (`lsblk`, `smartctl -i`). Note which `ataN` port it is on. SMART long test (~12–16 h); write nothing until it passes.
    2. Before formatting: `mkdir /mnt/storage` and `sudo chattr +i /mnt/storage` on the empty SSD folder, so nothing can ever write to the SSD if the drive fails to mount. Then format, add to fstab, mount, create the folders with their owners (keep this as a script).
    4. Samba shares + Spencer's account; test from the PC and the phone.
    5. Immich: bring up, create Spencer's admin account, test with a handful of photos, then let the phone back up fully. Make the Immich stack and Samba wait for the mount (`RequiresMountsFor=/mnt/storage`, or a mount check in the compose start).
    6. Backups: the full-server backup and the Minecraft `restic copy` (below), plus Immich's nightly database dump into `backups/immich-db/` and its compose/`.env` in the server backup.
    7. Monitoring: health check (mounted, SMART, usage %, quotas), watchdog, Beszel, Kuma monitor for Immich, a dashboard card, and these docs.
    8. Move the Plex movies to `media/` and update the library path.
    9. Friend last: Immich account + Samba user + quotas, then the Tailscale steps under "Getting the friend onto Tailscale" below, then retest every login.
  - Don't test kernel 7.0 the same week as adding the SATA drive.
  - **Getting the friend onto Tailscale** (planned 2026-11-13; they have no Tailscale access yet, and they are **not** the `friend-pc`/a-friend@ friend):
    3. **Friend's side:** create a Tailscale account (Google, Apple or Microsoft sign-in), install the app on each phone/PC that will connect, sign in.
    4. **Spencer's side:** admin console → Machines → `spencer-server` → Share → send the invite link. The friend opens it while signed in and accepts; the server then shows up in their Tailscale app.
    6. **Then give them:** Immich app server URL `http://spencer-server.tailnet-name.ts.net:2283` (or the `100.x` address), Samba `smb://spencer-server.tailnet-name.ts.net/<friend>` and `/shared`, and their two logins. Plain `http` is fine here: Tailscale already encrypts the connection end to end.
    7. **Tell the friend:** Tailscale must be connected on the phone for Immich to back up (iPhone allows one VPN at a time); the first full backup goes over both homes' internet and can take days; one drive, no second copy.
    - **iPhone:** Tailscale app + Immich app (server URL above, turn on background backup); files through the Files app → ⋯ → Connect to Server → `smb://spencer-server.tailnet-name.ts.net`.
  - **Open questions:** none. Everything waits for the drive.
- [x] **Automatic full-server backup to the 8TB drive**: **built 2026-11-23 as `homelab-backup` (3.18)**; the plan below is kept for reference (planned 2026-11-11). Goal: if the SSD dies, rebuild Spencer-Server from this backup. Small on the drive, grows only with real changes, fully automatic like `mc-backup`.
  - **Tool:** restic (already used by `mc-backup`, same restore habits). Encrypted, compressed, deduplicated: unchanged files cost nothing on later runs, so the repo grows only by what actually changed. Repo: `/mnt/storage/backups/server/`, owned by root, not readable or writable by the friend's account. Password in a root-only file like `mc-backup`'s, plus a copy in the password manager.
  - **What's in it** (measured 2026-11-11, about 5 GB before compression): `/etc` (ufw, NetworkManager dispatcher, Samba, sshd, fstab, cron), `/usr/local/bin` + the `homelab-*` systemd units, `/var/lib/tailscale`, `~/Desktop/Claude`, `~/Desktop/docker` (compose files, `.env`s, Kuma/Beszel/dashboard data), `~/Desktop/GolfApp`, `~/repos`, `~/.ssh`, `~/dawarich-backups`, the user crontab, Plex's data folder **minus** `Cache/` and `Media/` (rebuildable), plus a fresh `pg_dump` of Dawarich and package lists (`apt-mark showmanual`, `snap list`) written just before each run.
  - **Not in it:** Docker images (re-pulled), Plex movies and other media (replaceable and already on the big drive), the Minecraft world (its own restic repo; `restic copy` it to the drive nightly as planned above), `/var/backups/homelab` (rollback copies, short-lived), the NAS folders (separate decision, see the security checklist's restic item).
  - **Consistent databases:** SQLite (Uptime Kuma, Beszel) copied with `sqlite3 .backup` into a staging folder first, so nothing is stopped; Dawarich via `pg_dump`; Plex DB from Plex's own nightly DB backups in its data folder.
  - **Keeping it small but flexible ("dynamic"):** retention `--keep-daily 7 --keep-weekly 4 --keep-monthly 12`, then `prune`. A **size budget** in the config (start at 100 GB, about 1.25 % of the drive): if the repo goes over it, the script automatically drops the oldest monthlies, then weeklies, until it's under, and pushes a ⚠️. As the server grows, raise the budget with one line in the config. Expected real size: about 3–6 GB at first, plus well under 1 GB a month.
  - **Schedule:** `homelab-backup.timer` at **05:00** (`After=homelab-updater.service`, so it never overlaps the 04:00 updates), `nice`/`ionice` so the server stays responsive. Skips with a 🚨 push if `/mnt/storage` isn't mounted, so it can never fill the SSD. `Persistent=true` so a missed run catches up after a reboot.
  - **Checks:** `restic check` weekly, plus `--read-data-subset=5%` monthly to catch disk rot. The 08:00 health check warns if the last good backup is over 26 h old, fails over 72 h, and shows repo size against the budget. Pushes on failure only, like the others.
  - **Restore:** `sudo homelab-backup list` / `restore <id> <path>` / `mount` (browse snapshots as folders), plus a written "rebuild from scratch" runbook in COMMANDS.md: reinstall Ubuntu, restore `/etc` + home, reinstall packages from the list, `docker compose up -d`, restore DBs. Test a real restore of one folder and one database once after setup.
  - **Later:** an offsite copy (Backblaze B2 or a swap with the friend) with `restic copy`, since the drive and the server sit in the same room.
- [ ] Consider restricting the Pi's Beszel agent to listen only on its Tailscale IP.
- [x] ~~Homarr widgets: Beszel Grid, Notifications (ntfy), Minecraft, Weather, Clock~~ (2026-10-15).
