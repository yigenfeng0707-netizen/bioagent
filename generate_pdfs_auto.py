"""Generate PDFs from HTML using Playwright"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src'))

from playwright.async_api import async_playwright

async def generate_pdfs():
    """Generate all required PDF submissions"""
    print("Starting PDF generation...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # Create output directory
        os.makedirs("output", exist_ok=True)
        
        # 1. Generate Technical Report PDF (A4)
        print("\n[1/3] Generating Technical Report PDF (A4)...")
        page = await browser.new_page()
        report_path = os.path.abspath("docs/technical_report_final.html")
        await page.goto(f"file:///{report_path.replace(os.sep, '/')}")
        await page.wait_for_timeout(2000)
        
        await page.pdf(
            path="output/BioAgent_Technical_Report.pdf",
            format="A4",
            margin={
                "top": "2.5cm",
                "bottom": "2.5cm", 
                "left": "2cm",
                "right": "2cm"
            },
            print_background=True
        )
        print("  ✓ Technical Report: output/BioAgent_Technical_Report.pdf")
        await page.close()
        
        # 2. Generate Poster A0 PDF
        print("\n[2/3] Generating Poster A0 PDF...")
        page = await browser.new_page()
        poster_path = os.path.abspath("assets/poster_A0.html")
        await page.goto(f"file:///{poster_path.replace(os.sep, '/')}")
        await page.wait_for_timeout(2000)
        
        await page.pdf(
            path="output/BioAgent_Poster_A0.pdf",
            format="A0",
            landscape=True,
            margin="10mm",
            print_background=True
        )
        print("  ✓ Poster A0: output/BioAgent_Poster_A0.pdf")
        await page.close()
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(generate_pdfs())
    print("\n✓ All PDFs generated successfully!")