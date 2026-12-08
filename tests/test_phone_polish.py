"""Phone masthead, footer and density preferences. Requires Playwright."""
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]

class PhonePolishTests(unittest.TestCase):
    def test_density_and_map_space(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        origin = f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as pw:
            browser = pw.webkit.launch()
            try:
                for width, height in ((320, 568), (390, 844), (430, 932), (844, 390)):
                    with self.subTest(width=width, height=height):
                        page = browser.new_page(viewport={"width": width, "height": height}, has_touch=True)
                        page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
                        page.goto(origin)
                        page.locator("#creative-open").wait_for(timeout=60000)
                        expect(page.locator(".status, #viewLabel")).to_have_count(0)
                        page.locator("#creative-open").click()
                        for value in ("low", "max", "normal"):
                            radio = page.locator(f'input[name="map-density"][value="{value}"]')
                            radio.check()
                            expect(radio).to_be_checked()
                            expect(page.locator("body")).to_have_attribute("data-density", value)
                        page.locator('input[name="map-density"][value="max"]').check()
                        page.reload()
                        page.locator("#creative-open").click(timeout=60000)
                        expect(page.locator('input[name="map-density"][value="max"]')).to_be_checked()
                        page.locator("#creative-reset").click()
                        expect(page.locator('input[name="map-density"][value="normal"]')).to_be_checked()
                        page.locator("#creative-close").click()
                        if width <= 700:
                            self.assertAlmostEqual(page.locator(".viewport").bounding_box()["y"] + page.locator(".viewport").bounding_box()["height"], height, delta=2)
                            self.assertTrue(page.locator("header").evaluate("(el) => el.scrollWidth <= el.clientWidth + 1"))
                        page.close()
            finally:
                browser.close()
