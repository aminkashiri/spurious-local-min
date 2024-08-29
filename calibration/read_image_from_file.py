import cv2
from glob import glob
from calibration import calibrate


frames = []

max_img = 15
for i, f in enumerate(glob("./saved_chessboard/*.png")):
    print("f: ", f)
    frame = cv2.imread(f)
    frames.append(frame)
    # if i > max_img:
    #     break

# calibrate(frames[:2])
# calibrate(frames[:7])
calibrate(frames)
