import cv2
from aruco_marker_detection import localize

# define a video capture object
# Use 4 for capturing USB C camera (Better one) / Use 1 for webcam
vid = cv2.VideoCapture(4)
# vid = cv2.VideoCapture(4)

width = vid.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
height = vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 1200)

# # Read the frame rate
fps = vid.get(cv2.CAP_PROP_FPS)
# print(width, height, fps)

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
    if key == ord("l"):
        localize(frame)


vid.release()
