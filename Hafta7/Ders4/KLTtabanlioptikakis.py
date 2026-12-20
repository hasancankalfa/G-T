import cv2 as cv
import numpy as np

cap = cv.VideoCapture("vtest.mp4")
ret, frame1 = cap.read()
prvs = cv.cvtColor(frame1, cv.COLOR_BGR2GRAY)
hsv = np.zeros_like(frame1)
hsv[..., 1] = 255

def dense_opt_flow(hsv, prvs):
    while True:
        ret, frame2 = cap.read()
        if not ret:
            break
        nextt = cv.cvtColor(frame2, cv.COLOR_BGR2GRAY)
        flow = cv.calcOpticalFlowFarneback(prvs, nextt, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        mag, ang = cv.cartToPolar(flow[..., 0], flow[..., 1])
        hsv[..., 0] = ang * 180 / np.pi / 2
        hsv[..., 2] = cv.normalize(mag, None, 0, 255, cv.NORM_MINMAX)
        bgr = cv.cvtColor(hsv, cv.COLOR_HSV2BGR)
        cv.imshow("Optik Akis", bgr)
        cv.imshow("Orijinal Video", frame2)
        k = cv.waitKey(30) & 0xFF
        if k == 27:
            break
        prvs = nextt

dense_opt_flow(hsv, prvs)
cap.release()
cv.destroyAllWindows()