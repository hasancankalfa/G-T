import cv2 as cv
import numpy as np

def add_salt_pepper_noise(image):
    h, w = image.shape[:2]
    nums = 10000
    rows = np.random.randint(0, h, nums, dtype=np.int32)
    cols = np.random.randint(0, w, nums, dtype=np.int32)
    for i in range(nums):
        if i % 2 == 1:
            image[rows[i], cols[i]] = (0, 0, 255)
        else:
            image[rows[i], cols[i]] = (255, 0, 0)
    return image

src = cv.imread("resim.jpg")
if src is None:
    raise FileNotFoundError("resim.jpg dosyasi bulunamadi!")
h, w = src.shape[:2]
copy = np.copy(src)
copy = add_salt_pepper_noise(copy)

result = np.zeros([h, w * 2, 3], dtype=src.dtype)
result[0:h, 0:w, :] = src
result[0:h, w:2 * w, :] = copy

cv.imshow("Orijinal ve Gurultulu Goruntu", result)
cv.waitKey(0)
cv.destroyAllWindows()