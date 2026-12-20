import cv2 as cv
import numpy as np

src = cv.imread("m1.jpg")
background = cv.imread("flower.png")

if src is None:
    raise FileNotFoundError("m1.jpg bulunamadi")
if background is None:
    raise FileNotFoundError("flower.png bulunamadi")

src = cv.resize(src, (0, 0), fx=0.5, fy=0.5)
r = cv.selectROI("input", src, False)
cv.destroyWindow("input")

if r[2] == 0 or r[3] == 0:
    raise ValueError("Gecerli bir alan secilmedi")

img = src.copy()
rect = (int(r[0]), int(r[1]), int(r[2]), int(r[3]))
cv.rectangle(img, (rect[0], rect[1]), (rect[0]+rect[2], rect[1]+rect[3]), (255, 0, 0), 2)

mask = np.zeros(src.shape[:2], dtype=np.uint8)
bgdmodel = np.zeros((1, 65), np.float64)
fgdmodel = np.zeros((1, 65), np.float64)
cv.grabCut(src, mask, rect, bgdmodel, fgdmodel, 5, cv.GC_INIT_WITH_RECT)

mask2 = np.where((mask == 1) | (mask == 3), 255, 0).astype("uint8")
h, w, ch = src.shape
background = cv.resize(background, (w, h))

se = cv.getStructuringElement(cv.MORPH_RECT, (3, 3))
mask2 = cv.dilate(mask2, se)
mask2 = cv.GaussianBlur(mask2, (5, 5), 0)
background = cv.GaussianBlur(background, (0, 0), 15)

mask2 = mask2 / 255.0
a = mask2[:, :, None]
result = a * src.astype(np.float32) + (1 - a) * background.astype(np.float32)
result = np.uint8(np.clip(result, 0, 255))

cv.imshow("Orijinal Goruntu", src)
cv.imshow("Secilen Alan", img)
cv.imshow("GrabCut Maskesi", np.uint8(mask2 * 255))
cv.imshow("Yeni Arka Plan", background)
cv.imshow("Sonuc", result)

cv.imwrite("grabcut_sonuc.png", result)
cv.waitKey(0)
cv.destroyAllWindows()