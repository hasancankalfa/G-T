import cv2 as cv

cap = cv.VideoCapture("lab3.mp4")
fgbg = cv.createBackgroundSubtractorMOG2(history=250, varThreshold=20)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    fgmask = fgbg.apply(frame)
    background = fgbg.getBackgroundImage()
    cv.imshow("input", frame)
    cv.imshow("mask", fgmask)
    if background is not None:
        cv.imshow("background", background)
    k = cv.waitKey(10) & 0xff
    if k == 27:
        break

cap.release()
cv.destroyAllWindows()