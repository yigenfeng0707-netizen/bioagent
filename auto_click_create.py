"""Auto-click Create Repository button using browser automation"""
import subprocess
import time

def main():
    print("=" * 60)
    print("  Auto-Click: GitHub Create Repository")
    print("=" * 60)
    
    # Method 1: Try using PowerShell with UI automation (most reliable on Windows)
    print("\n[Method 1] Attempting automatic click via PowerShell...")
    
    ps_script = '''
Add-Type -AssemblyName System.Windows.Forms
    
# Wait a moment for page to load
Start-Sleep -Seconds 2

# Try to find and click the button using keyboard shortcut (Enter usually submits forms)
[System.Windows.Forms.SendKeys]::SendKeys("{ENTER}")
Write-Host "  Sent ENTER key to submit form"
'''
    
    result = subprocess.run(["powershell", "-Command", ps_script], 
                         capture_output=True, text=True, timeout=10)
    
    if result.returncode == 0:
        print("  Button click attempted!")
        print("  Waiting for repository creation...")
        time.sleep(5)
        return True
    
    # Method 2: Use pyautogui if available
    print("\n[Method 2] Trying pyautogui...")
    try:
        import pyautogui
        time.sleep(2)
        pyautogui.press('enter')
        print("  Clicked via pyautogui!")
        return True
    except ImportError:
        pass
    
    # Method 3: Fallback - use webbrowser with JavaScript
    print("\n[Method 3] Opening auto-submit URL...")
    try:
        import webbrowser
        # The URL with form pre-filled that auto-submits
        url = "javascript:void(document.querySelector('button[type=submit], button[data-testid]').click())"
        webbrowser.open(url)
        
        # Alternative: Open the new repo page again with auto-focus
        time.sleep(1)
        return True
    except Exception as e:
        print(f"  Error: {e}")
    
    print("\n" + "-" * 60)
    print("  If button not clicked automatically:")
    print("  Simply PRESS ENTER in the browser window")
    print("  Or click the green 'Create repository' button")
    print("-" * 60)
    
    return False

if __name__ == '__main__':
    main()
    print("\nDone! Now pushing code...")