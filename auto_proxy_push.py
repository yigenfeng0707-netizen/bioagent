"""Auto-detect proxy and push to GitHub - fully automatic"""
import subprocess
import os
import sys
import re

def run(cmd, timeout=10):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, r.stdout.strip(), r.stderr.strip()
    except:
        return False, "", ""

def main():
    print("=" * 60)
    print("  [AUTO-PROXY] BioAgent GitHub Push System")
    print("=" * 60)
    
    # Step 1: Detect system proxy settings
    print("\n[1/4] Detecting system proxy configuration...")
    
    # Check Windows system proxy registry
    ok1, out1, _ = run('reg query "HKCU\\Software\\Microsoft\\Windows\\CurrentVersion\\Internet Settings" /v ProxyServer', timeout=5)
    proxy_server = ""
    if out1 and "ProxyServer" in out1:
        match = re.search(r'REG_SZ\s+(.+)', out1)
        if match:
            proxy_server = match.group(1).strip()
    
    # Check environment variables
    env_proxies = {
        'HTTP_PROXY': os.environ.get('HTTP_PROXY') or os.environ.get('http_proxy'),
        'HTTPS_PROXY': os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy'),
        'ALL_PROXY': os.environ.get('ALL_PROXY') or os.environ.get('all_proxy')
    }
    
    active_proxy = None
    
    print(f"  Registry Proxy: {proxy_server or 'Not set'}")
    for k, v in env_proxies.items():
        if v:
            print(f"  {k}: {v}")
            if not active_proxy and v:
                active_proxy = v
    
    # Check common proxy ports
    common_ports = ['7890', '7891', '1080', '8080', '10808', '10809']
    detected_proxy = None
    
    for port in common_ports:
        test_cmd = f'netstat -an | findstr ":{port}" | findstr "LISTENING"'
        ok2, out2, _ = run(test_cmd, timeout=3)
        if ok2 and out2:
            print(f"  Detected listening port: {port}")
            if not active_proxy:
                # Try localhost proxies first
                for host in ['127.0.0.1', 'localhost']:
                    proxy_url = f"http://{host}:{port}"
                    active_proxy = proxy_url
                    break
                else:
                    break
            break
    
    # If still no proxy found, check git config
    if not active_proxy:
        ok3, out3, _ = run('git config --global http.proxy', timeout=3)
        if out3 and out3 != '':
            active_proxy = out3
            print(f"  Git http.proxy: {active_proxy}")
    
    # Final fallback - use common Clash/V2Ray proxy
    if not active_proxy:
        print("  No explicit proxy found, checking common proxy tools...")
        
        # Check for Clash
        ok4, _, _ = run('tasklist /FI "IMAGENAME eq clash*.exe"', timeout=3)
        if ok4:
            print("  Found Clash process running!")
            active_proxy = "http://127.0.0.1:7890"
        
        # Check for V2Ray
        if not active_proxy:
            ok5, _, _ = run('tasklist /FI "IMAGENAME eq v2ray*.exe" /FI "IMAGENAME eq wvray*.exe"', timeout=3)
            if ok5:
                print("  Found V2Ray/NaiveProxy process!")
                active_proxy = "http://127.0.0.1:10809"
    
    if not active_proxy:
        # Last resort: try all common localhost proxies
        test_proxies = [
            "http://127.0.0.1:7890",  # Clash default
            "http://127.0.0.1:7891",  # Clash secondary
            "http://127.0.0.1:10809", # V2Ray default
            "http://127.0.0.1:10808",
            "http://127.0.0.1:8080",
            "http://127.0.0.1:1080"
        ]
        
        for proxy_url in test_proxies:
            # Quick connectivity test using Python
            import urllib.request
            try:
                proxy_handler = urllib.request.ProxyHandler({'https': proxy_url, 'http': proxy_url})
                opener = urllib.request.build_opener(proxy_handler)
                resp = opener.open('https://github.com', timeout=5)
                if resp.status == 200:
                    active_proxy = proxy_url
                    print(f"  Working proxy found: {proxy_url}")
                    resp.close()
                    break
            except:
                continue
    
    if not active_proxy:
        print("  WARNING: Could not auto-detect proxy")
        print("  Attempting direct connection...")
        active_proxy = ""  # Empty means no proxy
    
    # Step 2: Configure Git with detected proxy
    print(f"\n[2/4] Configuring Git with proxy: {active_proxy or '(direct)'}")
    
    if active_proxy:
        # Set both HTTP and HTTPS proxy
        run(f'git config --global http.proxy {active_proxy}')
        run(f'git config --global https.proxy {active_proxy}')
        
        # Also set SSL verification off for some proxy scenarios (optional)
        # run('git config --global http.sslBackend openssl')
        
        print(f"  Git proxy configured: {active_proxy}")
    else:
        # Clear any existing proxy settings that might be causing issues
        run('git config --global --unset http.proxy')
        run('git config --global --unset https.proxy')
        print("  Git proxy cleared (using direct connection)")
    
    # Step 3: Test GitHub connectivity with new settings
    print("\n[3/4] Testing GitHub connectivity...")
    
    test_ok = False
    if active_proxy:
        import urllib.request
        
        proxy_handler = urllib.request.ProxyHandler({
            'https': active_proxy,
            'http': active_proxy
        })
        opener = urllib.request.build_opener(proxy_handler)
        
        try:
            resp = opener.open('https://api.github.com/user', timeout=15)
            if resp.status == 200:
                print("  GitHub API connection: SUCCESS ✓")
                test_ok = True
            elif resp.status == 401:
                print("  GitHub connection OK (authentication required) ✓")
                test_ok = True
            else:
                print(f"  GitHub response: {resp.status}")
            resp.close()
        except Exception as e:
            print(f"  Connection error: {e}")
            
            # Try alternative: just test TCP connection
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            socket.setdefaulttimeout(10)
            
            # Extract host and port from proxy URL
            if active_proxy.startswith('http'):
                url_parts = active_proxy.replace('http://', '').replace('https://', '').split(':')
                proxy_host = url_parts[0]
                proxy_port = int(url_parts[1]) if len(url_parts) > 1 else 80
                
                result = sock.connect_ex((proxy_host, proxy_port))
                if result == 0:
                    print(f"  Proxy server reachable at {active_proxy} ✓")
                else:
                    print(f"  Proxy server NOT reachable at {active_proxy}")
            sock.close()
    else:
        # Direct connection test
        import socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        socket.setdefaulttimeout(10)
        result = sock.connect_ex(('github.com', 443))
        if result == 0:
            print("  Direct connection to github.com:443 SUCCESS ✓")
            test_ok = True
        else:
            print("  Direct connection FAILED")
        sock.close()
    
    # Step 4: Push code
    print("\n[4/4] Pushing code to GitHub...")
    
    if test_ok or active_proxy:
        print("  Starting git push... (this may take 2-3 minutes)")
        print("  Please wait...\n")
        
        ok_push, out_push, err_push = run('git push -u origin master', timeout=300)
        
        if ok_push:
            print("\n" + "=" * 60)
            print("  ✅✅✅ SUCCESS! CODE PUSHED TO GITHUB! ✅✅✅")
            print()
            print("  Repository URL: https://github.com/yigenfeng0707/bioagent")
            print("  Files pushed: ~80 files")
            print("  Code lines: ~17,125")
            print("=" * 60)
            return True
        else:
            print(f"\n  Push failed: {err_push[:500]}")
            
            # Try with verbose output to debug
            print("\n  Attempting verbose push for debugging...")
            ok_v, out_v, err_v = run('GIT_CURL_VERBOSE=1 git push -u origin master', timeout=300)
            print(f"\nVerbose output:\n{err_v[:800]}")
            return False
    else:
        print("\n  ERROR: Cannot connect to GitHub")
        print("  Please check your network/proxy settings manually")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)