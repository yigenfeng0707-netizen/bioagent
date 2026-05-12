"""Final auto-push - creates repo then pushes"""
import subprocess
import sys
import os

def run(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, 
                         timeout=timeout, cwd=os.path.dirname(os.path.abspath(__file__)))
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except Exception as e:
        return False, "", str(e)

def main():
    print("=" * 60)
    print("  BioAgent - Final Auto Push")
    print("=" * 60)
    
    # Step 1: Create repo using gh (if available) or browser
    print("\n[Step 1] Creating GitHub repository...")
    
    # Try gh CLI first
    ok, _, err = run("gh auth status", timeout=5)
    if "logged in to github.com" in err.lower() or ok:
        print("  Using GitHub CLI...")
        cmd = 'gh repo create yigenfeng0707/bioagent --public --description "BioAgent: AI-Powered Research Agent for Bioinformatics" --source=. --push'
        ok2, out2, err2 = run(cmd, timeout=180)
        
        if ok2:
            print("\n" + "=" * 60)
            print("  SUCCESS! Repository created and code pushed!")
            print("  URL: https://github.com/yigenfeng0707/bioagent")
            print("=" * 60)
            return True
        else:
            print(f"  gh failed: {err2[:200]}")
    
    # Fallback: Use git push directly (will prompt for auth and create remote if needed)
    print("  Using direct git push (may open browser)...")
    
    # Configure remote
    run("git remote remove origin")
    run("git remote add origin https://github.com/yigenfeng0707/bioagent.git")
    
    # Push
    print("\n[Step 2] Pushing code (this may take 2-3 minutes)...")
    print("  If prompted for credentials, allow the authentication")
    ok3, out3, err3 = run("git push -u origin master", timeout=300)
    
    if ok3:
        print("\n" + "=" * 60)
        print("  SUCCESS! Code pushed to GitHub!")
        print("  Repository: https://github.com/yigenfeng0707/bioagent")
        print("=" * 60)
        return True
    else:
        print(f"\n  Error: {err3[:400]}")
        print("\n" + "-" * 60)
        print("  MANUAL STEPS REQUIRED:")
        print("  1. Open: https://github.com/new")
        print("  2. Name: bioagent")
        print("  3. Description: BioAgent: AI-Powered Research Agent")
        print("  4. Click: Create repository")
        print("  5. Then run this script again")
        print("-" * 60)
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)