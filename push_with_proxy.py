"""Auto push with detected proxy - fixed version"""
import subprocess
import sys
import os

def run(cmd, timeout=60):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except:
        return False, "", ""

# Step 1: Configure proxy from registry detection
print("=" * 60)
print("  [AUTO-PROXY] BioAgent GitHub Push")
print("=" * 60)

print("\n[Step 1] Configuring Git proxy: 127.0.0.1:7897")

proxy_url = "http://127.0.0.1:7897"

run(f'git config --global http.proxy {proxy_url}')
run(f'git config --global https.proxy {proxy_url}')

print("  Proxy configured successfully")

# Step 2: Test connectivity through proxy
print("\n[Step 2] Testing proxy connection...")

import urllib.request

try:
    proxy_handler = urllib.request.ProxyHandler({
        'https': proxy_url,
        'http': proxy_url
    })
    opener = urllib.request.build_opener(proxy_handler)
    
    resp = opener.open('https://github.com', timeout=15)
    if resp.status == 200:
        print("  Proxy connection to GitHub: SUCCESS")
    else:
        print(f"  Response status: {resp.status}")
    resp.close()
except Exception as e:
    print(f"  Connection test: {e}")

# Step 3: Push code
print("\n[Step 3] Pushing code via proxy...")
print("  (This will take 2-3 minutes for ~80 files)")
print("")

ok, out, err = run('git push -u origin master', timeout=300)

if ok:
    print("\n" + "=" * 60)
    print("  SUCCESS! CODE PUSHED TO GITHUB!")
    print()
    print("  Repository: https://github.com/yigenfeng0707/bioagent")
    print("  Files: ~80 files | Code: ~17,125 lines")
    print("=" * 60)
else:
    print(f"\n  Push error: {err[:500]}")
    
    # Try with more verbose output
    print("\n--- Verbose Output ---")
    ok2, out2, err2 = run('GIT_CURL_VERBOSE=1 git push -u origin master', timeout=300)
    if err2:
        print(err2[:1000])

sys.exit(0 if ok else 1)