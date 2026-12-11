# Sending Messages with Datagram Socket (Lab)

Python 3. Only the video programs need extra packages: `pip install opencv-python numpy`.

Each pair shows a real UDP characteristic, the way UDP is used in real systems.

| Programs | Port | Real-world use | UDP characteristic shown |
|---|---|---|---|
| udp-server-hello.py, udp-client-hello.py | 54321 | DNS lookups, NTP time requests | No connection; no delivery guarantee, so the client times out and retries |
| bcast-service.py, bcast-discover.py | 54322 | DHCP, finding printers / smart TVs / LAN games | Broadcast: one datagram reaches every host on the LAN |
| mcast-sender.py, mcast-receiver.py | 54323, group 239.1.2.3 | NTP multicast, IPTV, stock price feeds | Multicast: one sender, any number of receivers, join at any time |
| udp-video-server.py, udp-video-client.py | 54324 | Video calls, live streaming | Real time: lost frames are skipped, never re-sent; one frame = one datagram |

Start the server (or service, sender) first, unless the task says otherwise.

## 1. Hello

```
python3 udp-server-hello.py
python3 udp-client-hello.py
```

Try this:
- Run the client while the server is NOT running. There is no "connection refused"
  as in TCP: the client waits 2 seconds, tries 3 times, then gives up.
- Run the Hello TCP and UDP server using the same port number 54321 
## 2. Broadcast discovery

```
python3 bcast-service.py        # run 2 or more copies, on one PC or several PCs
python3 bcast-discover.py
```

Try this:
- Run two copies of bcast-service.py. bcast-discover.py sends ONE datagram and gets TWO replies.
- Comment out the SO_BROADCAST line in bcast-discover.py: sendto() fails with "Permission denied".
- Put a service on a PC in another network (behind a router): it is not found.
  Routers do not forward broadcasts.

## 3. Multicast live feed

```
python3 mcast-receiver.py       # run 2 or more copies
python3 mcast-sender.py
python3 mcast-receiver.py       # start another one a few seconds later
```

Try this:
- The late receiver joins in the middle ("Joined the live feed at #5"). Earlier messages are gone.
- The sender prints the same thing whether there are 0, 1 or 10 receivers. It never hears from them.
- While a receiver runs, check the group membership: `ip maddr` or `netstat -g`.

## 4. Live video

Put a video file named `testudpvideo.mp4` in the same folder, or set `SOURCE = 0` for the webcam.

```
python3 udp-video-server.py
python3 udp-video-client.py     # run 2 or more copies; press q to leave
```

Try this:
- Start a viewer late: it shows the CURRENT frame, not the start of the video.
- Start the viewer before the server: it keeps asking to join until the server is up.