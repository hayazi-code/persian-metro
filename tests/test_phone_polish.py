"""Phone masthead, footer and simplified preferences. Requires Playwright."""
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]

class PhonePolishTests(unittest.TestCase):
    def test_settings_and_map_space(self):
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
                        expect(page.locator("#creative-density, input[name='map-density']")).to_have_count(0)
                        page.locator("#creative-theme").select_option("sleek")
                        expect(page.locator("body")).to_have_attribute("data-theme", "sleek")
                        page.evaluate("""() => {
                            const p = JSON.parse(localStorage.getItem('metro-creative-v1'));
                            p.density = 'max';
                            localStorage.setItem('metro-creative-v1', JSON.stringify(p));
                        }""")
                        page.reload()
                        page.locator("#creative-open").click(timeout=60000)
                        expect(page.locator("#creative-density")).to_have_count(0)
                        expect(page.locator("body")).not_to_have_attribute("data-density", "max")
                        self.assertFalse(page.evaluate("Object.hasOwn(JSON.parse(localStorage.getItem('metro-creative-v1')), 'density')"))
                        expect(page.locator("#creative-theme")).to_have_value("sleek")
                        page.locator("#creative-reset").click()
                        expect(page.locator("#creative-theme")).to_have_value("classic")
                        page.locator("#creative-close").click()
                        if width <= 700:
                            self.assertAlmostEqual(page.locator(".viewport").bounding_box()["y"] + page.locator(".viewport").bounding_box()["height"], height, delta=2)
                            self.assertTrue(page.locator("header").evaluate("(el) => el.scrollWidth <= el.clientWidth + 1"))
                        page.close()
            finally:
                browser.close()
