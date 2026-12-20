import cv2 as cv
import numpy as np

cap = cv.VideoCapture("vtest.mp4")
fgbg = cv.createBackgroundSubtractorMOG2(history=500, varThreshold=100)

def process(image):
    mask = fgbg.apply(image)
    line = cv.getStructuringElement(cv.MORPH_RECT, (1, 5), (-1, -1))
    mask = cv.morphologyEx(mask, cv.MORPH_OPEN, line)
    cv.imshow("Mask", mask)
    contours, hierarchy = cv.findContours(mask,
                                          cv.RETR_EXTERNAL,
                                          cv.CHAIN_APPROX_SIMPLE)
    for c in range(len(contours)):
        area = cv.contourArea(contours[c])
        if area < 150:
            continue
        rect = cv.minAreaRect(contours[c])
        cv.ellipse(image, rect, (0, 255, 0), 2, 8)
        center = (np.int32(rect[0][0]), np.int32(rect[0][1]))
        cv.circle(image, center, 2, (255, 0, 0), 2, 8, 0)
    return image

while True:
    ret, frame = cap.read()
    if ret is False:
        break
    cv.imshow("Giris", frame)
    result = process(frame.copy())
    cv.imshow("Sonuc", result)
    key = cv.waitKey(20) & 0xFF
    if key == 27:
        break

cap.release()
cv.destroyAllWindows()