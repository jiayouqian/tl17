import winreg
# Check Windows proxy settings
try:
    key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Internet Settings')
    proxy = winreg.QueryValueEx(key, 'ProxyEnable')[0]
    proxy_server = winreg.QueryValueEx(key, 'ProxyServer')[0] if winreg.QueryValueEx(key, 'ProxyServer')[0] else ''
    proxy_override = winreg.QueryValueEx(key, 'ProxyOverride')[0] if winreg.QueryValueEx(key, 'ProxyOverride')[0] else ''
    print(f'ProxyEnable: {proxy}')
    print(f'ProxyServer: {proxy_server}')
    print(f'ProxyOverride: {proxy_override}')
    key.Close()
except Exception as e:
    print(f'ERR: {e}')
