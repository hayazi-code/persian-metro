"""Opt-in live production audit; never mock MTA or disable CORS.

Run: python -m pip install -r requirements-test.txt gtfs-realtime-bindings
     python -m playwright install chromium webkit
     python scripts/audit_live_arrivals.py

This is a point-in-time diagnostic, not a deterministic regression test.
"""
import base64
import json
import time
from pathlib import Path

from google.transit import gtfs_realtime_pb2
from playwright.sync_api import sync_playwright, expect

SITE = "https://hayazi-code.github.io/persian-metro/"
BASE = "https://api-endpoint.mta.info/Dataservice/mtagtfsfeeds/nyct%2Fgtfs"
SUFFIXES = ["", "-ace", "-bdfm", "-g", "-jz", "-l", "-nqrw", "-si"]
SAMPLES = [
    ("Brooklyn", "2", "239"), ("Manhattan", "6", "631"),
    ("Manhattan", "1", "134"), ("Bronx", "6", "603"), ("Queens", "7", "710"),
    ("Staten Island", "SI", "S30"),
]
PROBE = """async (urls) => Promise.all(urls.map(async ({key, variants}) => {
  const attempts = [];
  for (const url of variants) {
    const ctl = new AbortController();
    const timer = setTimeout(() => ctl.abort(), 7000);
    try {
      const response = await fetch(url, {signal: ctl.signal, cache: 'no-store'});
      if (!response.ok) {
        attempts.push({url, category: 'http', status: response.status});
        continue;
      }
      const bytes = new Uint8Array(await response.arrayBuffer());
      let binary = '';
      for (let i = 0; i < bytes.length; i += 8192)
        binary += String.fromCharCode(...bytes.subarray(i, i + 8192));
      return {key, url, status: response.status, attempts, body: btoa(binary)};
    } catch (error) {
      attempts.push({url, category: ctl.signal.aborted ? 'timeout' : 'network', error: String(error)});
    } finally { clearTimeout(timer); }
  }
  return {key, attempts};
}))"""


def decode(result):
    payload = result.pop("body", None)
    if payload is None:
        result.update(ok=False, category="unavailable")
        return result
    try:
        raw = base64.b64decode(payload)
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.ParseFromString(raw)
        stamp = feed.header.timestamp
        now = time.time()
        parents, routes, directions = set(), set(), set()
        for entity in feed.entity:
            if not entity.HasField("trip_update"):
                continue
            trip = entity.trip_update
            if trip.trip.schedule_relationship == 3:
                continue
            for stop in trip.stop_time_update:
                if stop.schedule_relationship in (1, 2):
                    continue
                if max(stop.arrival.time, stop.departure.time) < now:
                    continue
                if not stop.stop_id:
                    continue
                suffix = stop.stop_id[-1:]
                parents.add(stop.stop_id[:-1] if suffix in ("N", "S") else stop.stop_id)
                routes.add(trip.trip.route_id)
                directions.add(suffix if suffix in ("N", "S") else "unknown")
        if not stamp or not feed.IsInitialized():
            result["category"] = "invalid"
        elif abs(now-stamp) >= 180:
            result["category"] = "stale" if now > stamp else "future"
        result.update(bytes=len(raw), timestamp=stamp, age_seconds=round(now-stamp),
                      active_parent_count=len(parents), routes=sorted(routes),
                      directions=sorted(directions),
                      ok=bool(feed.IsInitialized() and stamp and abs(now-stamp) < 180))
    except Exception as error:
        result.update(ok=False, category="decode", decode_error=str(error))
    return result


def run_engine(engine):
    report = {"engine": engine.name, "feeds": [], "stations": [], "page_errors": []}
    with engine.launch() as browser:
        report["browser_version"] = browser.version
        page = browser.new_page(viewport={"width": 1440, "height": 1000})
        page.set_default_timeout(25000)
        page.on("pageerror", lambda error: report["page_errors"].append(str(error)))
        page.goto(SITE, wait_until="domcontentloaded", timeout=60000)
        expect(page.locator("#map")).to_be_visible(timeout=60000)
        expect(page.locator("#lines button[data-line]")).to_have_count(24, timeout=60000)
        urls = [{"key": "gtfs"+s, "variants": [BASE+s, BASE.replace("/nyct%2F", "/nyct/")+s]}
                for s in SUFFIXES]
        report["feeds"] = [decode(r) for r in page.evaluate(PROBE, urls)]
        # A 200 with a bad feed must not mask a valid compatibility endpoint.
        retry = [dict(key=f["key"], variants=u["variants"][1:])
                 for f, u in zip(report["feeds"], urls)
                 if not f["ok"] and f.get("url") == u["variants"][0]]
        if retry:
            replacements = {r["key"]: decode(r) for r in page.evaluate(PROBE, retry)}
            for i, first in enumerate(report["feeds"]):
                if first["key"] in replacements:
                    last = replacements[first["key"]]
                    last["attempts"].insert(0, first)
                    report["feeds"][i] = last
        for borough, route, stop in SAMPLES:
            sample = {"borough": borough, "route": route, "parent": stop, "directions": []}
            try:
                # Fresh navigation resets the route-detail panel and board state.
                page.reload(wait_until="domcontentloaded", timeout=60000)
                expect(page.locator("#map")).to_be_visible(timeout=60000)
                if not page.locator(f'#lines button[data-line="{route}"]').is_visible():
                    page.locator("#toggle").click()
                page.locator(f'#lines button[data-line="{route}"]').click()
                station = page.locator(f'.line-explorer-stops button[data-station-id="{stop}"]')
                name = station.inner_text()
                station.click()
                expect(page.locator("#lb-name")).to_have_text(name)
                expect(page.locator("#lb-status")).not_to_contain_text("دریافت اطلاعات لحظه‌ای", timeout=30000)
                sample["status"] = page.locator("#lb-status").inner_text()
                tabs = page.locator(".lb-direction-tabs button")
                for i in range(tabs.count()):
                    tab = tabs.nth(i)
                    tab.click()
                    count = page.locator(".lb-row").count()
                    sample["directions"].append({"label": tab.inner_text(), "count": count})
                sample["ok"] = ("زمان داده‌ها:" in sample["status"] and len(sample["directions"]) >= 2
                                and "بخشی از داده‌ها" not in sample["status"]
                                and all(d["count"] <= 4 for d in sample["directions"]))
            except Exception as error:
                sample.update(ok=False, error=str(error))
            report["stations"].append(sample)
        page.screenshot(path=f"qa-artifacts/live-{engine.name}.png")
    return report


def main():
    Path("qa-artifacts").mkdir(exist_ok=True)
    reports = []
    with sync_playwright() as pw:
        for engine in (pw.chromium, pw.webkit):
            try:
                reports.append(run_engine(engine))
            except Exception as error:
                reports.append({"engine": engine.name, "error": str(error)})
    text = json.dumps(reports, ensure_ascii=False, indent=2)
    Path("qa-artifacts/live-arrival-audit.json").write_text(text, encoding="utf-8")
    print(text)
    return 0 if all(
        "error" not in r and len(r["feeds"]) == 8 and all(f["ok"] for f in r["feeds"])
        and len(r["stations"]) == len(SAMPLES) and all(s["ok"] for s in r["stations"])
        and not r["page_errors"] for r in reports
    ) else 1


if __name__ == "__main__":
    raise SystemExit(main())
