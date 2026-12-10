"""Regression for the installed-app paint surface, not native iOS chrome."""
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


class InstalledMastheadTests(unittest.TestCase):
    def test_opaque_installed_masthead_and_fullscreen(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        origin = f"http://127.0.0.1:{server.server_port}/"
        with sync_playwright() as pw:
            browser = pw.webkit.launch()
            self.addCleanup(browser.close)
            page = browser.new_page(**pw.devices["iPhone 13"])
            self.addCleanup(page.close)
            page.add_init_script("Object.defineProperty(navigator, 'standalone', {value:true, configurable:true})")
            page.route("**/*", lambda r: r.continue_() if r.request.url.startswith(origin) else r.abort())
            page.goto(origin, wait_until="domcontentloaded")
            expect(page.locator("#map")).to_be_visible(timeout=60000)
            expect(page.locator("html")).to_have_class("metro-installed")
            page.evaluate("document.documentElement.style.setProperty('--masthead-safe-top','47px')")
            for theme, header, status in (
                ("classic", "rgb(18, 62, 55)", "rgb(18, 62, 55)"),
                ("historical", "rgb(98, 66, 41)", "rgb(98, 66, 41)"),
                ("sleek", "rgb(12, 23, 52)", "rgb(12, 23, 52)"),
                ("modern", "rgb(0, 123, 137)", "rgb(0, 123, 137)"),
                ("minimal", "rgb(255, 255, 255)", "rgb(38, 54, 50)"),
            ):
                with self.subTest(theme=theme):
                    page.evaluate("(theme) => document.body.dataset.theme = theme", theme)
                    paint = page.evaluate("""() => {
                        const root = getComputedStyle(document.documentElement);
                        const h = getComputedStyle(document.querySelector('header'));
                        const top = getComputedStyle(document.body, '::after');
                        return {root:root.backgroundColor, header:h.backgroundColor,
                            image:h.backgroundImage, opacity:h.opacity, filter:h.filter,
                            top:top.backgroundColor, height:top.height, position:top.position};
                    }""")
                    self.assertEqual(paint, {"root":status, "header":header, "image":"none",
                        "opacity":"1", "filter":"none", "top":status,
                        "height":"47px", "position":"fixed"})
                    self.assertAlmostEqual(page.locator("header").bounding_box()["y"], 59, delta=1)
                    self.assertGreaterEqual(page.locator("#toggle").bounding_box()["y"], 59)
            page.evaluate("document.body.dataset.theme = 'sleek'")
            if page.locator("#toggle").get_attribute("aria-expanded") == "true":
                page.locator("#toggle").click()
            page.locator("#full").click()
            expect(page.locator("#exit-map-only")).to_be_visible()
            self.assertEqual(page.evaluate("getComputedStyle(document.body,'::after').content"), "none")
            self.assertEqual(page.evaluate("getComputedStyle(document.documentElement).backgroundColor"), "rgb(11, 20, 44)")
            page.locator("#exit-map-only").click()
            self.assertAlmostEqual(page.locator("header").bounding_box()["y"], 59, delta=1)
            # Ordinary browser mode must not reserve the additional installed-app clearance.
            page.evaluate("document.documentElement.classList.remove('metro-installed')")
            self.assertLess(page.locator("header").bounding_box()["y"], 59)
