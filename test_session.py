"""
Browser Session Test Script

Tests if a previously captured browser session is still active.
Opens Camoufox with the saved session so you can verify logins are still valid.
Uses the same browser settings as the Apify product submitter agent.

Usage:
    python test_session.py [session_file] [url]

    If no file is specified, defaults to browser_session.json
    If no url is specified, defaults to https://myaccount.google.com
"""
import asyncio
import json
import sys
import os
from camoufox.async_api import AsyncCamoufox
from browserforge.fingerprints import Screen


async def main():
    session_file = sys.argv[1] if len(sys.argv) > 1 else "browser_session.json"
    start_url = sys.argv[2] if len(sys.argv) > 2 else "https://myaccount.google.com"

    if not os.path.exists(session_file):
        print(f"Error: Session file '{session_file}' not found.")
        print("Run capture_browser_session.py first to create a session.")
        sys.exit(1)

    with open(session_file, "r") as f:
        storage_state = json.load(f)

    cookie_count = len(storage_state.get("cookies", []))
    origins = storage_state.get("origins", [])

    # Match agent settings from apify-product-directory-submit/src/main.py
    screen_width = 1440
    screen_height = 900

    print("=" * 60)
    print("Browser Session Test")
    print("=" * 60)
    print()
    print(f"Loaded session from: {session_file}")
    print(f"  Cookies: {cookie_count}")
    print(f"  Origins with localStorage: {len(origins)}")
    print()
    print(f"Browser settings (matching agent):")
    print(f"  Screen: {screen_width}x{screen_height}")
    print(f"  OS: macos, humanize: True, geoip: True")
    print()

    # Show domains in the session
    domains = set()
    for cookie in storage_state.get("cookies", []):
        domain = cookie.get("domain", "").lstrip(".")
        if domain:
            domains.add(domain)

    if domains:
        print("Domains in session:")
        for domain in sorted(domains):
            print(f"  - {domain}")
        print()

    print(f"Opening browser to: {start_url}")
    print("Check if you're still logged in to your accounts.")
    print()
    print("Press Enter in this terminal when done to close the browser.")
    print()

    # Use same Camoufox settings as the agent
    async with AsyncCamoufox(
        headless=False,
        humanize=True,
        screen=Screen(max_width=screen_width, max_height=screen_height),
        geoip=True,
        os="macos",
    ) as browser:
        context = await browser.new_context(
            storage_state=storage_state,
            viewport={'width': screen_width, 'height': screen_height}
        )
        page = await context.new_page()

        # Use domcontentloaded to avoid hanging on sites with persistent connections
        await page.goto(start_url, wait_until='domcontentloaded', timeout=60000)
        await asyncio.sleep(2)  # Allow time for additional resources

        input("Press Enter to close the browser...")

    print()
    print("Browser closed.")


if __name__ == "__main__":
    asyncio.run(main())
