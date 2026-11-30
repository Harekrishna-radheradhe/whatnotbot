# Giveaway Intel AI — Version 1

This is a separate, local-only opportunity tracker built alongside the original fork. **Do not run `run.bat` or `app.py`**: those start the older automatic-entry program.

## Windows quick start

1. Download this branch as ZIP and extract it.
2. Double-click `run-intel.bat`.
3. Open http://127.0.0.1:5055 if a browser tab did not open.
4. Copy livestream URLs from Whatnot and manually enter visible participant counts and approximate total prize values.
5. Review the calculated estimates and use **View livestream** to enter on Whatnot manually.

The app saves records in `intel.sqlite3` on your computer. No account credentials are needed. If you prefer PowerShell:

```powershell
py -3.11 -m pip install "Flask>=2.3,<4"
py -3.11 intel_app.py
```

## What works

- Add and delete observed Whatnot livestream giveaways.
- Track status (watching, entered, closed, won, lost).
- Compute equal-odds hypothetical probability and expected prize value.
- Rank by expected value when sufficient observations are present.
- Save history locally to SQLite.

## What does not work yet

- No automatic discovery, scraping, or detection of real-time participant numbers.
- No automatic giveaway entries, account login, or winner prediction.
- No automatic phone alerts. We can consider these later using authorized data feeds.
- No guarantees of prize eligibility or winning.

## Security

The app binds only to `127.0.0.1:5055`, accepts only HTTPS whatnot.com URLs, and never asks for credentials. It is intended as a personal desktop tool, not a public web server. No authentication is included.

## Important

The inherited bot code contains Selenium/GUI auto-entry behavior and browser stealth settings; it has **not** been tested or security-audited for use. The original README mentions an MIT license, but there is no LICENSE file at the repository root, so reuse/distribution rights for the original code are **not verified**. This version adds separate original files instead of rewriting inherited files. Confirm the upstream project's actual license before redistributing inherited code.
