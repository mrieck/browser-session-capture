"""
Browser Session Capture Script

Run this locally to generate a browser_session.json for OAuth and platform logins.
This allows you to use sites that require Google OAuth or have existing accounts on platforms.
Uses the same browser settings as the Apify product submitter agent.

Usage:
    1. Run: python capture_browser_session.py
    2. Log into any platforms you need (Google, Reddit, Twitter, etc.)
    3. Press Enter in the terminal after logging into all platforms
    4. Upload browser_session.json to the 'Browser Session' field in Apify

Requirements:
    pip install camoufox browserforge
"""
import asyncio
import json
from camoufox.async_api import AsyncCamoufox
from browserforge.fingerprints import Screen


async def main():
    # Match agent settings from apify-product-directory-submit/src/main.py
    screen_width = 1440
    screen_height = 900

    print("=" * 60)
    print("Browser Session Capture Script")
    print("=" * 60)
    print()
    print(f"Browser settings (matching agent):")
    print(f"  Screen: {screen_width}x{screen_height}")
    print(f"  OS: macos, humanize: True, geoip: True")
    print()
    print("A browser will open. Please log into any platforms you need:")
    print()
    print("  For OAuth signups (recommended):")
    print("    - Google (accounts.google.com)")
    print()
    print("  For custom platform posting:")
    print("    - Reddit, Twitter, HackerNews, etc.")
    print()
    print("After logging into all needed platforms, return here and press Enter.")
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
            viewport={'width': screen_width, 'height': screen_height}
        )
        page = await context.new_page()

        # Start at Google login as a common starting point (use domcontentloaded to avoid hanging)
        await page.goto("https://accounts.google.com", wait_until='domcontentloaded', timeout=60000)

        # Wait for user to log in manually
        input("Press Enter after you've logged into all platforms...")

        # Capture storage state (cookies + localStorage for ALL visited domains)
        storage_state = await context.storage_state()

        # Save to file
        output_file = "browser_session.json"
        with open(output_file, "w") as f:
            json.dump(storage_state, f, indent=2)

        print()
        print("=" * 60)
        print(f"Saved to {output_file}")
        print("=" * 60)
        print()
        print("Next steps:")
        print(f"  Upload {output_file} to the 'Browser Session' field in Apify")
        print()
        print("The session contains cookies for all platforms you logged into.")
        print()


if __name__ == "__main__":
    asyncio.run(main())
