
# bcast-discover.py  -  find every service on the LAN without knowing any IP
#
# It sends ONE broadcast datagram, then collects all the replies.
# The replies tell us the IP address of each service.
#
# UDP characteristic shown: BROADCAST
#   - one sendto() reaches every host on the network segment
#   - only UDP can do this (TCP is always one-to-one)
#   - routers do NOT forward broadcasts, so it stays inside your LAN

import socket
PORT = 54322
#BROADCAST_ADDR = '255.255.255.255'
BROADCAST_ADDR = '<broadcast>'
#BROADCAST_ADDR = str(socket.INADDR_BROADCAST)
#BROADCAST_ADDR = '192.168.72.255'

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,0)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)  # needed to broadcast
sock.settimeout(2)

sock.sendto(b"DISCOVER", (BROADCAST_ADDR, PORT))
print("Sent ONE broadcast datagram. Collecting replies for 2 seconds...")
found = []
while True:
    try:
        msg, addr = sock.recvfrom(1024)
    except socket.timeout:
        break                               # no more replies
    found.append(addr)
    print("Found", addr[0], "port", addr[1], "-", msg.decode())

print(len(found), "service(s) found")
sock.close()

