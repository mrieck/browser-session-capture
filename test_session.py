"""
Browser Session Test Script

Tests if a previously captured browser session is still active.
Opens Camoufox with the saved session so you can verify logins are still valid.

Usage:
    python test_session.py [session_file]

    If no file is specified, defaults to browser_session.json
"""
import asyncio
import json
import sys
import os
from camoufox.async_api import AsyncCamoufox


async def main():
    session_file = sys.argv[1] if len(sys.argv) > 1 else "browser_session.json"

    if not os.path.exists(session_file):
        print(f"Error: Session file '{session_file}' not found.")
        print("Run capture_browser_session.py first to create a session.")
        sys.exit(1)

    with open(session_file, "r") as f:
        storage_state = json.load(f)

    cookie_count = len(storage_state.get("cookies", []))
    origins = storage_state.get("origins", [])

    print("=" * 60)
    print("Browser Session Test")
    print("=" * 60)
    print()
    print(f"Loaded session from: {session_file}")
    print(f"  Cookies: {cookie_count}")
    print(f"  Origins with localStorage: {len(origins)}")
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

    print("Opening browser with saved session...")
    print("Check if you're still logged in to your accounts.")
    print()
    print("Press Enter in this terminal when done to close the browser.")
    print()

    async with AsyncCamoufox(headless=False) as browser:
        context = await browser.new_context(storage_state=storage_state)
        page = await context.new_page()

        # Navigate to Google account page to check login status
        await page.goto("https://myaccount.google.com")

        input("Press Enter to close the browser...")

    print()
    print("Browser closed.")


if __name__ == "__main__":
    asyncio.run(main())
