import cv2 as cv
import numpy as np

def template_demo():
    src = cv.imread("opencv.png")
    tpl = cv.imread("test01.jpeg")
    if src is None or tpl is None:
        raise FileNotFoundError("openncv.png veya test01.jpeg bulunamadı")
    if tpl.shape[0] > src.shape[0] or tpl.shape[1] > src.shape[1]:
        raise ValueError("Sablon ana görüntüden büyük olamaz")
    cv.imshow("input", src)
    cv.imshow("tpl", tpl)
    th, tw = tpl.shape[:2]
    result = cv.matchTemplate(src, tpl, method=cv.TM_CCORR_NORMED)
    cv.imshow("result", result)
    t = 0.98
    loc = np.where(result > t)
    for pt in zip(*loc[::-1]):
        cv.rectangle(src, pt, (pt[0] + tw, pt[1] + th), (255, 0, 0), 1, 8, 0)
    cv.imshow("ilk_demo", src)
    cv.waitKey(0)
    cv.destroyAllWindows()

template_demo()