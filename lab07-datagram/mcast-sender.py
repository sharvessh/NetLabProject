
# mcast-sender.py  -  a live time feed sent to a multicast group
#
# Real world: NTP can announce the time to a multicast group, and IPTV and
# stock-market price feeds work the same way: one sender, any number of
# receivers, and the sender never hears back from them.
#
# UDP characteristic shown: MULTICAST
#   - the sender sends ONE copy; the network delivers it to every member
#   - the sender does not know (or care) how many receivers there are
#   - receivers can join or leave at any time

import socket
import time

GROUP = '239.1.2.3'     # 239.x.x.x = multicast addresses for private use
PORT = 54323

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,0)
# TTL 1 = stay on this network segment, do not cross any router
sock.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 1)

print("Sending live time to group", GROUP, "port", PORT, "(Ctrl+C to stop)")

seq = 0
while True:
    seq = seq + 1
    now = time.strftime("%H:%M:%S")
    msg = str(seq) + " " + now              # e.g. "12 16:50:03"

    sock.sendto(msg.encode(), (GROUP, PORT))
    print("Sent #" + str(seq), now)

    time.sleep(8)
