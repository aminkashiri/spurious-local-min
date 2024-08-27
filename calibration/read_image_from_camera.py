import cv2
from calibration import calibrate

# define a video capture object
# Use 4 for capturing USB C camera (Better one) / Use 1 for webcam
vid = cv2.VideoCapture(0)
# vid = cv2.VideoCapture(4)

frames = []

while True:
    # Capture the video frame by frame
    ret, frame = vid.read()


    # Display the resulting frame
    # cv2.imshow("frame", frame)

    # Display the resulting frame
    print("Showing img")
    cv2.imshow("frame", frame)
    # cv2.waitKey()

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
    # exit()

calibrate(frames)

vid.release()
