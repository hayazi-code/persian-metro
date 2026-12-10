"""No network calls to the real audience services in deterministic tests."""
import re
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "audience.js").read_text()
URL = "https://hayazi-code.github.io/persian-metro/"
FORM = "https://docs.google.com/forms/d/e/test-fixture/viewform"
TOKEN = "a" * 32


class AudienceTests(unittest.TestCase):
    def test_unconfigured_and_default_opt_out(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for configured in (False, True):
                with self.subTest(configured=configured):
                    context = browser.new_context()
                    page = context.new_page()
                    requested = []
                    # Replace public production configuration in both cases;
                    # fixtures must never reach the real feedback or analytics services.
                    fixture_form = FORM if configured else ""
                    fixture_token = TOKEN if configured else ""
                    source, count = re.subn(
                        r'const config = Object\.freeze\(\{feedbackUrl: "[^"]*", analyticsSiteToken: "[^"]*"\}\);',
                        lambda _: f'const config = Object.freeze({{feedbackUrl: "{fixture_form}", analyticsSiteToken: "{fixture_token}"}});',
                        SOURCE,
                    )
                    self.assertEqual(count, 1)
                    def serve(route):
                        url = route.request.url
                        if url == URL:
                            route.fulfill(content_type="text/html", body='<html lang="fa"><body><section id="creative-settings"></section><script src="audience.js"></script></body></html>')
                        elif url == URL + "audience.js":
                            route.fulfill(content_type="application/javascript", body=source)
                        elif url == "https://static.cloudflareinsights.com/beacon.min.js":
                            requested.append(url)
                            route.fulfill(content_type="application/javascript", body="")
                        else:
                            route.abort()
                    page.route("**/*", serve)
                    if configured:
                        with page.expect_request("https://static.cloudflareinsights.com/beacon.min.js"):
                            page.goto(URL)
                    else:
                        page.goto(URL)
                    if not configured:
                        expect(page.locator("#metro-audience")).to_have_count(0)
                    else:
                        expect(page.locator("#metro-feedback-link")).to_have_attribute("href", FORM)
                        expect(page.locator("#metro-analytics-consent")).to_be_checked()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(1)
                        with page.expect_navigation():
                            page.locator("#metro-analytics-consent").uncheck()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(0)
                        expect(page.locator("#metro-analytics-consent")).not_to_be_checked()
                        page.reload()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(0)
                        self.assertEqual(len(requested), 1)
                        with page.expect_request("https://static.cloudflareinsights.com/beacon.min.js"):
                            page.locator("#metro-analytics-consent").check()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(1)
                        self.assertEqual(len(requested), 2)
                        for signal, value in (("globalPrivacyControl", True), ("doNotTrack", "1")):
                            page.add_init_script(f"Object.defineProperty(navigator, {signal!r}, {{get: () => {str(value).lower() if isinstance(value, bool) else repr(value)}}})")
                            page.reload()
                            expect(page.locator("#metro-analytics-consent")).to_be_disabled()
                            expect(page.locator("#metro-analytics-beacon")).to_have_count(0)
                    context.close()
            browser.close()
