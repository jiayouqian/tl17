import urllib.request
# Check if urllib is using a proxy
handler = urllib.request.getproxies()
print('urllib proxies:', handler)
