import cv2 as cv
import numpy as np

capture = cv.VideoCapture("Ekran Kaydı 2026-05-04 210041.mp4")

height = capture.get(cv.CAP_PROP_FRAME_HEIGHT)
width = capture.get(cv.CAP_PROP_FRAME_WIDTH)
count = capture.get(cv.CAP_PROP_FRAME_COUNT)
fps = capture.get(cv.CAP_PROP_FPS)

print(height, width, count, fps)

out = cv.VideoWriter(
    "video_save.avi",
    cv.VideoWriter_fourcc("D", "I", "V", "X"),
    15,
    (int(width), int(height)),
    True,
)

while True:
    ret, frame = capture.read()
    if ret is True:
        cv.imshow("video-input", frame)
        out.write(frame)
        c = cv.waitKey(50)
        if c == 27:
            break
    else:
        break