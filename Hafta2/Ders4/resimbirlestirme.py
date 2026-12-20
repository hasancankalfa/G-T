import cv2 as cv
import numpy as np

img1 = cv.imread("images2.png")
img2 = cv.imread("images.png")

img2 = cv.resize(img2, (img1.shape[1], img1.shape[0]))

cv.imshow("Images", img1)
cv.imshow("Images2", img2)

horizontal = np.hstack((img1, img2))
cv.imshow("Birlestirilmis Goruntu", horizontal)

cv.waitKey(0)
cv.destroyAllWindows()