"""Layout tests for index.html, in a real browser with a made-up API (no server, no real data, no passwords).

  docker run --rm --ipc=host -v "$PWD":/src:ro -w /src mcr.microsoft.com/playwright/python:v1.49.0-noble \
    sh -c 'pip install -q playwright==1.49.0 && python -B -m unittest test_layout'

What they hold: a PC (1001px and up) has a sidebar and only four cards on Home; a tablet and a phone keep every
card in the old order; and a problem on a card that isn't on the PC's Home still shows in the sidebar.
"""
import copy
import json
import os
import re
import time
import unittest

from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
NOW = int(time.time() * 1000)


def machine(name):
    return {"id": name, "name": name, "status": "up", "os": "Linux", "cpu_model": "CPU", "cpu": 5, "ram": [4, 16], "disk": [70, 450],
            "drives": [], "temp": 50, "uptime": 90000, "spark": [[NOW - (72 - i) * 1200e3, i % 9] for i in range(73)]}


def container(name):
    return {"name": name, "slug": name, "stack": "Stack", "state": "running", "health": "healthy", "started": NOW - 9e6, "cpu": 1,
            "mem": 100, "limit": 256}


SUMMARY = {
    "now": NOW, "health": {"level": "ok", "text": "All systems normal", "items": []}, "uptime": 90000, "errors": {}, "waiting": [],
    "apps": [{"name": "Plex", "icon": "plex", "port": 32400, "state": "up"}],
    "friend": {"name": "Pal", "links": [{"name": "Pal site", "glyph": "PS", "url": "https://example.com/pal"}], "monitors": ["Monitor 14"]},
    "shortcuts": [{"name": "GitHub", "glyph": "GH", "url": "https://example.com"}],
    "machines": [machine("spencer-server"), machine("raspberrypi")],
    "monitors": [{"id": i, "name": f"Monitor {i}", "status": 1, "beats": [1] * 30, "uptime24": 100} for i in range(1, 15)],
    "containers": [container(f"box{i}") for i in range(14)],
    "minecraft": {"online": True, "players": 0, "max": 20, "names": [], "version": "1", "address": "a", "motd": ""},
    "weather": {"temp": 40, "text": "Clear", "place": "NYC", "next_rain": None},
    "lights": [{"id": f"l{i}", "name": f"Lamp {i}", "host": "h", "online": True, "on": i == 0, "since": None} for i in range(3)],
    "activity": [{"id": f"e{i}", "t": NOW - i * 3.6e6, "sev": "ok", "cat": "backup", "title": f"Event {i}", "body": "Something happened", "src": "x",
                  "lines": []} for i in range(25)],
}
PC_HOME = {"servers-panel", "trains-panel", "lights-panel", "activity-panel"}
# what Home showed before the sidebar (2026-12-31), top to bottom
PHONE_HOME = ["lights-panel", "trains-panel", "wa-panel", "servers-panel", "uptime-panel", "containers-panel", "mc-panel", "term-panel",
              "activity-panel"]


class Layout(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()

    def open(self, width, height=900, hash="", summary=SUMMARY, connected=True):
        page = self.browser.new_page(viewport={"width": width, "height": height})
        page.set_default_timeout(5000)
        self.addCleanup(page.close)
        self.errors = []
        page.on("pageerror", lambda e: self.errors.append(str(e)))
        replies = {"/api/auth/status": {"authed": True, "configured": True, "idle_minutes": 10}, "/api/summary": summary,
                   "/api/wattson/version": {"version": 1, "connected": connected, "latest": None, "next": []},
                   "/api/terminal": {"configured": True, "unlocked": False, "bridge": True, "session": False},
                   "/api/activity": {"events": SUMMARY["activity"], "days": 30, "summary": {"waiting": []}}}

        def answer(route):
            path = re.sub(r"^https?://[^/]+|\?.*$", "", route.request.url)
            if not route.request.url.startswith("http://dash.test"):
                return route.abort()
            if path == "/":
                return route.fulfill(body=HTML, content_type="text/html")
            if path.startswith("/icons/") and os.path.exists(HERE + path):
                return route.fulfill(path=HERE + path, content_type="image/svg+xml")
            if path in replies:
                return route.fulfill(body=json.dumps(replies[path]), content_type="application/json")
            return route.fulfill(status=404, body="{}", content_type="application/json")

        page.route("**/*", answer)
        page.goto("http://dash.test/" + hash)
        page.wait_for_function("document.querySelector('#health').textContent.includes('normal')")
        return page

    def cards(self, page):
        """Ids of the cards on Home that can be seen, top to bottom then left to right."""
        return page.evaluate("""() => [...document.querySelectorAll('#view-home .panel')].filter(p => p.getClientRects().length)
            .map(p => [p.id, p.getBoundingClientRect()]).sort((a, b) => a[1].top - b[1].top || a[1].left - b[1].left).map(x => x[0])""")

    def box(self, page, sel):
        return page.locator(sel).bounding_box()

    def no_sideways_scroll(self, page):
        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth - innerWidth"), 0)

    def test_pc_home_has_only_the_four_cards(self):
        for width in (1001, 1366, 1920, 2560):
            with self.subTest(width=width):
                page = self.open(width)
                self.assertEqual(set(self.cards(page)), PC_HOME)
                self.assertEqual(page.locator("#feed .ev").count(), 12)   # 900 px tall: not the long list
                self.no_sideways_scroll(page)

    def test_pc_sidebar_is_on_the_left_under_the_top_bar(self):
        for width in (1001, 1366, 1920):
            with self.subTest(width=width):
                page = self.open(width)
                nav, top, home = (self.box(page, s) for s in (".tabbar", ".top", "#view-home"))
                self.assertGreaterEqual(nav["y"], top["y"] + top["height"])
                self.assertLessEqual(nav["x"] + nav["width"], home["x"])
                self.assertEqual(page.locator(".tabbar a:visible").count(), 11)
                self.assertTrue(page.locator("#apps a").first.is_visible() and page.locator("#shortcuts a").first.is_visible())

    def test_pc_cards_do_not_overlap_and_activity_lines_up(self):
        page = self.open(1920, 1080)
        b = {c: self.box(page, "#" + c) for c in PC_HOME}
        for one in b:
            for two in b:
                if one < two:
                    p, q = b[one], b[two]
                    apart = (p["x"] + p["width"] <= q["x"] or q["x"] + q["width"] <= p["x"] or p["y"] + p["height"] <= q["y"]
                             or q["y"] + q["height"] <= p["y"])
                    self.assertTrue(apart, f"{one} overlaps {two}")
        act, lights = b["activity-panel"], b["lights-panel"]
        self.assertAlmostEqual(act["y"] + act["height"], lights["y"] + lights["height"], delta=2)

    def test_new_tabs_open_and_are_marked(self):
        page = self.open(1440)
        for tab, rows, count in (("containers", "tr[data-href]", 14), ("uptime", ".mon", 13), ("friend", ".mon", 1)):
            page.click(f'.tabbar a[data-tab="{tab}"]')
            page.wait_for_selector(f"#view-detail {rows}")
            self.assertEqual(page.locator(f"#view-detail {rows}").count(), count)
            self.assertEqual(page.locator('.tabbar a[aria-current="page"]').get_attribute("data-tab"), tab)
            self.assertFalse(page.locator("#view-home").is_visible())
            self.no_sideways_scroll(page)
        page.click('.tabbar a[data-tab="home"]')
        self.assertEqual(set(self.cards(page)), PC_HOME)
        self.assertEqual(self.errors, [])

    def test_servers_tab_opens_the_page_on_pc_and_the_picker_on_a_phone(self):
        page = self.open(1440)
        page.click('.tabbar a[data-tab="server"]')
        self.assertTrue(page.url.endswith("#server-spencer-server"))
        self.assertTrue(page.locator("#server-sheet").is_hidden())
        page = self.open(390, 844)
        page.click('.tabbar a[data-tab="server"]')
        self.assertTrue(page.locator("#server-sheet").is_visible())

    def test_pc_page_reaches_both_edges(self):
        for width in (1366, 1920, 2560):
            with self.subTest(width=width):
                page = self.open(width)
                nav, home = self.box(page, ".tabbar"), self.box(page, "#view-home")
                self.assertLessEqual(nav["x"], 24)
                self.assertLessEqual(width - home["x"] - home["width"], 24)

    def test_pc_cards_end_as_far_from_the_bottom_as_the_top_bar_starts(self):
        # as much on it as the real one: ten server links (two rows on a laptop) and a server with a second drive
        full_size = copy.deepcopy(SUMMARY)
        full_size["apps"] = [{"name": f"Server app {i}", "glyph": "SA", "port": 8000 + i, "state": "up"} for i in range(10)]
        full_size["machines"][0]["drives"] = [{"name": "Storage", "used": 9, "total": 7400}]
        for width, height in ((1440, 900), (1920, 940), (1920, 1080), (2560, 1440), (1366, 600)):   # the last one has to scroll
            with self.subTest(width=width, height=height):
                page = self.open(width, height, summary=full_size)
                full = page.evaluate("document.documentElement.scrollHeight")
                top = self.box(page, ".top")["y"]
                for card in ("#lights-panel", "#trains-panel", "#activity-panel"):
                    b = self.box(page, card)
                    self.assertAlmostEqual(full - b["y"] - b["height"], top, delta=1, msg=card)
                if height > 600:
                    self.assertEqual(full, height)   # fills the screen without needing to scroll

    def test_pc_wrapped_links_line_up_under_the_first(self):
        apps = [{"name": f"Server app {i}", "glyph": "SA", "port": 8000 + i, "state": "up"} for i in range(16)]
        page = self.open(1366, summary={**SUMMARY, "apps": apps})
        rows = {}
        for a in page.locator("#apps a").all():
            b = a.bounding_box()
            rows.setdefault(round(b["y"]), []).append(b["x"])
        self.assertGreater(len(rows), 1)
        self.assertEqual(len({round(min(x)) for x in rows.values()}), 1)
        self.assertAlmostEqual(self.box(page, "#shortcuts a:first-of-type")["x"], min(rows[min(rows)]), delta=1)

    def test_pc_labels_fit_before_the_links_load(self):
        page = self.open(1440)
        page.evaluate("document.querySelectorAll('.launch .link').forEach(a => a.remove())")
        strip, first, second = (self.box(page, s) for s in (".launch", "#apps .group-label", "#shortcuts .group-label"))
        self.assertLessEqual(first["y"] + first["height"], second["y"])
        self.assertLessEqual(second["y"] + second["height"], strip["y"] + strip["height"])

    def test_cpu_graph_covers_a_day_and_shows_a_gap(self):
        def lines(page, i):   # the x of every point, one list per unbroken line (the graph is 240 wide)
            d = page.locator("#machines .machine").nth(i).locator("svg path").nth(1).get_attribute("d")
            return [[float(x) for x in re.findall(r"[ML]?([\d.]+) [\d.]+", part)] for part in d.split("M") if part]
        s = copy.deepcopy(SUMMARY)
        day = s["machines"][0]["spark"]
        s["machines"][1]["spark"] = [p for p in day if not NOW - 18 * 3.6e6 < p[0] < NOW - 6 * 3.6e6]   # off for 12 hours
        page = self.open(1440, summary=s)
        self.assertIn("CPU, last 24 hours", page.locator("#machines").inner_text())
        whole, = lines(page, 0)
        self.assertAlmostEqual(whole[0], 0, delta=2)
        self.assertAlmostEqual(whole[-1], 240, delta=2)
        before, after = lines(page, 1)
        self.assertAlmostEqual(before[-1], 60, delta=5)    # 18 hours ago = a quarter of the way
        self.assertAlmostEqual(after[0], 180, delta=5)     # 6 hours ago = three quarters

    def test_friends_things_are_only_on_their_tab(self):
        page = self.open(1440)
        self.assertEqual(page.locator("#shortcuts a:visible").count(), 1)
        self.assertNotIn("Pal", page.locator("#view-home").inner_text())
        page.click('.tabbar a[data-tab="friend"]')
        page.wait_for_selector("#view-detail .mon")
        self.assertIn("Pal site", page.locator("#view-detail").inner_text())
        self.assertIn("Monitor 14", page.locator("#view-detail").inner_text())
        page = self.open(390, 844)   # a phone has no room for the tab: one link at the end of the shortcuts
        self.assertNotIn("Monitor 14", page.locator("#monitors").inner_text())
        page.locator('#shortcuts a[href="#friend"]').click()
        page.wait_for_selector("#view-detail .mon")

    def test_friends_problem_is_on_their_tab_not_mine(self):
        s = copy.deepcopy(SUMMARY)
        s["monitors"][13]["status"] = 0
        page = self.open(1440, summary=s)
        self.assertEqual(page.locator("#nb-friend").inner_text(), "1 down")
        self.assertEqual(page.locator("#nb-uptime").inner_text(), "")

    def test_no_friend_in_the_config(self):
        page = self.open(1440, summary={**SUMMARY, "friend": None})
        self.assertTrue(page.locator("#friend-tab").is_hidden())
        self.assertEqual(self.errors, [])

    def test_server_links_have_icons_with_a_status_dot(self):
        page = self.open(1440)
        page.wait_for_function("document.querySelector('#apps .glyph img').naturalWidth > 0")
        for logo in ("plex", "beszel", "dawarich"):   # square, and two taller than wide: all stay inside the icon's box
            fits = page.evaluate("""async (logo) => { const i = document.querySelector('#apps .glyph img'); i.src = `/icons/${logo}.svg`; await i.decode();
                const a = i.getBoundingClientRect(), b = i.parentElement.getBoundingClientRect(); return a.height <= b.height + 0.5 && a.width <= b.width + 0.5; }""", logo)
            self.assertTrue(fits, logo)
        self.assertEqual(page.locator("#shortcuts .glyph").first.inner_text(), "GH")   # no icon set: its letters
        self.assertEqual(page.locator("#apps .glyph .dot.up").count(), 1)
        app, short = (self.box(page, f"{s} a:first-of-type .glyph") for s in ("#apps", "#shortcuts"))
        self.assertEqual((app["width"], app["height"]), (short["width"], short["height"]))   # same icon as the shortcuts

    def test_healthy_sidebar_is_quiet(self):
        self.assertEqual(self.open(1440).locator(".tabbar .badge:visible").count(), 0)

    def test_problems_show_in_the_sidebar(self):
        s = copy.deepcopy(SUMMARY)
        s["containers"][0]["state"] = "exited"
        s["containers"][1]["health"] = "unhealthy"
        s["monitors"][0]["status"] = 0
        s["machines"][1]["status"] = "down"
        s["minecraft"] = {"online": False}
        page = self.open(1440, summary=s, connected=False)
        page.wait_for_selector("#nb-wattson:visible")
        for tab, text in (("containers", "2 down"), ("uptime", "1 down"), ("server", "1 down"), ("minecraft", "off"), ("wattson", "off")):
            self.assertEqual(page.locator(f"#nb-{tab}").inner_text(), text)
            self.assertIn("bad", page.locator(f"#nb-{tab}").get_attribute("class"))

    def test_phone_and_tablet_are_unchanged(self):
        for width, tabs in ((390, 8), (700, 8), (701, 0), (1000, 0)):
            with self.subTest(width=width):
                page = self.open(width, 844)
                self.assertEqual(self.cards(page), PHONE_HOME)
                self.assertEqual(page.locator(".tabbar a:visible").count(), tabs)
                self.assertEqual(page.locator(".tabbar .badge:visible").count(), 0)
                self.assertEqual(page.locator("#feed .ev").count(), 5)
        page = self.open(390, 844)
        nav = self.box(page, ".tabbar")
        self.assertAlmostEqual(nav["y"] + nav["height"], 844, delta=1)

    def test_resizing_between_pc_and_phone(self):
        page = self.open(1440)
        page.set_viewport_size({"width": 390, "height": 844})
        self.assertEqual(self.cards(page), PHONE_HOME)
        page.set_viewport_size({"width": 1440, "height": 900})
        self.assertEqual(set(self.cards(page)), PC_HOME)
        self.assertEqual(self.errors, [])


class Icons(unittest.TestCase):
    def test_every_icon_in_the_config_exists_and_is_a_plain_picture(self):
        with open(os.path.join(HERE, "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        links = cfg["apps"] + cfg["shortcuts"] + (cfg.get("friend") or {}).get("links", [])
        for name in {x["icon"] for x in links if x.get("icon")} | {"person"}:
            with self.subTest(icon=name), open(os.path.join(HERE, "icons", name + ".svg"), encoding="utf-8") as f:
                svg = f.read()
                self.assertIn("<svg", svg)
                self.assertNotRegex(svg, r"(?i)<script|\son\w+=|<foreignObject|href=[\"']https?:")


if __name__ == "__main__":
    unittest.main()
