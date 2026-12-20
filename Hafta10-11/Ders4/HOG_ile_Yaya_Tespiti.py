import cv2 as cv

src = cv.imread("images.jpg")
if src is None:
    raise FileNotFoundError("images.jpg dosyası bulunamadı")
original = src.copy()
hog = cv.HOGDescriptor()
hog.setSVMDetector(cv.HOGDescriptor_getDefaultPeopleDetector())
rects, weights = hog.detectMultiScale(src,
                                      winStride=(2, 2),
                                      padding=(8, 8),
                                      scale=1.25)
for (x, y, w, h) in rects:
    cv.rectangle(src, (x, y), (x + w, y + h), (0, 255, 0), 2)
print("Tespit edilen yaya sayisi:", len(rects))

cv.imshow("Orijinal Goruntu", original)
cv.imshow("HOG Ile Yaya Tespiti", src)
cv.waitKey(0)
cv.destroyAllWindows()