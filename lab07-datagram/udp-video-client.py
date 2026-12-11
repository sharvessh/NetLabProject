
# udp-video-client.py  -  watch the live video
#
# Start it at any time: you see what is being sent NOW, not the start of the video.
# The frame numbers show how many frames were lost on the way.
# Press q to leave.
#
# Needs:  pip install opencv-python numpy

import socket
import struct
import time
import cv2
import numpy

#SERVER = ("192.168.72.130", 54324)
SERVER = ('127.0.0.1', 54324)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,0)
sock.settimeout(2)
sock.sendto(b"JOIN", SERVER)        # tell the server where to send the video
print("Asked", SERVER, "for the video")

expected = 0        # the frame number we expect next
lost = 0
count = 0           # frames received in the current second
fps = 0
second_start = time.time()

while True:
    # 1. Receive one datagram = one whole frame
    try:
        packet, server = sock.recvfrom(65536)
    except (socket.timeout, ConnectionError):
        print("No video for 2 seconds - asking to join again")
        sock.sendto(b"JOIN", SERVER)
        continue

    # 2. Split it: 4-byte frame number, then the JPEG image
    frame_no = struct.unpack("!I", packet[0:4])[0]
    jpeg = packet[4:]

    # 3. Use the frame numbers to see what was lost
    if expected == 0:
        print("Joined the live video at frame", frame_no)
    elif frame_no > expected:
        lost = lost + (frame_no - expected)
    expected = frame_no + 1

    # 4. Count frames per second
    count = count + 1
    if time.time() - second_start >= 1:
        fps = count
        count = 0
        second_start = time.time()

    # 5. Decode and show the frame
    frame = cv2.imdecode(numpy.frombuffer(jpeg, numpy.uint8), cv2.IMREAD_COLOR)
    text = "Frame " + str(frame_no) + "  FPS " + str(fps) + "  Lost " + str(lost)
    cv2.putText(frame, text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
    cv2.imshow("RECEIVING VIDEO", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        sock.sendto(b"LEAVE", SERVER)   # UDP has no "close": we must say goodbye
        break

cv2.destroyAllWindows()
sock.close()
