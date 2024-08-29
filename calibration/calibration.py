import numpy as np
import cv2 as cv
import glob

criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 30, 0.001)

chessboard_x = 8
chessboard_y = 6

landmarks = np.zeros((chessboard_x * chessboard_y, 3), np.float32)
landmarks[:, :2] = np.mgrid[0:chessboard_x, 0:chessboard_y].T.reshape(-1, 2) * 0.025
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
            accurate_corners = cv.cornerSubPix(gray, corners, (3, 3), (-1, -1), criteria)
            # accurate_corners = corners
            projected_points.append(accurate_corners)
            # cv.drawChessboardCorners(
            #     img, (chessboard_x, chessboard_y), accurate_corners, ret
            # )
            # cv.imshow("window", img)
            # cv.waitKey()

        else:
            print("Couldn't find corners, skip")

    _, K, dist, rvecs, tvecs = cv.calibrateCamera(
        all_landmarks, projected_points, gray.shape[::-1], None, None
    )
    print("Calibration result, K: ", K)
    print("Calibration result, dist: ", dist)
    # print("Calibration result, rvecs: ", rvecs)
    # print("Calibration result, tvecs: ", tvecs)

    mean_error = 0
    all_errors = []
    for i in range(len(projected_points)):
        imgpoints2, _ = cv.projectPoints(landmarks, rvecs[i], tvecs[i], K, dist)
        error = cv.norm(projected_points[i], imgpoints2, cv.NORM_L2)/len(imgpoints2)
        mean_error += error
        all_errors.append(error)
    
    print( "total error: {}".format(mean_error/len(projected_points)) )

    cv.destroyAllWindows()


# if __name__ == "__main__":
#     img = cv.imread("chessboard2.png")
#     calibrate(img)