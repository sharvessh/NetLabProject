# mcast-receiver.py  -  join the multicast group and receive the live feed
#
# Start it at any time: it joins in the middle of the stream.
# Earlier messages are gone forever - this is LIVE data, not a download.
# The sequence numbers show if any message was lost.

import socket
import struct

GROUP = '239.1.2.3'
PORT = 54323
MY_IP = '0.0.0.0'
#MY_IP = '192.168.72.1'

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,0)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # many receivers per PC
sock.bind((MY_IP, PORT))

# Join the group: "deliver datagrams for 239.1.2.3 to me, on any interface"
mreq = struct.pack("4s4s",
                   socket.inet_pton(socket.AF_INET,GROUP),
                   socket.inet_pton(socket.AF_INET,MY_IP))

sock.setsockopt(socket.IPPROTO_IP, socket.IP_ADD_MEMBERSHIP, mreq)

print('Joined group', GROUP, 'port', PORT)

expected = 0        # the sequence number we expect next
lost = 0

while True:
    msg, sender = sock.recvfrom(1024)
    seq_text, now = msg.decode().split(" ")
    seq = int(seq_text)

    if expected == 0:
        print("Joined the live feed at #" + str(seq), "- earlier messages are gone")
    elif seq > expected:
        lost = lost + (seq - expected)
        print("   LOST", seq - expected, "message(s)!")
    elif seq < expected:
        print("   late message, or the sender restarted")

    expected = seq + 1
    print("#" + str(seq), "time", now, "from", sender[0], "  total lost:", lost)
