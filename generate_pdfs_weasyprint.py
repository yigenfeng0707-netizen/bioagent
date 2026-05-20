"""Generate PDFs from HTML using WeasyPrint (fast, no browser needed)"""
import os
import sys
from weasyprint import HTML, CSS

def generate_pdfs():
    """Generate all required PDF submissions"""
    print("=" * 70)
    print("BioAgent PDF Generator (WeasyPrint Edition)")
    print("=" * 70)

    output_dir = "output"
    os.makedirs(output_dir, exist_ok=True)

    # 1. Technical Report (A4)
    print("\n[1/2] Generating Technical Report PDF (A4)...")
    try:
        report_html = "docs/technical_report_final.html"
        report_pdf = os.path.join(output_dir, "BioAgent-冯亦根-技术报告.pdf")

        html = HTML(filename=report_html)
        css = CSS(string='''
            @page {
                size: A4;
                margin: 2cm 1.5cm;
            }
            body {
                font-family: "Times New Roman", Times, serif;
                font-size: 10pt;
                line-height: 1.5;
            }
        ''')

        html.write_pdf(report_pdf, stylesheets=[css])
        size_kb = os.path.getsize(report_pdf) / 1024
        print(f"  ✓ Technical Report: {report_pdf} ({size_kb:.1f} KB)")
    except Exception as e:
        print(f"  ✗ Error: {e}")

    # 2. Poster (A0 Landscape)
    print("\n[2/2] Generating Poster PDF (A0 Landscape)...")
    try:
        poster_html = "assets/poster_A0.html"
        poster_pdf = os.path.join(output_dir, "BioAgent-冯亦根-Poster.pdf")

        html = HTML(filename=poster_html)
        css = CSS(string='''
            @page {
                size: 1189mm 841mm;  /* A0 landscape */
                margin: 10mm;
                orientation: landscape;
            }
            body {
                width: 1189mm;
                height: 841mm;
            }
        ''')

        html.write_pdf(poster_pdf, stylesheets=[css])
        size_kb = os.path.getsize(poster_pdf) / 1024
        print(f"  ✓ Poster A0: {poster_pdf} ({size_kb:.1f} KB)")
    except Exception as e:
        print(f"  ✗ Error: {e}")

    print("\n" + "=" * 70)
    print("✓ PDF generation completed!")
    print(f"Output directory: {os.path.abspath(output_dir)}")
    print("=" * 70)

if __name__ == "__main__":
    generate_pdfs()
