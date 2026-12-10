"""No network calls to the real audience services in deterministic tests."""
import unittest
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "audience.js").read_text()
URL = "https://hayazi-code.github.io/persian-metro/"
FORM = "https://docs.google.com/forms/d/e/test-fixture/viewform"
TOKEN = "a" * 32


class AudienceTests(unittest.TestCase):
    def test_unconfigured_and_opt_in(self):
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            for configured in (False, True):
                with self.subTest(configured=configured):
                    context = browser.new_context()
                    page = context.new_page()
                    requested = []
                    source = SOURCE
                    if configured:
                        source = source.replace('feedbackUrl: ""', f'feedbackUrl: "{FORM}"')
                        source = source.replace('analyticsSiteToken: ""', f'analyticsSiteToken: "{TOKEN}"')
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
                    page.goto(URL)
                    if not configured:
                        expect(page.locator("#metro-audience")).to_have_count(0)
                    else:
                        expect(page.locator("#metro-feedback-link")).to_have_attribute("href", FORM)
                        expect(page.locator("#metro-analytics-consent")).not_to_be_checked()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(0)
                        with page.expect_request("https://static.cloudflareinsights.com/beacon.min.js"):
                            page.locator("#metro-analytics-consent").check()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(1)
                        with page.expect_navigation():
                            page.locator("#metro-analytics-consent").uncheck()
                        expect(page.locator("#metro-analytics-beacon")).to_have_count(0)
                        expect(page.locator("#metro-analytics-consent")).not_to_be_checked()
                        self.assertEqual(len(requested), 1)
                    context.close()
            browser.close()
