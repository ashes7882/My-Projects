"""The painting over the fireplace in the Early Bird: puts a picture into the frame of the finished room. python tavern_picture.py picture.png
The frame hangs at an angle, so the picture is laid into its four corners, painted a little coarser, and lit like the wall around it.
"""
import sys, os, numpy as np, cv2
ROOM = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../art3d/room/tav-room.webp'); from PIL import Image
a = np.array(Image.open(ROOM).convert('RGB')).astype(np.float32); p = np.array(Image.open(sys.argv[1]).convert('RGB')).astype(np.uint8); h, w = p.shape[:2]
Q = np.float32([(818 + x / 2, 356 + y / 2) for x, y in ((289, 235), (697, 238), (697, 551), (289, 541))]) # the inside of the frame
p = cv2.bilateralFilter(p, 9, 40, 7); p = cv2.edgePreservingFilter(p, flags=1, sigma_s=8, sigma_r=0.25).astype(np.float32); p = np.clip((p / 255) ** 0.92 * 255 * np.float32((1.04, 0.90, 0.74)), 0, 255)
S = 4; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32((Q - (900, 440)) * S)); b = cv2.warpPerspective(p, M, (320 * S, 220 * S), flags=cv2.INTER_AREA); m = np.zeros((220 * S, 320 * S), np.uint8); cv2.fillConvexPoly(m, np.round((Q - (900, 440)) * S).astype(np.int32), 255, cv2.LINE_AA); cv2.polylines(b, [np.round((Q - (900, 440)) * S).astype(np.int32)], True, (24, 14, 18), 9, cv2.LINE_AA)
b = cv2.resize(b, (320, 220), interpolation=cv2.INTER_AREA); m = cv2.resize(m, (320, 220), interpolation=cv2.INTER_AREA)[..., None] / 255.; y, x = np.mgrid[:220, :320]; light = np.clip(0.80 + 0.30 * y / 220, 0, 1.1)[..., None]
a[440:660, 900:1220] = a[440:660, 900:1220] * (1 - m) + np.clip(b * light, 0, 255) * m; Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(ROOM, quality=90, method=6); print('hung')
