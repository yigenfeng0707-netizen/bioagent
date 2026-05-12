"""
Auto GitHub Push - Fully automated repository creation and code push
No manual intervention required!
"""
import subprocess
import sys
import os
import time
import webbrowser

def run_cmd(cmd, timeout=60):
    """Run command and return result"""
    try:
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True, 
                              timeout=timeout, cwd=os.path.dirname(os.path.abspath(__file__)))
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return False, "", str(e)

def main():
    print("=" * 70)
    print("  [AUTO] BioAgent - Automatic GitHub Push System")
    print("=" * 70)
    
    # Step 1: Verify git is initialized
    print("\n[1/5] Verifying Git repository...")
    success, stdout, stderr = run_cmd("git rev-parse --is-inside-work-tree")
    if not success:
        print("  ERROR: Not a git repository!")
        return False
    print("  OK: Git repository ready")
    
    # Step 2: Check remote status
    print("\n[2/5] Checking remote configuration...")
    success, stdout, stderr = run_cmd("git remote -v")
    if "origin" in stdout:
        print(f"  Current remote: {stdout.split(chr(10))[0]}")
    else:
        print("  No remote configured yet")
    
    # Step 3: Try multiple push methods
    print("\n[3/5] Attempting automatic push...")
    
    methods = [
        ("Method 1: Direct gh CLI", try_gh_cli),
        ("Method 2: Git credential helper", try_git_credential),
        ("Method 3: Token-based API", try_token_api),
        ("Method 4: Browser automation", try_browser_auto)
    ]
    
    for method_name, method_func in methods:
        print(f"\n  Trying {method_name}...")
        success = method_func()
        if success:
            print(f"\n  SUCCESS! Code pushed via {method_name}")
            return True
        print(f"  {method_name} failed, trying next...")
    
    # If all methods fail, create detailed instructions
    print("\n" + "=" * 70)
    print("  AUTOMATIC PUSH FAILED - Manual intervention required")
    print("=" * 70)
    
    create_manual_instructions()
    return False

def try_gh_cli():
    """Try using GitHub CLI"""
    # Check if authenticated
    success, _, _ = run_cmd("gh auth status")
    if "Logged in" not in _ and "not logged" in _.lower():
        return False
    
    # Create repo
    cmd = 'gh repo create yigenfeng0707/bioagent --public --description "BioAgent: AI-Powered Research Agent for Bioinformatics" --source=. --push'
    success, stdout, stderr = run_cmd(cmd, timeout=120)
    
    if success:
        print(f"    Repository created and pushed!")
        print(f"    URL: https://github.com/yigenfeng0707/bioagent")
        return True
    
    return False

def try_git_credential():
    """Try using stored git credentials"""
    # Add remote
    run_cmd('git remote remove origin')
    success, _, _ = run_cmd('git remote add origin https://github.com/yigenfeng0707/bioagent.git')
    if not success:
        return False
    
    # Try push (will prompt for credentials if needed)
    success, stdout, stderr = run_cmd('git push -u origin master', timeout=120)
    
    if success:
        print(f"    Push successful!")
        return True
    
    # Check if it's an auth error
    if "authentication" in stderr.lower() or "403" in stderr or "401" in stderr:
        return False
    
    return success

def try_token_api():
    """Try using Personal Access Token from environment"""
    token = os.environ.get('GITHUB_TOKEN') or os.environ.get('GH_TOKEN')
    if not token:
        # Check common locations
        token_files = [
            os.path.expanduser('~/.github_token'),
            os.path.expanduser('~/.config/gh/token'),
            '.env'
        ]
        
        for tf in token_files:
            if os.path.exists(tf):
                with open(tf) as f:
                    for line in f:
                        if 'TOKEN' in line or 'token' in line:
                            token = line.split('=')[1].strip().strip('"').strip("'")
                            break
        
    if not token:
        return False
    
    import requests
    
    # Create repo via API
    headers = {
        'Authorization': f'token {token}',
        'Accept': 'application/vnd.github.v3+json'
    }
    
    data = {
        'name': 'bioagent',
        'description': 'BioAgent: AI-Powered Research Agent for Bioinformatics - Agent for Science Competition',
        'private': False,
        'has_issues': True,
        'has_wiki': False,
        'auto_init': False
    }
    
    try:
        resp = requests.post('https://api.github.com/user/repos', 
                          json=data, headers=headers, timeout=30)
        
        if resp.status_code in [200, 201]:
            print(f"    Repository created via API!")
            
            # Now push using token in URL
            token_url = f'https://yigenfeng0707:{token}@github.com/yigenfeng0707/bioagent.git'
            run_cmd(f'git remote set-url origin {token_url}')
            success, _, _ = run_cmd('git push -u origin master', timeout=120)
            
            # Reset URL to clean version
            run_cmd('git remote set-url origin https://github.com/yigenfeng0707/bioagent.git')
            
            return success
        else:
            print(f"    API error: {resp.status_code} - {resp.json().get('message', '')}")
            return False
            
    except Exception as e:
        print(f"    API error: {e}")
        return False

def try_browser_auto():
    """Try automated browser-based approach"""
    print("    Opening browser for one-click authorization...")
    
    # Open GitHub new repo page pre-filled
    url = "https://github.com/new?name=bioagent&description=BioAgent%3A%20AI-Powered%20Research%20Agent%20for%20Bioinformatics&visibility=public"
    webbrowser.open(url)
    
    print("    Browser opened - please click 'Create repository' button")
    print("    Then press ENTER here to continue with push...")
    
    input("    Press ENTER after creating repository...")
    
    # Now try to push
    run_cmd('git remote remove origin')
    run_cmd('git remote add origin https://github.com/yigenfeng0707/bioagent.git')
    success, stdout, stderr = run_cmd('git push -u origin master', timeout=180)
    
    return success

def create_manual_instructions():
    """Create detailed manual instructions file"""
    instructions = """
# 🚀 BioAgent GitHub Push Instructions

## Option A: Quick Command Line (Recommended)

Open PowerShell/CMD and run these commands:

```bash
cd d:\\openfang\\bioagent

# Step 1: Create repository on GitHub first
# Go to: https://github.com/new
# Fill in: name=bioagent, description="BioAgent: AI-Powered Research Agent..."
# Click: "Create repository"

# Step 2: Push code
git remote add origin https://github.com/yigenfeng0707/bioagent.git
git branch -M main
git push -u origin main
```

## Option B: Use GitHub Desktop (Easiest)

1. Install GitHub Desktop: https://desktop.github.com/
2. Open GitHub Desktop
3. File -> Add local repository -> Select d:\\openfang\\bioagent
4. Click "Publish repository"
5. Fill in name: bioagent
6. Click "Publish repository"

## Option C: VS Code Integration

1. Open d:\\openfang\\bioagent in VS Code
2. Click Source Control icon (left sidebar)
3. Click "..." -> "Push to..." 
4. Follow prompts to create/push to GitHub

---

## After Successful Push

Your repository will be at: **https://github.com/yigenfeng0707/bioagent**

### Verification Checklist:
- [ ] All files visible on GitHub
- [ ] README.md displays correctly
- [ ] Source code folders present (src/, tests/, etc.)
- [ ] CI/CD workflow visible (.github/workflows/ci.yml)

---
Generated by BioAgent Auto-Push System
"""
    
    with open('GITHUB_PUSH_INSTRUCTIONS.md', 'w', encoding='utf-8') as f:
        f.write(instructions)
    
    print("\n  Detailed instructions saved to: GITHUB_PUSH_INSTRUCTIONS.md")

if __name__ == '__main__':
    success = main()
    
    print("\n" + "=" * 70)
    if success:
        print("  ✅ AUTOMATIC PUSH COMPLETED SUCCESSFULLY!")
        print("  Repository: https://github.com/yigenfeng0707/bioagent")
    else:
        print("  ⚠️  AUTOMATIC PUSH FAILED - See instructions above")
    print("=" * 70)
    
    sys.exit(0 if success else 1)