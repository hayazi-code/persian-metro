"""Route focus: exact track membership, no color-family fallback, and restoration."""
import json
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
# Independently fixed acceptance sets for the map-era route geometry.
EXPECTED = json.loads(r'''{
  "1": [
    "polyline2744"
  ],
  "2": [
    "polyline2678",
    "focus-red-2-trunk",
    "path2738"
  ],
  "3": [
    "polyline2736",
    "polyline2770"
  ],
  "4": [
    "polyline2648",
    "focus-green-4-south-link",
    "polyline2794",
    "polyline2626"
  ],
  "5": [
    "polyline2694",
    "focus-green-45-trunk",
    "polyline2796",
    "polyline2798"
  ],
  "6": [
    "polyline2646"
  ],
  "7": [
    "polyline2670",
    "polyline2758",
    "polyline2760"
  ],
  "G": [
    "polyline2756"
  ],
  "L": [
    "polyline2644"
  ],
  "A": [
    "polyline2726",
    "polyline2730",
    "polyline2776",
    "polyline2680",
    "polyline2686"
  ],
  "C": [
    "polyline2732",
    "polyline2730",
    "focus-blue-c-brooklyn",
    "polyline2792"
  ],
  "J": [
    "polyline2698"
  ],
  "Z": [
    "polyline2742",
    "focus-brown-jz-south"
  ],
  "S": [
    "line2676",
    "line2800",
    "polyline2684"
  ],
  "SI": [
    "polyline2714"
  ],
  "E": [
    "polyline2682",
    "polyline2650",
    "focus-blue-e-manhattan",
    "polyline2640"
  ],
  "F": [
    "polyline26622",
    "focus-orange-local-south",
    "polyline2774",
    "line2638",
    "polyline2764",
    "line2750",
    "polyline2666",
    "polyline26661"
  ],
  "B": [
    "polyline2672",
    "polyline2674",
    "focus-orange-b-brighton"
  ],
  "D": [
    "focus-orange-d-north",
    "focus-orange-bd-south",
    "polyline2722",
    "line2720"
  ],
  "M": [
    "polyline2662",
    "polyline2642"
  ],
  "Q": [
    "polyline2636"
  ],
  "N": [
    "polyline2630",
    "focus-yellow-bridge",
    "polyline2692",
    "line2690"
  ],
  "R": [
    "polyline2746",
    "focus-yellow-midtown",
    "line2772",
    "focus-yellow-broadway",
    "polyline2634",
    "polyline2632"
  ],
  "W": [
    "polyline2628",
    "line2772",
    "focus-yellow-broadway",
    "focus-yellow-whitehall",
    "path47686"
  ]
}''')

class RouteFocusTests(unittest.TestCase):
    def test_every_service(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        origin = f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as pw:
            for engine, viewport in ((pw.chromium, {"width": 1440, "height": 900}),
                                     (pw.webkit, {"width": 390, "height": 844})):
                browser = engine.launch()
                try:
                    page = browser.new_page(viewport=viewport, reduced_motion="reduce", has_touch=engine.name == "webkit")
                    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
                    page.goto(origin)
                    page.locator('#lines button[data-line="6"]').wait_for(state="attached", timeout=60000)
                    keys = page.locator("#lines button[data-line]").evaluate_all("(bs) => bs.map(b => b.dataset.line)")
                    self.assertEqual(set(keys), set(EXPECTED))
                    for route in ("6", "5", "4", "C", "A", "3", "2", "1", "N", "E", *[r for r in EXPECTED if r not in ("6", "5", "4", "C", "A", "3", "2", "1", "N", "E")]):
                        with self.subTest(route=route, engine=engine.name):
                            # Dispatch menu click directly to test route selection independently of drawer layout.
                            page.locator(f'#lines button[data-line="{route}"]').evaluate("(b) => b.click()")
                            actual = page.locator("#map .line-lit").evaluate_all("(ns) => ns.map(n => n.id)")
                            self.assertEqual(set(actual), set(EXPECTED[route]))
                            self.assertEqual(len(actual), len(EXPECTED[route]))
                            self.assertEqual(page.locator("#map .line-tappable:not(.focus-only-segment):not(.line-lit):not(.line-background-dimmed)").count(), 0)
                            self.assertEqual(page.locator("#map .focus-only-segment:not(.line-lit)").evaluate_all("(ns) => ns.filter(n => getComputedStyle(n).visibility !== 'hidden').length"), 0)
                    page.locator("#line-explorer-chip .chip-close").evaluate("(b) => b.click()")
                    self.assertEqual(page.locator("#map.line-focus, #map .line-lit, #map .line-background-dimmed").count(), 0)
                    # Exercise the on-map disambiguation path, not just the sidebar.
                    # Open the real chooser at a shared Q/N or R/W segment, then
                    # use a genuine mouse/touch interaction at the roundel center.
                    if viewport["width"] <= 700 and page.locator("#toggle").get_attribute("aria-expanded") == "true":
                        page.locator("#toggle").click()
                    picker = page.locator("#line-tap-picker")
                    for path, sample, pair in (
                        ("polyline2636", "focus-yellow-bridge", ("Q", "N")),
                        ("line2772", "line2772", ("R", "W")),
                    ):
                        for route in pair:
                            with self.subTest(chooser_route=route, engine=engine.name):
                                page.locator("#map #" + path).evaluate("""(track, sample) => {
                                    const segment = document.getElementById(sample);
                                    const p = segment.getPointAtLength(segment.getTotalLength() / 2);
                                    const screen = new DOMPoint(p.x, p.y).matrixTransform(segment.getScreenCTM());
                                    track.dispatchEvent(new MouseEvent('click', {bubbles: true, detail: 1,
                                        clientX: screen.x, clientY: screen.y}));
                                }""", sample)
                                picker.wait_for(state="visible")
                                button = picker.locator(f'button[data-line="{route}"]')
                                button.wait_for(state="visible")
                                badge = button.locator("svg").bounding_box()
                                self.assertIsNotNone(badge)
                                x, y = badge["x"] + badge["width"] / 2, badge["y"] + badge["height"] / 2
                                if engine.name == "webkit":
                                    page.touchscreen.tap(x, y)
                                else:
                                    page.mouse.click(x, y)
                                picker.wait_for(state="hidden")
                                self.assertEqual(page.locator(f'#lines button[data-line="{route}"]').get_attribute("aria-pressed"), "true")
                                self.assertEqual(set(page.locator("#map .line-lit").evaluate_all("(ns) => ns.map(n => n.id)")), set(EXPECTED[route]))
                                page.locator("#line-explorer-chip .chip-close").evaluate("(b) => b.click()")
                    page.close()
                finally:
                    browser.close()
