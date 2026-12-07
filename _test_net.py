import urllib.request, socket
socket.setdefaulttimeout(10)
try:
    r = urllib.request.urlopen('https://github.com')
    print('STATUS:', r.status)
except Exception as e:
    print('ERR:', e)
