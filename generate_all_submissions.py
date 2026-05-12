"""
一键生成所有比赛提交材料的PDF和视频
"""
import subprocess
import sys
import os

def check_tool(tool_name):
    """检查工具是否可用"""
    try:
        result = subprocess.run([tool_name, '--version'], capture_output=True, text=True)
        return result.returncode == 0
    except:
        return False

print("=" * 70)
print("BioAgent 比赛材料生成器")
print("=" * 70)

# 检查环境
tools = {
    'Python': sys.executable,
    'Chrome/Edge': 'chrome' if os.path.exists(r'C:\Program Files\Google\Chrome\Application\chrome.exe') else 'msedge',
    'FFmpeg': 'ffmpeg'
}

print("\n[环境检查]")
for name, path in tools.items():
    available = check_tool(path.split()[0] if ' ' in path else path)
    status = "✓" if available else "✗"
    print(f"  {status} {name}: {path}")

# 生成PDF的脚本
generate_pdf_script = '''
import asyncio
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from playwright.async_api import async_playwright

async def generate_pdfs():
    print("启动浏览器生成PDF...")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        
        # 1. 生成技术报告PDF
        print("\\n[1/3] 生成技术报告 PDF...")
        page = await browser.new_page()
        report_path = os.path.abspath("docs/technical_report_final.html")
        await page.goto(f"file:///{report_path.replace(chr(92), '/')}")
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
        print("  ✓ 技术报告 PDF 已生成: output/BioAgent_Technical_Report.pdf")
        await page.close()
        
        # 2. 生成Poster PDF (A0)
        print("[2/3] 生成 Poster A0 PDF...")
        page = await browser.new_page()
        poster_path = os.path.abspath("assets/poster_A0.html")
        await page.goto(f"file:///{poster_path.replace(chr(92), '/')}")
        await page.wait_for_timeout(2000)
        
        await page.pdf(
            path="output/BioAgent_Poster_A0.pdf",
            format="A0",
            landscape=True,
            margin="10mm",
            print_background=True
        )
        print("  ✓ Poster A0 PDF 已生成: output/BioAgent_Poster_A0.pdf")
        await page.close()
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(generate_pdfs())
'''

# 创建输出目录
os.makedirs("output", exist_ok=True)

# 写入脚本
with open("generate_pdfs_auto.py", "w", encoding='utf-8') as f:
    f.write(generate_pdf_script)

print("\n[开始生成]")
print("-" * 70)

# 尝试使用playwright生成PDF
try:
    import subprocess
    result = subprocess.run([sys.executable, "-m", "pip", "install", "playwright", "-q"], 
                         capture_output=True)
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], 
                    capture_output=True)
    
    result = subprocess.run([sys.executable, "generate_pdfs_auto.py"], 
                          capture_output=True, text=True, timeout=60)
    print(result.stdout)
    if result.stderr:
        print("错误:", result.stderr)
except Exception as e:
    print(f"\n自动生成失败: {e}")
    print("\n[备用方案] 使用浏览器手动转换:")
    print("  1. 用Chrome打开 docs/technical_report_final.html")
    print("  2. Ctrl+P 打印 → 选择'另存为PDF'")
    print("  3. 同样处理 assets/poster_A0.html")

print("\n" + "=" * 70)