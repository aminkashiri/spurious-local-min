import cv2
from calibration import calibrate

# define a video capture object
# Use 4 for capturing USB C camera (Better one) / Use 1 for webcam
vid = cv2.VideoCapture(4)
# vid = cv2.VideoCapture(4)

# width = vid.get(cv2.CAP_PROP_FRAME_WIDTH)
# height = vid.get(cv2.CAP_PROP_FRAME_HEIGHT)
width = vid.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
height = vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 1200)

# # Read the frame rate
fps = vid.get(cv2.CAP_PROP_FPS)
print(width, height, fps)

frames = []

i = 0
while True:
    ret, frame = vid.read()

    # Display the resulting frame
    # cv2.imshow("frame", frame)

    print("Showing img", frame.shape)
    cv2.imshow("frame", frame)

    # the 'q' button is set as the quitting button
    key = cv2.waitKey()
    if key == ord("q"):
        cv2.destroyAllWindows()
        break
    if key == ord("c"):
        continue
    if key == ord("s"):
        print("Saved image")
        frames.append(frame)
        cv2.imwrite(f"./saved_chessboard/img{i}.png", frame)
        # print(frame.shape)
        # print(frame[100:110,100:110,0])
        # cv2.imshow("frame", frame[100:300,100:300])
        # key = cv2.waitKey()
        # frame = cv2.imread(f"./saved_chessboard/img{i}T.png")

        # print(frame.shape)
        # print(frame[100:110,100:110,0])
        # cv2.imshow("frame", frame[100:300,100:300])
        # key = cv2.waitKey()
        # exit()
        i += 1

calibrate(frames)

vid.release()
