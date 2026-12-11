
# bcast-service.py  -  a service that answers "who is there?" broadcasts
#
# Real world: this is how DHCP finds a DHCP server, and how printers,
# smart TVs and LAN games are found, when you do not know their IP address.
#
# UDP characteristic shown: BROADCAST (one packet reaches every host on the LAN).
# You can run several copies, on one PC or on many PCs.

import socket
import os

#HOST = ''
HOST = str(socket.INADDR_ANY)
#HOST = '0.0.0.0'

PORT = 54322
MY_NAME = socket.gethostname() + " (PID " + str(os.getpid()) + ")"

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,0)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # allow many copies
sock.bind((HOST, PORT))       # must be "" (all interfaces) to receive broadcasts

print("Service", MY_NAME, "waiting for discovery on port", PORT)

while True:
    msg, sender = sock.recvfrom(1024)

    if msg == b"DISCOVER":
        print("Discovery request from", sender)
        reply = "HERE: " + MY_NAME
        sock.sendto(reply.encode(), sender)     # reply only to the asker
