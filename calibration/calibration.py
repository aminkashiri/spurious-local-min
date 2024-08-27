import numpy as np
import cv2 as cv
import glob

criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)

chessboard_x = 8
chessboard_y = 6

landmarks = np.zeros((chessboard_x * chessboard_y, 3), np.float32)
landmarks[:, :2] = np.mgrid[0:chessboard_x, 0:chessboard_y].T.reshape(-1, 2) * 0.01
# print(landmarks)

all_landmarks = []  # 3d point in real world space
projected_points = []  # 2d points in image plane.


def calibrate(frames):
    # fname = ""
    # img = cv.imread(fname)
    # cv.imshow('img', img)
    # cv.waitKey(0)

    for img in frames:
        gray = cv.cvtColor(img, cv.COLOR_BGR2GRAY)
        ret, corners = cv.findChessboardCorners(gray, (chessboard_x, chessboard_y), None)
        print("corners: ", not corners is None)
        # print("corners: ", corners)

        # If I could find chess board pattern
        if ret == True:
            all_landmarks.append(landmarks)
            # accurate_corners = cv.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
            accurate_corners = corners
            projected_points.append(accurate_corners)
            # cv.namedWindow("window", cv.WINDOW_FULLSCREEN)
            cv.drawChessboardCorners(
                img, (chessboard_x, chessboard_y), accurate_corners, ret
            )
            # # cv.setWindowProperty("window",cv.WND_PROP_FULLSCREEN,cv.WINDOW_FULLSCREEN)
            # # print(img.shape)
            # # img=cv.resize(img, (1440, 1920))
            cv.imshow("window", img)
            cv.waitKey()

        else:
            print("Couldn't find corners, skip")

    _, K, dist, rvecs, tvecs = cv.calibrateCamera(
        all_landmarks, projected_points, gray.shape[::-1], None, None
    )
    print("Calibration result, K: ", K)
    print("Calibration result, dist: ", dist)
    print("Calibration result, rvecs: ", rvecs)
    print("Calibration result, tvecs: ", tvecs)

    cv.destroyAllWindows()


# if __name__ == "__main__":
#     img = cv.imread("chessboard2.png")
#     calibrate(img)