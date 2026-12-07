import socket
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.settimeout(10)
try:
    s.connect(('57.155.223.240', 443))
    print('TCP CONNECT OK to 57.155.223.240:443')
    s.close()
except Exception as e:
    print('TCP CONNECT FAIL:', e)
