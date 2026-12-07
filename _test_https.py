import http.client, ssl
ctx = ssl.create_default_context()
conn = http.client.HTTPSConnection('github.com', 443, timeout=15, context=ctx)
try:
    conn.request('GET', '/')
    r = conn.getresponse()
    print(f'HTTPS OK: {r.status} {r.reason}')
except Exception as e:
    print(f'HTTPS FAIL: {e}')
finally:
    conn.close()
