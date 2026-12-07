"""Regression: legend and zoom controls share one aligned, non-overlapping stack."""
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]

class MapControlStackTests(unittest.TestCase):
    def test_legend_zoom_stack(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        origin = f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            try:
                for width, height in ((390, 844), (844, 390), (820, 1180), (1440, 900)):
                    with self.subTest(width=width, height=height):
                        page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
                        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
                        page.goto(origin)
                        page.locator("#map-legend-toggle").wait_for(timeout=60000)
                        for theme in ("historical", "classic", "sleek", "modern", "minimal"):
                            page.evaluate("(theme) => document.body.dataset.theme = theme", theme)
                            buttons = page.locator(".zoom-controls > button")
                            self.assertEqual(buttons.count(), 4)
                            self.assertEqual(buttons.evaluate_all("(bs) => bs.map(b => b.id)"), ["map-legend-toggle", "plus", "minus", "home"])
                            boxes = [buttons.nth(i).bounding_box() for i in range(4)]
                            for box in boxes:
                                self.assertAlmostEqual(box["x"], boxes[0]["x"], delta=1)
                                self.assertAlmostEqual(box["width"], 44, delta=1)
                                self.assertAlmostEqual(box["height"], 44, delta=1)
                            for a, b in zip(boxes, boxes[1:]):
                                self.assertGreaterEqual(b["y"] - a["y"] - a["height"], 3)
                        legend = page.locator("#map-legend-toggle")
                        before = legend.get_attribute("aria-pressed")
                        legend.click()
                        self.assertNotEqual(legend.get_attribute("aria-pressed"), before)
                        page.close()
            finally:
                browser.close()
