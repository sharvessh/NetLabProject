# udp-video-server.py  -  LIVE video over UDP, to any number of viewers
#
# Real world: video calls and live streams send video over UDP because
# a late frame is useless. A lost frame is skipped - the video never stops.
#
# UDP characteristics shown:
#   - real time: frames are sent at the video's real speed, not as fast as possible
#   - no connection: the server just keeps a list of viewer addresses
#   - one frame = one datagram, so a frame must fit in about 65,000 bytes
#   - no delivery guarantee: lost frames are never re-sent
#
# Needs:  pip install opencv-python numpy

import socket
import struct
import time
import cv2

PORT = 54324
#SOURCE = "testudpvideo.mp4"    # a video file, or 0 for the webcam (truly live)
SOURCE  = 0
WIDTH = 480             # make frames smaller so each one fits in one datagram
QUALITY = 60            # JPEG quality, 1-100 (lower = smaller)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM,0)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # allow many copies
sock.bind(("", PORT))
sock.setblocking(False)         # do not wait for viewers; keep streaming

video = cv2.VideoCapture(SOURCE)
fps = video.get(cv2.CAP_PROP_FPS)
if fps <= 0 or fps > 60:
    fps = 30                    # webcams often do not report their speed

viewers = []                    # the "connections": just a list of addresses
frame_no = 0
print("Video server on port", PORT, "at", fps, "frames per second")

while True:
    start = time.time()

    # 1. Did a viewer join or leave? (check without waiting)
    try:
        msg, addr = sock.recvfrom(1024)
        if msg == b"JOIN" and addr not in viewers:
            viewers.append(addr)
            print("Viewer joined:", addr, "- now", len(viewers), "viewer(s)")
        elif msg == b"LEAVE" and addr in viewers:
            viewers.remove(addr)
            print("Viewer left:  ", addr, "- now", len(viewers), "viewer(s)")
    except (BlockingIOError, ConnectionError):
        pass                    # nothing arrived (or an ICMP error on Windows)

    # 2. Read the next frame. At the end of the file, start again (like a TV channel).
    ok, frame = video.read()
    if not ok:
        video.set(cv2.CAP_PROP_POS_FRAMES, 0)
        continue
    frame_no = frame_no + 1

    # 3. Shrink and compress the frame so it fits in ONE datagram
    height = int(frame.shape[0] * WIDTH / frame.shape[1])
    frame = cv2.resize(frame, (WIDTH, height))
    ok, jpeg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, QUALITY])
    packet = struct.pack("!I", frame_no) + jpeg.tobytes()   # 4-byte frame number + image

    # 4. Send the SAME frame to every viewer (one copy each)
    for viewer in viewers:
        try:
            sock.sendto(packet, viewer)
        except OSError as error:
            print("Frame", frame_no, "not sent to", viewer, ":", error)

    cv2.imshow("TRANSMITTING VIDEO", frame)
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

    # 5. Wait, so frames go out at the real speed of the video
    delay = 1 / fps - (time.time() - start)
    if delay > 0:
        time.sleep(delay)

video.release()
cv2.destroyAllWindows()
sock.close()
