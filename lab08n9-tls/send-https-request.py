import socket,ssl,sys,pprint

print('Welcome to Simple HTTPS Client')
server_host = input('Enter server host: ').strip()
if server_host == '':
    print('No host entered')
    sys.exit(1)

try:
    server_port = int(input('Enter server port: ').strip())
except ValueError:
    print('Port must be a number')
    sys.exit(1)
if server_port < 1 or server_port > 65535:
    print('Port must be between 1 and 65535')
    sys.exit(1)

# Step 1 and 2: default security context with the trusted root CAs already loaded
# (checks the certificate and host name)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
context.load_default_certs()

# Step 3: create a TCP socket and connect to the server
try:
    sock = socket.create_connection((server_host, server_port), timeout=10)
except OSError as e:                    # name not found, connection refused, timeout, ...
    print('Cannot connect to', server_host, 'port', server_port, ':', e)
    sys.exit(1)

# Step 4 and 5: wrap the connected socket (the TLS handshake happens here)
try:
    sslsock = context.wrap_socket(sock, server_hostname=server_host)
except ssl.SSLCertVerificationError as e:  # expired, wrong host, unknown CA
    print('Certificate verification failed:', e.verify_message)
    sock.close()
    sys.exit(1)
except OSError as e:                    # not a TLS server, timeout, ...
    print('TLS handshake failed:', e)
    sock.close()
    sys.exit(1)

print('Simple HTTPS Client: ', sslsock.getsockname())
print('Connected to: ', sslsock.getpeername())
print('TLS version used: ', sslsock.version())
print('Cipher suite used: ', sslsock.cipher())
print('Certificate used by the server:')
pprint.pprint(sslsock.getpeercert())

# HTTP rule: the Host header must include the port when it is not the default 443
host_header = server_host
if server_port != 443:
    host_header = server_host + ':' + str(server_port)

# Step 6: data transfer via the TLS socket (data is encrypted for you)
try:
    print('Requesting to the web content:')
    request = ('GET / HTTP/1.1\r\n' +
               'Host: ' + host_header + '\r\n' +
               'Connection: close\r\n' +
               '\r\n')
    sslsock.sendall(request.encode('utf-8'))

    # receive until the server closes the connection (recv returns empty bytes)
    response = b''
    while True:
        chunk = sslsock.recv(4096)
        if not chunk:
            break
        response += chunk
    print(response.decode('utf-8', errors='replace'))
except OSError as e:                    # timeout, connection reset, ...
    print('Problem while talking to the server:', e)
finally:
    # Step 7: close the TLS socket
    sslsock.close()
