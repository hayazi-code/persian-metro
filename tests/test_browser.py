"""Browser regressions for the actual SVG map; no external service required.

Run from repository root: python -m unittest discover -s tests -v
"""
import re
import threading
import time
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
ARTIFACTS = ROOT / "qa-artifacts"
# Explicit inventory rather than relying on the current DOM to define success.
ROUTES = set("1234567ACEBDFMGJZLNQRWS") | {"SI"}

CARTOGRAPHIC_SYMBOL_OVERLAPS = """() => {
    const map = document.getElementById('map');
    const project = g => {
        const b = g.getBBox(), m = g.getScreenCTM();
        const p = [[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]]
            .map(([x,y]) => new DOMPoint(x,y).matrixTransform(m));
        const x = Math.min(...p.map(v => v.x)), y = Math.min(...p.map(v => v.y));
        return new DOMRect(x,y,Math.max(...p.map(v => v.x))-x,Math.max(...p.map(v => v.y))-y);
    };
    const rect = b => [b.x,b.y,b.width,b.height].map(n => +n.toFixed(3));
    const intersection = (a,b) => {
        const w = Math.min(a.right,b.right) - Math.max(a.left,b.left);
        const h = Math.min(a.bottom,b.bottom) - Math.max(a.top,b.top);
        return [w,h];
    };
    const significant = ([w,h]) => w >= .5 && h >= .5 && w*h >= .75;
    const nodes = [...map.querySelectorAll('g[data-kind],g[data-adaptive-kind]')]
        .filter(g => g.matches('g[data-adaptive-kind]') || [
            'major','station','neighborhood','borough','park','water','geo','rail','road','airport'
        ].includes(g.dataset.kind));
    const symbols = [...map.querySelectorAll(
        'g[id^="fa-path"][aria-label^="خط "],g[data-kind="route"],[id^="circle"],path:is(.st68,.st84)'
    )].filter(g => !g.closest('defs,.metro-legend-part')).map(g => {
        const roundel = g.matches('g[id^="fa-path"]');
        const dot = g.id.startsWith('circle');
        let b, projected;
        if (roundel) {
            const m = g.getScreenCTM(), c = new DOMPoint(26,26).matrixTransform(m);
            const r = 26 * Math.hypot(m.a,m.c);
            b = projected = new DOMRect(c.x-r,c.y-r,2*r,2*r);
        } else {
            b = g.getBoundingClientRect();
            if (dot && Math.max(b.width,b.height) > 20 * map.getScreenCTM().a + .01) return null;
            projected = project(g);
        }
        return {id:g.id,kind:roundel?'roundel':dot?'dot':g.matches('path')?'airport':'route',b,projected};
    }).filter(o => o && o.b.width > 0 && o.b.height > 0);
    return nodes.filter(g => getComputedStyle(g).visibility === 'visible')
        .flatMap(g => {
            const a = g.getBoundingClientRect();
            const projected = project(g);
            return symbols.filter(o => significant(intersection(a,o.b))).map(o => {
                const measured = intersection(a,o.b), geometric = intersection(projected,o.projected);
                return {label:g.getAttribute('aria-label')||g.id,labelId:g.id,symbol:o.id,kind:o.kind,
                    measured:measured.map(n=>+n.toFixed(3)),geometric:geometric.map(n=>+n.toFixed(3)),
                    labelRect:rect(a),labelProjected:rect(projected),
                    symbolRect:rect(o.b),symbolProjected:rect(o.projected),
                    geometricOverlap:significant(geometric),
                    scale:+map.getScreenCTM().a.toFixed(5)};
            });
        });
}"""


def varint(n):
    data = bytearray()
    while n >= 128:
        data.append((n & 127) | 128)
        n >>= 7
    data.append(n)
    return bytes(data)


def number(field, value):
    return varint(field << 3) + varint(value)


def message(field, value):
    if isinstance(value, str):
        value = value.encode()
    return varint((field << 3) | 2) + varint(len(value)) + value


def fixture(with_trains=True, station="239", route="2"):
    """Minimal GTFS-RT FeedMessage with six trips per direction at Franklin Av."""
    now = int(time.time())
    result = message(1, message(1, "2.0") + number(3, now))
    if not with_trains:
        return result
    for direction in ("N", "S"):
        for i in range(6):
            trip_id = f"fixture-{direction}-{i}"
            trip = message(1, trip_id) + message(5, route)
            arrival = now + 120 + 60 * i + (30 if direction == "S" else 0)
            stop = (
                message(2, number(2, arrival))
                + message(3, number(2, arrival + 20))
                + message(4, station + direction)
            )
            dest = message(4, "247" + direction)
            update = message(1, trip) + message(2, stop) + message(2, dest)
            result += message(2, message(1, trip_id) + message(3, update))
    return result


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class MapBrowserTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        ARTIFACTS.mkdir(exist_ok=True)
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT))
        )
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.origin = f"http://127.0.0.1:{cls.server.server_port}"
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.addClassCleanup(cls.pw.stop)

    def open_map(self, device=None, engine="chromium", feed_mode="fixture", station="239", route_id="2"):
        browser = getattr(self.pw, engine).launch()
        self.addCleanup(browser.close)
        context = browser.new_context(
            **(self.pw.devices[device] if device else {"viewport": {"width": 1440, "height": 1000}}),
            reduced_motion="reduce",
            service_workers="block",
        )
        self.addCleanup(context.close)
        page = context.new_page()
        page.set_default_timeout(20000)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))

        def intercept(route):
            url = route.request.url
            parsed = urlparse(url)
            if url.startswith(self.origin + "/"):
                route.continue_()
            elif parsed.hostname == "api-endpoint.mta.info":
                if feed_mode == "offline":
                    route.fulfill(status=503, headers={"access-control-allow-origin": "*"})
                else:
                    suffix = parsed.path.lower()
                    body = fixture(suffix.endswith("gtfs") and feed_mode != "empty", station, route_id)
                    route.fulfill(status=200, body=body, headers={
                        "content-type": "application/x-protobuf",
                        "access-control-allow-origin": "*",
                    })
            else:
                # Fonts and any other third-party assets are intentionally offline.
                route.abort()

        page.route("**/*", intercept)
        # Register before navigation so even startup failures retain evidence.
        def evidence():
            page.screenshot(path=str(ARTIFACTS / (self._testMethodName + ".png")), timeout=15000)
            self.assertEqual(errors, [], "Uncaught JavaScript errors")
        self.addCleanup(evidence)
        page.goto(self.origin + "/index.html", wait_until="domcontentloaded")
        expect(page.locator("#map")).to_be_visible(timeout=60000)
        expect(page.locator("#lines button[data-line]")).to_have_count(24, timeout=60000)
        expect(page.locator("html")).to_have_attribute("lang", "fa")
        expect(page.locator("html")).to_have_attribute("dir", "rtl")
        return page

    def menu(self, page):
        if page.locator("#toggle").get_attribute("aria-expanded") != "true":
            page.locator("#toggle").click()
        expect(page.locator("#lines .route-grid")).to_be_visible()

    def select(self, page, route):
        self.menu(page)
        page.locator(f'#lines button[data-line="{route}"]').click()
        expect(page.locator("#map")).to_have_class(re.compile(r"\bline-focus\b"))
        expect(page.locator("#line-explorer-details")).to_be_visible()
        self.assertGreater(page.locator(".line-explorer-stops button[data-station-id]").count(), 0)
        # Phone route browsing uses a full-width panel, so map overlays stay
        # hidden until the user returns to the map.
        chip = page.locator("#line-explorer-chip")
        if page.viewport_size["width"] <= 700:
            expect(chip).to_be_hidden()
        else:
            expect(chip).to_be_visible()
        self.assertGreater(page.locator("#map .line-lit").count(), 0)
        self.assertGreater(page.locator("#map .line-background-dimmed").count(), 0)

    def clear(self, page):
        page.locator("#line-explorer-details").get_by_role("button", name="همهٔ خطوط").click()
        expect(page.locator("#map")).not_to_have_class(re.compile(r"\bline-focus\b"))
        expect(page.locator("#map .line-lit, #map .line-background-dimmed, #map .line-context-dimmed, #map .line-transfer-relevant, #map .line-transfer-muted")).to_have_count(0)

    def test_interactive_map_loads_once_and_batches_wheel_zoom(self):
        page = self.open_map()
        result = page.locator("#map").evaluate("""async map => {
            const requests = performance.getEntriesByType('resource')
                .filter(entry => new URL(entry.name).pathname.endsWith('/map.svg'))
                .map(entry => entry.initiatorType);
            const {left, top, width, height} = map.getBoundingClientRect();
            const initialWidth = map.viewBox.baseVal.width;
            let writes = 0;
            const observer = new MutationObserver(records => writes += records.length);
            observer.observe(map, {attributeFilter: ['viewBox']});
            // Dispatch a burst before the browser can paint.
            for (let i = 0; i < 8; i++) {
                map.dispatchEvent(new WheelEvent('wheel', {
                    clientX: left + width / 2, clientY: top + height / 2,
                    deltaY: -10, cancelable: true,
                }));
            }
            const immediateWrites = observer.takeRecords().length;
            await new Promise(requestAnimationFrame);
            const frameWrites = writes + observer.takeRecords().length;
            observer.disconnect();
            return {requests, immediateWrites, frameWrites,
                    ratio: map.viewBox.baseVal.width / initialWidth};
        }""")
        self.assertEqual(result["requests"], ["fetch"])
        self.assertEqual(result["immediateWrites"], 0)
        self.assertEqual(result["frameWrites"], 1)
        self.assertAlmostEqual(result["ratio"], 0.8728426325, places=6)

    def test_desktop_mouse_drag_and_keyboard_navigation(self):
        page = self.open_map()
        page.locator("#plus").click()
        page.locator("#plus").click()
        map_view = page.locator("#map")
        box = map_view.bounding_box()
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        original = map_view.evaluate("map => map.viewBox.baseVal.x")
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x + 70, y, steps=4)
        page.mouse.up()
        page.wait_for_function("x => document.querySelector('#map').viewBox.baseVal.x < x", arg=original)
        expect(page.locator("#live-board")).to_be_hidden()
        map_view.focus()
        moved = map_view.evaluate("map => map.viewBox.baseVal.x")
        page.keyboard.press("ArrowRight")
        self.assertGreater(map_view.evaluate("map => map.viewBox.baseVal.x"), moved)
        width = map_view.evaluate("map => map.viewBox.baseVal.width")
        page.keyboard.press("+")
        self.assertLess(map_view.evaluate("map => map.viewBox.baseVal.width"), width)

    def test_neighborhood_typography_is_scoped_and_font_failure_is_safe(self):
        page = self.open_map()
        neighborhoods = page.locator('#map g[data-kind="neighborhood"], #map g[data-adaptive-kind="neighborhood"]')
        expect(neighborhoods).to_have_count(106)
        expect(page.locator('#map g[data-kind="geo"]')).to_have_count(8)
        upper_east = page.locator("#map #fa-g481")
        expect(upper_east).to_have_attribute("data-kind", "neighborhood")
        # All third-party fonts are blocked by open_map; vector outlines remain.
        expect(upper_east.locator("path")).to_have_count(1)
        expect(page.locator("#map text.neighborhood-lettering")).to_have_count(0)
        self.assertTrue(upper_east.locator("path").evaluate(
            "(n) => getComputedStyle(n).fill !== getComputedStyle(document.querySelector('#map g[data-kind=station] path')).fill"
        ))
        # Exercise the replacement geometry with an offline font-load stub.
        # This tests the DOM and bounding boxes, not the appearance of actual Naskh.
        page.add_init_script("""(() => {
            const load = document.fonts.load.bind(document.fonts);
            document.fonts.load = (font, text) => font.includes('Noto Naskh Arabic')
                ? Promise.resolve([{status: 'loaded'}]) : load(font, text);
        })()""")
        page.reload(wait_until="domcontentloaded")
        expect(upper_east.locator("text.neighborhood-lettering")).to_have_text("آپر ایست ساید", timeout=60000)
        expect(page.locator("#map text.neighborhood-lettering")).to_have_count(106)
        expect(upper_east.locator("path")).to_have_count(0)
        self.assertIn("Noto Naskh Arabic", upper_east.locator("text").evaluate("(n) => getComputedStyle(n).fontFamily"))
        expect(page.locator('#map g[data-kind="geo"] text.neighborhood-lettering, #map g[data-kind="station"] text.neighborhood-lettering, #map g[data-kind="major"] text.neighborhood-lettering, #map g[data-kind="park"] text.neighborhood-lettering')).to_have_count(0)

    def test_city_hall_approved_translation(self):
        page = self.open_map()
        city_hall = page.locator("#map #fa-g18500")
        complex_label = page.locator("#map #fa-new_12660")
        expect(city_hall).to_have_attribute("aria-label", "عمارت شهرداری")
        expect(complex_label).to_have_attribute("aria-label", "خیابان چمبرز ـ پل بروکلین ـ عمارت شهرداری")
        expect(city_hall.locator("text.city-hall-lettering")).to_have_text("عمارت شهرداری")
        expect(complex_label.locator("text.city-hall-lettering")).to_have_text("عمارت شهرداری")
        expect(complex_label.locator("path")).to_have_count(2)
        expect(page.locator('#map g[data-kind="station"][aria-label*="تالار شهر"]')).to_have_count(0)
        for route, stop in (("R", "R24"), ("6", "640")):
            self.select(page, route)
            expect(page.locator(f'.line-explorer-stops button[data-station-id="{stop}"]')).to_contain_text("عمارت شهرداری")
            self.clear(page)

    def test_all_route_controls_select_and_reset(self):
        page = self.open_map()
        routes = page.locator("#lines button[data-line]").evaluate_all(
            "(nodes) => nodes.map(n => n.dataset.line)"
        )
        self.assertEqual(set(routes), ROUTES)
        self.assertEqual(len(routes), 24)
        self.menu(page)
        families = page.locator("#lines .route-family").evaluate_all(
            "(rows) => rows.map(row => Array.from(row.querySelectorAll('button[data-line]'), b => b.dataset.line))"
        )
        self.assertEqual(families, [list(x) for x in ("123", "456", "7", "ACE", "BDFM", "G", "JZ", "L", "NQRW", "S")] + [["SI"]])
        buttons = page.locator("#lines .route-family button")
        self.assertTrue(buttons.evaluate_all(
            "(bs) => bs.every(b => b.textContent.trim() === '' && b.querySelector('svg.route-mark') && b.getAttribute('aria-label').startsWith('خط ') && b.getBoundingClientRect().width >= 44 && b.getBoundingClientRect().height >= 44)"
        ))
        for route in routes:
            with self.subTest(route=route):
                self.select(page, route)
                self.clear(page)

    def test_cartographic_labels_clear_symbols_and_stay_stable(self):
        page = self.open_map()
        frame = "new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))"
        page.evaluate("document.fonts.ready")
        page.evaluate(frame)
        labels = page.locator(
            "#map g[data-kind='station'], #map g[data-kind='major'], "
            "#map g[data-kind='neighborhood'], #map g[data-adaptive-kind='neighborhood']"
        )
        snapshot = """nodes => nodes.map(g => [g.style.visibility, g.getAttribute('transform')])"""
        self.assertEqual(page.evaluate(CARTOGRAPHIC_SYMBOL_OVERLAPS), [])
        overview = labels.evaluate_all(snapshot)
        self.assertGreater(sum(visibility != "hidden" for visibility, _ in overview), 10)
        for _ in range(3):
            page.locator("#plus").click()
        page.evaluate(frame)
        detail = labels.evaluate_all(snapshot)
        self.assertGreater(sum(v != "hidden" for v, _ in detail),
                           sum(v != "hidden" for v, _ in overview))

        svg = page.locator("#map")
        old_view = svg.get_attribute("viewBox")
        rect = svg.bounding_box()
        x, y = rect["x"] + rect["width"] * .55, rect["y"] + rect["height"] * .5
        page.mouse.move(x, y)
        page.mouse.down()
        page.mouse.move(x - 150, y + 75, steps=8)
        page.mouse.up()
        page.evaluate(frame)
        self.assertNotEqual(svg.get_attribute("viewBox"), old_view)
        self.assertEqual(labels.evaluate_all(snapshot), detail)

        for delta in (1, -1, 1, -1):
            page.mouse.wheel(0, delta)
            page.evaluate(frame)
            self.assertEqual(labels.evaluate_all(snapshot), detail)

        for theme in ("historical", "classic", "sleek", "modern", "minimal"):
            page.locator("#creative-theme").evaluate(
                """(e, theme) => {
                    e.value = theme;
                    e.dispatchEvent(new Event('change'));
                }""", theme
            )
            page.evaluate(frame)
            self.assertEqual(labels.evaluate_all(snapshot), detail)
        self.assertEqual(page.evaluate(CARTOGRAPHIC_SYMBOL_OVERLAPS), [])

    def test_park_labels_fit_and_yield_to_stations(self):
        page = self.open_map()
        labels = page.locator("#park-labels > g")
        expect(labels).to_have_count(12)
        expect(page.locator('#park-labels [data-park-landmark="true"]')).to_have_count(3)
        expect(page.locator('#map [data-park-replaced="true"]')).to_have_count(9)
        expect(page.locator("#park-green-wood")).to_have_attribute("aria-label", "آرامستان گرین‌وود")
        page.evaluate("document.fonts.ready")
        page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        self.assertTrue(labels.evaluate_all("""nodes => nodes.every(g => {
          const p = document.getElementById(g.dataset.parkShape);
          const b = g.getBBox(), m = p.getCTM().inverse().multiply(g.getCTM());
          return g.dataset.parkFit !== 'false' &&
            [[b.x,b.y],[b.x+b.width,b.y],[b.x,b.y+b.height],[b.x+b.width,b.y+b.height]]
              .every(([x,y]) => p.isPointInFill(new DOMPoint(x,y).matrixTransform(m)));
        })"""))
        for _ in range(3):
            page.locator("#plus").click()
            page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
            self.assertTrue(labels.evaluate_all("""nodes => {
              const map = document.getElementById('map');
              const visible = n => getComputedStyle(n).visibility !== 'hidden' &&
                getComputedStyle(n).display !== 'none' && n.getBoundingClientRect().width > 0;
              const stops = [...map.querySelectorAll('g[data-kind="station"],g[data-kind="major"]')]
                .filter(visible).map(n => n.getBoundingClientRect());
              return nodes.filter(visible).every(g => {
                const a = g.getBoundingClientRect();
                return !stops.some(b => a.left < b.right && a.right > b.left &&
                  a.top < b.bottom && a.bottom > b.top);
              });
            }"""))

    def test_f_does_not_highlight_b_brighton(self):
        page = self.open_map()
        self.select(page, "F")
        expect(page.locator("#map #polyline26622")).to_have_class(re.compile(r"\bline-lit\b"))
        expect(page.locator("#map #polyline2672")).to_have_class(re.compile(r"\bline-background-dimmed\b"))
        expect(page.locator("#map #polyline2672")).to_have_css("opacity", "0.34")
        expect(page.locator("#map #focus-orange-b-brighton")).to_have_css("visibility", "hidden")
        self.clear(page)
        self.select(page, "B")
        expect(page.locator("#map #focus-orange-b-brighton")).to_have_class(re.compile(r"\bline-lit\b"))
        expect(page.locator("#map #polyline26622")).to_have_css("opacity", "0.34")

    def open_franklin(self, page):
        self.select(page, "2")
        station = page.locator('.line-explorer-stops button[data-station-id="239"]')
        expect(station).to_have_count(1)
        name = station.inner_text()
        station.click()
        expect(page.locator("#live-board")).to_be_visible()
        expect(page.locator("#lb-name")).to_have_text(name)
        expect(page.locator("#selected-station-ring")).to_be_visible()
        expect(page.locator("#selected-station-ring")).to_have_attribute("data-anchor", "stop")

    def assert_ring_at(self, page, glyph):
        ring = page.locator("#selected-station-ring")
        expect(ring).to_be_visible()
        expect(ring).to_have_attribute("data-confidence", "matched")
        point = page.locator("#map #" + glyph).bounding_box()
        indicator = ring.bounding_box()
        for axis, extent in (("x", "width"), ("y", "height")):
            self.assertAlmostEqual(
                point[axis] + point[extent] / 2,
                indicator[axis] + indicator[extent] / 2,
                delta=1,
            )

    def test_atlantic_list_dot_and_label_use_the_correct_parent(self):
        page = self.open_map(station="R31", route_id="D")
        self.select(page, "D")
        stops = page.locator(".line-explorer-stops button[data-station-id]")
        expect(stops.filter(has_text="مرکز بارکلیز")).to_have_count(1)
        expect(page.locator('.line-explorer-stops button[data-station-id="D24"]')).to_have_count(0)
        page.locator('.line-explorer-stops button[data-station-id="R31"]').click()
        expect(page.locator(".lb-row")).to_have_count(4)
        self.assert_ring_at(page, "circle9334")

        page.locator(".lb-close").click()
        page.locator("#map #circle9334").click()
        expect(page.locator(".lb-row")).to_have_count(4)
        self.assert_ring_at(page, "circle9334")

        # The adjacent Brighton glyph belongs to D24, even with D selected.
        page.locator("#map #circle11224").dispatch_event("click")
        expect(page.locator(".lb-note")).to_contain_text("پیش‌بینی حرکت قطاری")
        expect(page.locator(".lb-row")).to_have_count(0)

        # The common transfer label exposes the complex, including the D parent.
        page.locator("#map #pilot-fa-5").dispatch_event("click")
        expect(page.locator(".lb-row")).to_have_count(4)

    def test_local_glyph_and_map_label_open_the_same_station(self):
        page = self.open_map(station="A50", route_id="C")
        self.select(page, "C")
        page.locator('.line-explorer-stops button[data-station-id="A50"]').click()
        expect(page.locator(".lb-row")).to_have_count(4)
        self.assert_ring_at(page, "circle10386")
        page.locator(".lb-close").click()
        page.locator("#map #circle10386").click()
        expect(page.locator(".lb-row")).to_have_count(4)
        self.assert_ring_at(page, "circle10386")
        page.locator("#map #fa-g22424").dispatch_event("click")
        expect(page.locator(".lb-note")).to_contain_text("پیش‌بینی حرکت قطاری")
        expect(page.locator("#lb-name")).to_have_text("خیابان رالف")

    def test_station_board_direction_and_four_train_limit(self):
        page = self.open_map()
        self.open_franklin(page)
        tabs = page.locator(".lb-direction-tabs")
        expect(tabs.get_by_role("button", name="شمال‌رو")).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".lb-row")).to_have_count(4)
        tabs.get_by_role("button", name="جنوب‌رو").click()
        expect(tabs.get_by_role("button", name="جنوب‌رو")).to_have_attribute("aria-pressed", "true")
        expect(page.locator(".lb-row")).to_have_count(4)
        self.assertNotRegex(page.locator("#live-board").inner_text(), r"[A-Za-z]")
        page.locator(".lb-close").click()
        expect(page.locator("#live-board")).to_be_hidden()

    def test_empty_feed_is_not_an_outage(self):
        page = self.open_map(feed_mode="empty")
        self.open_franklin(page)
        expect(page.locator(".lb-note")).to_contain_text("پیش‌بینی حرکت قطاری")
        expect(page.locator(".lb-row")).to_have_count(0)

    def test_failed_feeds_do_not_invent_predictions(self):
        page = self.open_map(feed_mode="offline")
        self.open_franklin(page)
        expect(page.locator("#lb-status")).to_contain_text("ارتباط با منبع داده برقرار نشد")
        expect(page.locator(".lb-row")).to_have_count(0)

    def mobile_smoke(self, device):
        page = self.open_map(device=device, engine="webkit")
        overview_stations = page.locator("#map g:is([data-kind='major'], [data-kind='station']):visible")
        expect(overview_stations.nth(2)).to_be_visible()
        page.evaluate("document.fonts.ready")
        page.evaluate("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        expect(overview_stations.nth(2)).to_be_visible()
        collisions = page.evaluate(CARTOGRAPHIC_SYMBOL_OVERLAPS)
        self.assertEqual(collisions, [], f"{device}: rendered versus projected SVG collision pairs: {collisions}")
        self.select(page, "F")
        self.clear(page)
        self.open_franklin(page)
        expect(page.locator(".lb-row")).to_have_count(4)
        board = page.locator("#live-board").bounding_box()
        viewport = page.viewport_size
        self.assertGreaterEqual(board["x"], -1)
        self.assertLessEqual(board["x"] + board["width"], viewport["width"] + 1)
        self.assertGreaterEqual(board["y"], -1)
        self.assertLessEqual(board["y"] + board["height"], viewport["height"] + 1)

    def test_iphone_webkit_pan_pinch_and_tap(self):
        page = self.open_map(device="iPhone 13", engine="webkit")
        result = page.locator("#map").evaluate("""async map => {
            const label = map.querySelector('g[data-kind="major"]:not([data-stop])');
            const child = label.firstElementChild;
            const rect = map.getBoundingClientRect();
            const x = rect.left + rect.width / 2, y = rect.top + rect.height / 2;
            const frame = () => new Promise(requestAnimationFrame);
            const read = () => map.getAttribute('viewBox').split(' ').map(Number);
            const fire = (target, type, id, dx, dy = 0) => target.dispatchEvent(
                new PointerEvent(type, {bubbles: true, pointerType: 'touch',
                    pointerId: id, clientX: x + dx, clientY: y + dy,
                    buttons: /up|cancel/.test(type) ? 0 : 1})
            );
            const click = () => child.dispatchEvent(new MouseEvent('click', {bubbles: true, detail: 1}));
            document.querySelector('#plus').click();
            document.querySelector('#plus').click();
            const initial = read();
            fire(child, 'pointerdown', 71, 0);
            fire(child, 'pointermove', 71, -4);
            await frame();
            const belowThreshold = read();
            fire(child, 'pointermove', 71, -20);
            await frame();
            const first = read();
            fire(child, 'lostpointercapture', 71, -20);
            fire(map, 'pointermove', 71, 30);
            await frame();
            const second = read();

            fire(child, 'pointerdown', 72, -30);
            fire(child, 'lostpointercapture', 72, -30);
            fire(map, 'pointermove', 72, -50, 16);
            fire(map, 'pointermove', 71, 70, 16);
            await frame();
            const pinched = read();
            const midpoint = [.5 + 10 / rect.width, .5 + 16 / rect.height];
            const anchor = [second[0] + second[2] / 2, second[1] + second[3] / 2];
            const after = [
                pinched[0] + pinched[2] * midpoint[0],
                pinched[1] + pinched[3] * midpoint[1]
            ];

            fire(map, 'pointerup', 72, -50, 16);
            fire(map, 'pointermove', 71, 90, 16);
            await frame();
            const resumed = read();
            fire(map, 'pointercancel', 71, 90, 16);
            fire(map, 'pointermove', 71, 110, 16);
            click();
            click();
            await frame();
            return {initial, belowThreshold, first, second, pinched, anchor, after,
                resumed, cancelled: read(), dragging: map.classList.contains('dragging'),
                boardHidden: document.querySelector('#live-board').hidden,
                pickerHidden: document.querySelector('#line-tap-picker').hidden};
        }""")
        self.assertEqual(result["initial"], result["belowThreshold"])
        self.assertGreater(result["first"][0], result["initial"][0])
        self.assertLess(result["second"][0], result["first"][0])
        self.assertAlmostEqual(result["pinched"][2], result["second"][2] / 2, places=5)
        for actual, expected in zip(result["after"], result["anchor"]):
            self.assertAlmostEqual(actual, expected, places=5)
        self.assertLess(result["resumed"][0], result["pinched"][0])
        self.assertEqual(result["cancelled"], result["resumed"])
        self.assertFalse(result["dragging"])
        self.assertTrue(result["boardHidden"])
        self.assertTrue(result["pickerHidden"])
        page.locator("#home").tap()
        page.locator("#map #fa-g12737").tap()
        expect(page.locator("#live-board")).to_be_visible()

    def test_iphone_webkit_tap_near_a_unique_station_dot(self):
        page = self.open_map(device="iPhone 13", engine="webkit")
        target = page.locator("#map").evaluate("""map => {
            const crosswalk = window.MetroStationDotCrosswalk;
            const franklin = crosswalk['239'];
            const center = node => {
                const {x, y, width, height} = node.getBoundingClientRect();
                return [x + width / 2, y + height / 2];
            };
            const [cx, cy] = center(map.getElementById(franklin.anchors.default));
            const otherDots = Object.entries(crosswalk)
                .filter(([id]) => id !== '239')
                .flatMap(([,entry]) => Object.values(entry.anchors || {}))
                .map(id => map.getElementById(id)).filter(Boolean).map(center);
            // Find a real miss beside the dot, away from the painted station label
            // and any competing station dot.
            for (const [dx, dy] of [[10, 0], [-10, 0], [0, 10], [0, -10], [8, 8], [-8, -8]]) {
                const x = Math.round(cx + dx), y = Math.round(cy + dy);
                const hit = document.elementFromPoint(x, y);
                if (!map.contains(hit) || hit.closest('[data-stop],[data-kind="station"],[data-kind="major"],[id^="circle"],g[id^="fa-path"][aria-label^="خط "],g[data-kind="route"]')) continue;
                if (otherDots.some(([ox, oy]) => Math.hypot(ox - x, oy - y) < 16)) continue;
                return {x, y};
            }
            return null;
        }""")
        self.assertIsNotNone(target)
        page.touchscreen.tap(target["x"], target["y"])
        expect(page.locator("#live-board")).to_be_visible()
        expect(page.locator("#lb-name")).to_contain_text("فرانکلین")
        expect(page.locator("#selected-station-ring")).to_have_attribute("data-anchor", "stop")

    def test_webkit_rotation_preserves_map_zoom_and_phone_drawer(self):
        for device in ("iPhone 13", "iPad Mini"):
            with self.subTest(device=device):
                page = self.open_map(device=device, engine="webkit")
                portrait = page.viewport_size
                page.locator("#plus").tap()
                before = page.locator("#map").evaluate("""map => {
                    const {x, y, width, height} = map.viewBox.baseVal;
                    return [x + width / 2, y + height / 2, width, height];
                }""")
                page.set_viewport_size({"width": portrait["height"], "height": portrait["width"]})
                page.wait_for_function("""() => {
                    const map = document.querySelector('#map'), {width, height} = map.viewBox.baseVal;
                    return Math.abs(width / height - map.clientWidth / map.clientHeight) < 0.001;
                }""")
                after = page.locator("#map").evaluate("""map => {
                    const {x, y, width, height} = map.viewBox.baseVal;
                    return [x + width / 2, y + height / 2, width, height];
                }""")
                for actual, expected in zip(after[:2], before[:2]):
                    self.assertAlmostEqual(actual, expected, delta=1)
                self.assertAlmostEqual(
                    min(after[2] / 2500, after[3] / 2700),
                    min(before[2] / 2500, before[3] / 2700), places=5)
                box = page.locator(".viewport").bounding_box()
                self.assertAlmostEqual(box["y"] + box["height"], portrait["width"], delta=2)
                if device == "iPhone 13":
                    page.locator("#toggle").tap()
                    expect(page.locator("#map")).to_be_hidden()
                    self.assertTrue(page.locator(".maparea").evaluate("area => area.inert"))
                    page.locator("#toggle").tap()
                    expect(page.locator("#map")).to_be_visible()

    def test_iphone_webkit(self):
        self.mobile_smoke("iPhone 13")

    def test_ipad_webkit(self):
        self.mobile_smoke("iPad Mini")


if __name__ == "__main__":
    unittest.main()
