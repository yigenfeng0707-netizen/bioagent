import subprocess
import re
import os
import socket

print('=' * 60)
print('  [AUTO-PROXY DETECTION] System Proxy Scanner')
print('=' * 60)

# Step 1: Check Windows registry for proxy settings
print('\n[1/3] Checking Windows Registry...')
try:
    result = subprocess.run(
        ['reg', 'query', r'HKCU\Software\Microsoft\Windows\CurrentVersion\Internet Settings', '/v', 'ProxyServer'],
        capture_output=True, text=True, timeout=5
    )
    if result.returncode == 0 and 'ProxyServer' in result.stdout:
        match = re.search(r'REG_SZ\s+(.+)', result.stdout)
        if match:
            proxy_server = match.group(1).strip()
            print(f'  [FOUND] System Proxy: {proxy_server}')
            
            # Parse proxy server format
            if '=' in proxy_server:
                parts = proxy_server.split(';')
                for part in parts:
                    if '=' in part:
                        proto, addr = part.split('=', 1)
                        print(f'    - {proto}: {addr}')
                        if 'http' in proto.lower():
                            main_proxy = addr
                            break
                else:
                    main_proxy = parts[0].split('=')[1] if '=' in parts[0] else parts[0]
            else:
                main_proxy = proxy_server
            
            print(f'  [RESULT] Main Proxy: {main_proxy}')
    else:
        print('  [INFO] No system proxy found in registry')
        main_proxy = None
except Exception as e:
    print(f'  [ERROR] {e}')
    main_proxy = None

# Step 2: Check environment variables
print('\n[2/3] Checking Environment Variables...')
env_proxies = {}
for var in ['HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'all_proxy']:
    val = os.environ.get(var)
    if val:
        env_proxies[var] = val
        print(f'  [FOUND] {var}={val}')

if env_proxies:
    main_env_proxy = env_proxies.get('HTTPS_PROXY') or env_proxies.get('HTTP_PROXY') or list(env_proxies.values())[0]
    print(f'  [RESULT] Env Proxy: {main_env_proxy}')
else:
    print('  [INFO] No proxy environment variables found')
    main_env_proxy = None

# Step 3: Try common proxy ports on localhost
print('\n[3/3] Scanning Common Local Proxy Ports...')
common_ports = [7890, 7897, 1080, 8080, 8118, 10809, 10810]
working_port = None

for port in common_ports:
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('127.0.0.1', port))
        if result == 0:
            print(f'  [OPEN] Port {port} is listening')
            working_port = port
        sock.close()
    except Exception as e:
        pass

if working_port:
    print(f'  [RESULT] Detected active proxy port: {working_port}')
else:
    print('  [INFO] No local proxy ports detected')

# Final decision
print('\n' + '=' * 60)
print('  [FINAL DECISION]')
print('=' * 60)

final_proxy = main_proxy or main_env_proxy or (f'127.0.0.1:{working_port}' if working_port else None)

if final_proxy:
    if not final_proxy.startswith('http'):
        final_proxy = f'http://{final_proxy}'
    
    print(f'\n  [SUCCESS] Using Proxy: {final_proxy}')
    print(f'\n  [COMMAND] Git Configuration:')
    print(f'    git config --global http.proxy {final_proxy}')
    print(f'    git config --global https.proxy {final_proxy}')
    
    with open('_proxy_config.txt', 'w') as f:
        f.write(final_proxy)
    
    print(f'\n  [SAVED] Proxy configuration saved to _proxy_config.txt')
else:
    print('\n  [WARNING] No proxy detected!')
    print('  Will attempt direct connection...')
    with open('_proxy_config.txt', 'w') as f:
        f.write('')
