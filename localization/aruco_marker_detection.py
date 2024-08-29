import json
import cv2
import numpy as np

with open("camera.json", "r") as json_file:
	camera_data = json.load(json_file)
dist = np.array(camera_data["dist"])
mtx = np.array(camera_data["mtx"])
print(dist)
print(mtx)

landmarks = np.zeros((2 * 2, 3), np.float32)
landmarks[:, :2] = np.mgrid[0:2, 0:2].T.reshape(-1, 2) * 0.01

def localize(frame):
	h, w = frame.shape[:2]
	print(frame.shape)
	newcameramtx, roi = cv2.getOptimalNewCameraMatrix(mtx, dist, (w, h), 1, (w, h))
	mapx, mapy = cv2.initUndistortRectifyMap(
		mtx, dist, None, newcameramtx, (w, h), cv2.CV_32FC1
	)
	print("ROI:", roi)
	x, y, w, h = roi
	undistorted = cv2.remap(frame, mapx, mapy, cv2.INTER_LINEAR)
	undistorted = undistorted[y:y+h, x:x+w]

	gray = cv2.cvtColor(undistorted, cv2.COLOR_BGR2GRAY)

	dictionary = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)
	parameters = cv2.aruco.DetectorParameters()
	detector = cv2.aruco.ArucoDetector(dictionary, parameters)
	(corners, ids, rejected) = detector.detectMarkers(gray)

	# drawaxes = True
	# if len(corners) == 0:
	# 	print("Did not found corners")
	# 	exit()

	# if drawaxes:
	# 	for i in range(len(ids)):
	# 		# rvec, tvec, markerPoints = cv2.aruco.estimatePoseSingleMarkers(
	# 		# 	corners[i], 0.02, mtx, dist
	# 		# )
	# 		# cv2.drawFrameAxes(frame, mtx, dist, rvec, tvec, 0.02)
	# 		for corner in range(4):
	# 			print(corners[i][0][corner])
	# 			cv2.circle(undistorted, (int(corners[i][0][corner][0]),int(corners[i][0][corner][1])), 3, (0,0,255), -1)

	# 		nada, R, t = cv2.solvePnP(landmarks, corners[i], mtx, dist, False, cv2.SOLVEPNP_IPPE_SQUARE)
	# 		# print(nada, R, t)
	# 		print(np.linalg.norm(R))
	# 		# rvecs.append(R)
	# 		# tvecs.append(t)
	# 		# trash.append(nada)

	# ids = ids.flatten()
	# cv2.aruco.drawDetectedMarkers(frame, corners, ids)

	cv2.imshow("Undistorted", undistorted)
	key = cv2.waitKey()

	# if key == ord("q"):
	#     break
