"""Mobile drawer regression. Run: python -m unittest discover -s tests -p 'test_mobile_drawer.py' -v."""
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
THEMES = ("historical", "classic", "sleek", "modern", "minimal")

class MobileDrawerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.server.shutdown)
        cls.pw = sync_playwright().start()
        cls.addClassCleanup(cls.pw.stop)

    def test_drawer_all_themes(self):
        browser = self.pw.chromium.launch()
        self.addCleanup(browser.close)
        for width in (320, 390, 430, 820):
            with self.subTest(width=width):
                context = browser.new_context(viewport={"width": width, "height": 844}, reduced_motion="reduce", has_touch=True)
                try:
                    page = context.new_page()
                    origin = f"http://127.0.0.1:{self.server.server_port}/"
                    page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
                    page.goto(origin)
                    page.locator("#lines button[data-line='3']").wait_for(state="attached", timeout=60000)
                    if width <= 700:
                        page.locator("#toggle").click()
                    page.locator("#lines button[data-line='3']").click()
                    expect(page.locator("#line-explorer-details")).to_be_visible()
                    for theme in THEMES:
                        with self.subTest(theme=theme):
                            page.evaluate("(theme) => document.body.dataset.theme = theme", theme)
                            if width <= 700:
                                main = page.locator("main").bounding_box()
                                drawer = page.locator("#sidebar").bounding_box()
                                self.assertAlmostEqual(main["width"], drawer["width"], delta=1)
                                self.assertAlmostEqual(main["x"], drawer["x"], delta=1)
                                expect(page.locator(".maparea")).to_have_css("opacity", "0")
                                self.assertTrue(page.locator(".maparea").evaluate("(el) => el.inert"))
                                expect(page.locator("#line-explorer-chip")).to_be_hidden()
                                expect(page.locator("#line-explorer-details .line-explorer-title")).to_be_visible()
                                expect(page.locator("#sidebar .side-top")).to_be_hidden()
                                expect(page.locator("#mobile-map-info summary")).to_be_visible()
                                expect(page.locator(".line-route-info summary")).to_be_visible()
                                expect(page.locator(".line-route-note")).to_be_hidden()
                                self.assertTrue(page.locator("#sidebar").evaluate("(el) => el.scrollWidth <= el.clientWidth + 1"))
                            else:
                                expect(page.locator(".maparea")).to_be_visible()
                                expect(page.locator("#mobile-map-info")).to_be_hidden()
                    if width <= 700:
                        page.locator("#mobile-map-info summary").click()
                        expect(page.locator("#mobile-map-info a").first).to_be_visible()
                        page.locator("#mobile-map-info summary").click()
                        page.locator("#toggle").click()
                        expect(page.locator(".maparea")).to_have_css("opacity", "1")
                        self.assertFalse(page.locator(".maparea").evaluate("(el) => el.inert"))
                        expect(page.locator("#line-explorer-chip")).to_be_visible()
                        page.locator("#line-explorer-chip .chip-stations").click()
                        page.locator("#line-explorer-details button[data-station-id]").first.click()
                        expect(page.locator("#live-board")).to_be_visible(timeout=30000)
                        expect(page.locator("#sidebar")).to_be_hidden()
                finally:
                    context.close()
