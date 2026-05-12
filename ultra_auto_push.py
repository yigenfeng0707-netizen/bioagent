"""Ultra-auto GitHub push - creates repo and pushes all code"""
import subprocess
import json
import urllib.request
import os
import sys

def run(cmd, timeout=30, input=None):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout, input=input)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except:
        return False, "", ""

def main():
    print("=" * 60)
    print("  [ULTRA-AUTO] BioAgent GitHub Push")
    print("=" * 60)
    
    # Step 1: Get credentials from git credential manager
    print("\n[1/4] Getting GitHub credentials...")
    ok, out, err = run('git credential fill', input=b'host=github.com\nprotocol=https\n\n')
    
    creds = {}
    if ok:
        for line in out.split('\n'):
            if '=' in line:
                k, v = line.split('=', 1)
                creds[k.strip()] = v.strip()
    
    token = creds.get('password', '')
    user = 'yigenfeng0707'
    
    if not token:
        print("  ERROR: No credentials found in git credential store")
        print("  Trying alternative: gh CLI or direct git push...")
        
        # Try gh CLI
        ok2, _, _ = run('gh auth status', timeout=5)
        if ok2 and 'logged' in _.lower():
            print("  Using GitHub CLI...")
            ok3, out3, _ = run('gh repo create yigenfeng0707/bioagent --public --description "BioAgent: AI-Powered Research Agent for Bioinformatics" --source=. --push', timeout=180)
            if ok3:
                print("\n  SUCCESS! Repository created and pushed!")
                return True
        
        # Fallback to direct git push (will prompt browser)
        print("\n[2/4] Pushing via git (browser may open)...")
        run('git remote remove origin')
        run('git remote add origin https://github.com/yigenfeng0707/bioagent.git')
        ok4, out4, err4 = run('git push -u origin master', timeout=300)
        
        if ok4:
            print("\n  SUCCESS! Code pushed to GitHub!")
            return True
        else:
            print(f"\n  Push failed: {err4[:300]}")
            return False
    
    print(f"  Credentials obtained for user: {user}")
    
    # Step 2: Create repository via API
    print("\n[2/4] Creating repository on GitHub...")
    url = 'https://api.github.com/user/repos'
    data = json.dumps({
        'name': 'bioagent',
        'description': 'BioAgent: AI-Powered Research Agent for Bioinformatics - Agent for Science Competition',
        'private': False,
        'has_issues': True,
        'has_wiki': False,
        'auto_init': False
    }).encode('utf-8')
    
    req = urllib.request.Request(url, data=data, method='POST')
    req.add_header('Authorization', f'token {token}')
    req.add_header('Content-Type', 'application/json')
    req.add_header('Accept', 'application/vnd.github.v3+json')
    
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
            clone_url = result.get('clone_url', '')
            html_url = result.get('html_url', '')
            print(f"  Repository created successfully!")
            print(f"  URL: {html_url}")
            print(f"  Clone: {clone_url}")
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        if e.code == 422 and 'already exists' in body.lower():
            print("  Repository already exists (continuing)")
        elif e.code == 401:
            print("  Authentication failed - token invalid")
            print("  Falling back to direct git push...")
            token = None  # Force fallback
        else:
            print(f"  API Error {e.code}: {body[:200]}")
            print("  Continuing anyway (repo may already exist)...")
    
    # Step 3: Push code
    print("\n[3/4] Pushing code to GitHub...")
    
    run('git remote remove origin')
    
    if token:
        # Use token in URL for authentication
        token_url = f'https://{user}:{token}@github.com/{user}/bioagent.git'
        run(f'git remote set-url origin {token_url}')
    else:
        run('git remote add origin https://github.com/yigenfeng0707/bioagent.git')
    
    print("  Starting push (this may take 2-3 minutes for 80 files)...")
    ok5, out5, err5 = run('git push -u origin master', timeout=300)
    
    # Reset URL to clean version
    run('git remote set-url origin https://github.com/yigenfeng0707/bioagent.git')
    
    if ok5:
        print("\n" + "=" * 60)
        print("  SUCCESS! ALL TASKS COMPLETED AUTOMATICALLY!")
        print("  Your code is now live on GitHub:")
        print("  https://github.com/yigenfeng0707/bioagent")
        print("=" * 60)
        return True
    else:
        print(f"\n  Push error: {err5[:400]}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)