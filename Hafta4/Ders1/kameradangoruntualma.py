import cv2 as cv

capture = cv.VideoCapture(0)
height = capture.get(cv.CAP_PROP_FRAME_HEIGHT)
width = capture.get(cv.CAP_PROP_FRAME_WIDTH)
count = capture.get(cv.CAP_PROP_FRAME_COUNT)
fps = capture.get(cv.CAP_PROP_FPS)

print("Yukseklik:", height)
print("Genislik:", width)
print("Kare sayisi:", count)
print("FPS:", fps)

def process(image, opt=1):
    dst = None
    if opt == 0:
        dst = cv.bitwise_not(image)
    if opt == 1:
        dst = cv.GaussianBlur(image, (0, 0), 15)
    if opt == 2:
        dst = cv.Canny(image, 100, 200)
    return dst

index = 1
while True:
    ret, frame = capture.read()
    if ret is True:
        cv.imshow("Video Giris", frame)
        c = cv.waitKey(50)
        if c >= 49:
            index = c - 49
        result = process(frame, index)
        cv.imshow("Sonuc", result)
        if c == 27:
            break
    else:
        break

capture.release()
cv.destroyAllWindows()