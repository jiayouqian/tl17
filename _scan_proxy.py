import socket
ports = [7890, 7891, 1080, 8080, 8888, 10809, 10808, 20171, 20172, 7897]
for p in ports:
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
    try:
        s.connect(('127.0.0.1', p))
        print(f'port {p}: OPEN')
        s.close()
    except:
        pass
print('---scan done---')
