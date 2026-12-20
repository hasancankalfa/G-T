import cv2 as cv
import numpy as np

def canny_demo(image):
    gray = cv.cvtColor(image, cv.COLOR_BGR2GRAY)
    edges = cv.Canny(gray, 50, 150, apertureSize=3)
    return edges

src = cv.imread("images.png")

if src is None:
    print("Goruntu okunamadi")
    exit()

cv.namedWindow("input", cv.WINDOW_AUTOSIZE)
cv.imshow("input", src)
cv.waitKey(1)

binary = canny_demo(src)
cv.imshow("binary", binary)
cv.waitKey(1)

linesP = cv.HoughLinesP(binary, 1, np.pi / 180, 55, None, 50, 10)

if linesP is not None:
    for i in range(0, len(linesP)):
        x1, y1, x2, y2 = linesP[i].flatten()
        cv.line(src, (x1, y1), (x2, y2), (255, 0, 0), 1, cv.LINE_AA)

cv.imshow("Hough line demo", src)
cv.waitKey(0)
cv.destroyAllWindows()
