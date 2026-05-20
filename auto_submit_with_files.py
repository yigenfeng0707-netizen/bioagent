"""Auto-submit BioAgent competition form using system Edge browser"""
import asyncio
import os
import sys
from playwright.async_api import async_playwright

# File paths
BASE_DIR = r"d:\openfang\bioagent\output"
TECH_REPORT = os.path.join(BASE_DIR, "BioAgent_Technical_Report.pdf")
POSTER = os.path.join(BASE_DIR, "BioAgent_Poster_A0.pdf")
DEMO_VIDEO = os.path.join(BASE_DIR, "BioAgent-Demo-Final.mp4")

FORM_URL = "https://baai.org/l/JHNfn"

async def submit_form():
    print("=" * 70)
    print("BioAgent Auto-Submission Tool (System Browser Edition)")
    print("=" * 70)
    
    # Verify files exist
    files = {
        "Technical Report": TECH_REPORT,
        "Poster": POSTER,
        "Demo Video": DEMO_VIDEO
    }
    
    print("\n[1/6] Checking files...")
    for name, path in files.items():
        if os.path.exists(path):
            size_mb = os.path.getsize(path) / (1024 * 1024)
            print(f"  [OK] {name}: {os.path.basename(path)} ({size_mb:.2f} MB)")
        else:
            print(f"  [FAIL] {name}: NOT FOUND at {path}")
            return False
    
    async with async_playwright() as p:
        print("\n[2/6] Launching Edge browser...")
        try:
            # Use system Edge browser instead of Playwright's Chromium
            browser = await p.chromium.launch(
                headless=False,
                executable_path=r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
            )
        except:
            try:
                # Fallback to Chrome
                browser = await p.chromium.launch(
                    headless=False,
                    executable_path=r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                )
            except Exception as e:
                print(f"  [ERROR] Cannot find Edge or Chrome: {e}")
                print("  Please install Edge or Chrome browser")
                return False
        
        context = await browser.new_context()
        page = await context.new_page()
        
        print("\n[3/6] Opening form page...")
        await page.goto(FORM_URL)
        await page.wait_for_load_state('networkidle')
        await asyncio.sleep(3)
        
        print(f"  [OK] Page loaded: {page.url}")
        
        try:
            # Scroll to bottom to see all fields
            print("\n[4/6] Scrolling to upload sections...")
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await asyncio.sleep(2)
            
            # Find all file inputs
            inputs = await page.query_selector_all('input[type="file"]')
            print(f"  Found {len(inputs)} file upload fields")
            
            # Upload Technical Report (Field 10)
            if len(inputs) >= 1:
                print("\n  [4a] Uploading Technical Report PDF...")
                await inputs[0].set_input_files(TECH_REPORT)
                print(f"      -> Uploaded: BioAgent_Technical_Report.pdf")
                await asyncio.sleep(2)
            
            # Upload Poster (Field 11)
            if len(inputs) >= 2:
                print("  [4b] Uploading Poster PDF...")
                await inputs[1].set_input_files(POSTER)
                print(f"      -> Uploaded: BioAgent_Poster_A0.pdf")
                await asyncio.sleep(2)
            
            # Upload Demo Video (Field 12)
            if len(inputs) >= 3:
                print("  [4c] Uploading Demo Video...")
                await inputs[2].set_input_files(DEMO_VIDEO)
                print(f"      -> Uploaded: BioAgent-Demo-Final.mp4")
                await asyncio.sleep(3)
            
            print("\n[5/6] Taking screenshot of current state...")
            screenshot_path = os.path.join(BASE_DIR, "form_upload_status.png")
            await page.screenshot(path=screenshot_path, full_page=True)
            print(f"  [OK] Screenshot saved: {screenshot_path}")
            
            print("\n" + "=" * 70)
            print("FILE UPLOAD COMPLETED SUCCESSFULLY!")
            print("=" * 70)
            print("\nUploaded files:")
            print(f"  - Technical Report: {os.path.basename(TECH_REPORT)}")
            print(f"  - Poster: {os.path.basename(POSTER)}")
            print(f"  - Demo Video: {os.path.basename(DEMO_VIDEO)}")
            print(f"\nScreenshot saved: {screenshot_path}")
            print("\nNext steps:")
            print("  1. Check the browser window to verify uploads")
            print("  2. Confirm originality statement (Field 14) if needed")
            print("  3. Click Submit button when ready")
            print("\nBrowser will stay open for your verification...")
            
            # Keep browser open for manual verification
            input("\nPress Enter to close browser and finish...")
            
            return True
            
        except Exception as e:
            print(f"\nERROR during upload: {e}")
            import traceback
            traceback.print_exc()
            error_screenshot = os.path.join(BASE_DIR, "error_state.png")
            await page.screenshot(path=error_screenshot, full_page=True)
            print(f"Error screenshot saved: {error_screenshot}")
            return False
        
        finally:
            await browser.close()

if __name__ == "__main__":
    success = asyncio.run(submit_form())
    sys.exit(0 if success else 1)
