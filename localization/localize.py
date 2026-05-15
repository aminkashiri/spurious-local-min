import cv2
import json
import numpy as np
from math import atan2, pi
from pathlib import Path

with open(str(Path(__file__).absolute().parent / "camera.json"), "r") as json_file:
    camera_data = json.load(json_file)
dist = np.array(camera_data["dist"])
mtx = np.array(camera_data["mtx"])
# Origin pose was solved from an 18 cm ArUco marker placed at the workspace origin.
origin_rvec = np.array(camera_data["origin_rvec"])
origin_R = cv2.Rodrigues(origin_rvec)[0]
origin_tvec = np.array(camera_data["origin_tvec"]).reshape(3, 1)

landmarks = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]])


def convert_coord(x, rvec, tvec):
    R = cv2.Rodrigues(rvec)[0]
    camera_frame_coord = R @ x.reshape(3, 1) + tvec
    return np.linalg.inv(origin_R) @ (camera_frame_coord - origin_tvec)


def localize_fast(frame):

    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    parameters = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(dictionary, parameters)
    (corners, ids, rejected) = detector.detectMarkers(frame)
    if len(corners) == 0:
        print("Did not found corners")
        exit()
    ids = list(map(lambda x: int(x), ids.flatten()))

    locations = []
    headings = []
    for i in range(len(ids)):
        aruco_marker_size = 0.057
        nada, rvec, tvec = cv2.solvePnP(
            landmarks * aruco_marker_size, corners[i], mtx, dist
        )

        x0 = convert_coord(landmarks[0], rvec, tvec)
        x1 = convert_coord(landmarks[3], rvec, tvec)
        v = (x0 - x1)[:2].flatten()
        theta = atan2(v[1], v[0]) / pi * 180
        if theta < 0:
            theta += 360

        locations.append(x0.flatten().tolist()[:2])
        headings.append(theta)

    return ids, locations, headings


def localize(frame):
    dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
    parameters = cv2.aruco.DetectorParameters()
    detector = cv2.aruco.ArucoDetector(dictionary, parameters)
    (corners, ids, rejected) = detector.detectMarkers(frame)

    if len(corners) == 0:
        print("Did not found corners")
        exit()

    locations = []

    for i in range(len(ids)):
        aruco_marker_size = 0.112
        nada, rvec, tvec = cv2.solvePnP(
            landmarks * aruco_marker_size, corners[i], mtx, dist
        )
        cv2.drawFrameAxes(frame, mtx, dist, rvec, tvec, 0.2)

        R = cv2.Rodrigues(rvec)[0]
        camera_frame_coord = R @ landmarks[0].reshape(3, 1) + tvec

        location = np.linalg.inv(origin_R) @ (camera_frame_coord - origin_tvec)
        locations.append(location)

    ids = ids.flatten()
    cv2.aruco.drawDetectedMarkers(frame, corners, ids)

    cv2.imshow("frame", frame)
    cv2.waitKey()


if __name__ == "__main__":
    vid = cv2.VideoCapture(0)

    vid.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    vid.set(cv2.CAP_PROP_FRAME_HEIGHT, 1200)

    while True:
        ret, frame = vid.read()

        cv2.imshow("frame", frame)

        key = cv2.waitKey()
        if key == ord("q"):
            cv2.destroyAllWindows()
            break
        if key == ord("c"):
            continue
        if key == ord("l"):
            print(localize_fast(frame))

    vid.release()
