# Quality assurance

## Local setup (Mac or other workstation)
From the repository root, use Python 3.12+:
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m playwright install chromium webkit
python -m unittest discover -s tests -v
```
Tests start their own loopback HTTP server. They mock MTA binary feeds, block other external resources, and write screenshots under qa-artifacts/. Use real browser/manual review with network access for external fonts, live feeds, and actual Apple devices. Never use fixtures to claim live data works.

## Release checklist
- Review PR and test output. For UI changes compare screenshots with user-approved visual expectations. A green smoke suite is not full cartographic accuracy.
- Preview the exact candidate revision locally or in a separately configured staging environment. Do not publish it as production for testing.
- On merge, verify Pages reports the expected commit, then load the public URL, inspect versioned assets and repeat impacted interaction(s). Record revision, observed results and device. If publication cannot be verified, explicitly say so.
- Revert the offending commit if a release regresses. Avoid rewriting history.
- Add a test when a defect recurs. Keep unknown station and route geometry associations in issues #2 and #3. Full visual baseline comparison, complete service-specific cartography, touch gestures, and real production feed checks remain future coverage.

## Initial suite
All 24 route menu entries must select and clear; F/B nonshared-path regression; station selection and ring visibility (not pixel-level dot accuracy); four arrivals per direction; empty/outage distinction; desktop Chromium and iPhone/iPad viewport WebKit smoke. Device simulation does not replace real Safari testing. Screenshots are evidence, not yet visual diff baselines.
