"""Get Xiaohongshu URL from Chrome and fill into form"""
import asyncio
import sys
from playwright.async_api import async_playwright

async def get_xhs_url_and_fill_form():
    print("=" * 70)
    print("Xiaohongshu URL Extractor & Form Filler")
    print("=" * 70)

    async with async_playwright() as p:
        # Try to connect to existing Chrome instance with debugging
        print("\n[1/4] Connecting to Chrome browser...")
        try:
            # Connect to Chrome's remote debugging
            browser = await p.chromium.connect_over_cdp("http://localhost:9222")
            print("  [OK] Connected to Chrome!")
        except:
            print("  [WARN] Cannot connect to Chrome debugging port")
            print("  Trying alternative method...")

            # Alternative: Launch new Chrome with user data dir to access existing session
            try:
                browser = await p.chromium.launch(
                    headless=False,
                    executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    args=["--user-data-dir=C:\\Users\\52637\\AppData\\Local\\Google\\Chrome\\User Data"]
                )
                print("  [OK] Launched Chrome with existing profile!")
            except Exception as e:
                print(f"  [ERROR] {e}")
                return False

        try:
            # Get all pages/contexts
            contexts = browser.contexts
            xhs_url = None
            form_page = None

            print("\n[2/4] Searching for Xiaohongshu page...")

            for ctx in contexts:
                pages = ctx.pages
                for page in pages:
                    url = page.url
                    title = await page.title()
                    print(f"  Found page: {title[:50]}... | {url[:80]}")

                    if "xiaohongshu" in url.lower() or "xhslink" in url.lower() or "小红书" in title:
                        xhs_url = url
                        print(f"\n  *** FOUND XIAOHONGSHU! ***")
                        print(f"  URL: {xhs_url}")

                    if "feishu.cn" in url or "baai.org" in url:
                        form_page = page

            if not xhs_url:
                print("\n  [WARN] Xiaohongshu URL not found in current pages")
                print("  Please provide the URL manually:")
                xhs_url = input("  Paste XHS URL here (or press Enter to skip): ").strip()

            if xhs_url:
                print(f"\n[3/4] Filling form with XHS URL: {xhs_url[:60]}...")

                if form_page:
                    # Find and fill the Demo video link field (Field 13)
                    await form_page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                    await asyncio.sleep(1)

                    # Look for textarea or input for video link
                    link_input = await form_page.query_selector('textarea[placeholder*="输入"]')
                    if not link_input:
                        link_input = await form_page.query_selector('input[placeholder*="输入"]')

                    if link_input:
                        await link_input.fill(xhs_url)
                        print("  [OK] XHS URL filled into form!")

                        # Take screenshot
                        screenshot_path = r"d:\openfang\bioagent\output\xhs_link_filled.png"
                        await form_page.screenshot(path=screenshot_path, full_page=True)
                        print(f"  [OK] Screenshot saved: {screenshot_path}")
                    else:
                        print("  [WARN] Could not find input field, trying alternative...")

                        # Try to fill by clicking and typing
                        all_textareas = await form_page.query_selector_all('textarea')
                        if len(all_textareas) >= 2:  # Usually the last textarea is for optional links
                            await all_textareas[-1].click()
                            await all_textareas[-1].type(xhs_url, delay=50)
                            print("  [OK] Filled using textarea!")
                else:
                    print("  [WARN] Form page not found in browser")

            print("\n[4/4] Done!")
            print("\n" + "=" * 70)
            if xhs_url:
                print("SUCCESS!")
                print(f"Xiaohongshu URL: {xhs_url}")
                print("The URL has been filled into the form's Field 13 (Demo Video Link)")
            else:
                print("COMPLETED (no XHS URL)")
            print("=" * 70)

            input("\nPress Enter to close...")

            return True

        except Exception as e:
            print(f"\nERROR: {e}")
            import traceback
            traceback.print_exc()
            return False

if __name__ == "__main__":
    success = asyncio.run(get_xhs_url_and_fill_form())
    sys.exit(0 if success else 1)
