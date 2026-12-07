import socket
for host in ['github.com', 'api.github.com', 'codeload.github.com']:
    try:
        ips = socket.getaddrinfo(host, 443)
        unique = set(ip[4][0] for ip in ips)
        print(f'{host}: {sorted(unique)}')
    except Exception as e:
        print(f'{host}: ERR {e}')
