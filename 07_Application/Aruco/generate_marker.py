import cv2

dictionary = cv2.aruco.getPredefinedDictionary(
    cv2.aruco.DICT_4X4_50
)

if hasattr(cv2.aruco, 'generateImageMarker'):
    marker = cv2.aruco.generateImageMarker(dictionary, 0, 600)
else:
    marker = cv2.aruco.drawMarker(dictionary, 0, 600)

marker = cv2.copyMakeBorder(
    marker, 100, 100, 100, 100,
    cv2.BORDER_CONSTANT, value=255
)

cv2.imwrite('aruco_id_0.png', marker)
