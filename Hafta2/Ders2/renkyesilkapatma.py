import cv2 as cv
src = cv.imread("opencv.png")
cv.imshow("Orijinal Goruntu", src)

mv = cv.split(src)

mv[1][:, :] = 0
dst2 = cv.merge(mv)
cv.imshow("Yesil Kanal Kapatildi", dst2)

cv.waitKey(0)
cv.destroyAllWindows()