import cv2 as cv
import numpy as np

src = cv.imread(r"C:\Users\Hasancan\OneDrive\Desktop\git\Hafta3\Ders1\opencv.png", cv.IMREAD_GRAYSCALE)

min_value, max_value, min_loc, max_loc = cv.minMaxLoc(src)
print("min_value: %.2f, max_value: %.2f" % (min_value, max_value))
print("min loc:", min_loc, ", ", "max loc:", max_loc)

means, stddev = cv.meanStdDev(src)
print("mean: %.2f, stddev: %.2f" % (means[0][0], stddev[0][0]))

src[np.where(src < means)] = 0

cv.imshow("Binary", src)

cv.waitKey(0)
cv.destroyAllWindows()