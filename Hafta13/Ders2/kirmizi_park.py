import os
os.environ["OPENCV_FFMPEG_LOGLEVEL"] = "-8"

import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
YEDEK_VIDEO = os.path.join(KLASOR, "pist_video.mp4")
FOTO_DOSYASI = os.path.join(KLASOR, "kart08_park_alani.png")
VIDEO_BASLANGIC = 1250
VIDEO_BITIS = 1600
ISLEME_GENISLIK = 640
MIN_ALAN_ORAN = 0.005
KARARTMA = 0.45
PENCERE, AYAR = "Ders 2", "Ayarlar"


def kaynak_ac():
    global VIDEO_BASLANGIC, VIDEO_BITIS
    if os.path.exists(YEDEK_VIDEO):
        cap = cv2.VideoCapture(YEDEK_VIDEO)
        if cap.isOpened():
            toplam = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            if toplam > 0 and VIDEO_BASLANGIC >= toplam:
                VIDEO_BASLANGIC, VIDEO_BITIS = 0, toplam
            cap.set(cv2.CAP_PROP_POS_FRAMES, VIDEO_BASLANGIC)
            print(f"{os.path.basename(YEDEK_VIDEO)} park bölümünden oynatılıyor.")
            return cap, "video"
        cap.release()

    if os.path.exists(FOTO_DOSYASI):
        img = cv2.imread(FOTO_DOSYASI)
        if img is not None:
            print(f"Video açılamadı → {os.path.basename(FOTO_DOSYASI)} kullanılıyor.")
            return None, "foto"

    raise SystemExit(f"Ne {YEDEK_VIDEO} ne de {FOTO_DOSYASI} açılabildi.")


def kucult(kare):
    h, w = kare.shape[:2]
    if w <= ISLEME_GENISLIK:
        return kare
    return cv2.resize(kare, (ISLEME_GENISLIK, int(h * ISLEME_GENISLIK / w)))


def kirmizi_maske_hsv(kare, h1_ust, h2_alt, s_min, v_min):
    hsv = cv2.cvtColor(kare, cv2.COLOR_BGR2HSV)
    alt1 = np.array([0, s_min, v_min], np.uint8)
    ust1 = np.array([h1_ust, 255, 255], np.uint8)
    alt2 = np.array([h2_alt, s_min, v_min], np.uint8)
    ust2 = np.array([179, 255, 255], np.uint8)
    m1 = cv2.inRange(hsv, alt1, ust1)
    m2 = cv2.inRange(hsv, alt2, ust2)
    return cv2.bitwise_or(m1, m2)


def kirmizi_maske_bgr(kare):
    alt = np.array([0, 0, 150], np.uint8)
    ust = np.array([80, 80, 255], np.uint8)
    return cv2.inRange(kare, alt, ust)


def en_buyuk_bolge(maske):
    maske = cv2.morphologyEx(maske, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not konturlar:
        return None, 0
    k = max(konturlar, key=cv2.contourArea)
    return cv2.boundingRect(k), cv2.contourArea(k)


def yazi(img, metin, satir, renk=(255, 255, 255)):
    y = 26 + satir * 26
    cv2.putText(img, metin, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv2.putText(img, metin, (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, renk, 2)


tiklanan = None


def fare(olay, x, y, bayrak, param):
    global tiklanan
    if olay == cv2.EVENT_LBUTTONDOWN:
        tiklanan = (x, y)


def main():
    cap, tur = kaynak_ac()
    video_fps = cap.get(cv2.CAP_PROP_FPS) if tur == "video" else 0.0
    if not 1 <= video_fps <= 120:
        video_fps = 30.0
    cv2.namedWindow(PENCERE)
    cv2.setMouseCallback(PENCERE, fare)
    cv2.namedWindow(AYAR)
    cv2.createTrackbar("ROI ust %", AYAR, 15, 90, lambda v: None)
    cv2.createTrackbar("H1 ust", AYAR, 10, 30, lambda v: None)
    cv2.createTrackbar("H2 alt", AYAR, 170, 179, lambda v: None)
    cv2.createTrackbar("S min", AYAR, 100, 255, lambda v: None)
    cv2.createTrackbar("V min", AYAR, 50, 255, lambda v: None)

    ayna, durdu, bgr_goster, karart = False, False, False, False
    kare_no, ham = 0, None
    while True:
        if tur == "video":
            if not durdu or ham is None:
                ok, ham = cap.read()
                konum = cap.get(cv2.CAP_PROP_POS_FRAMES)
                if not ok or konum > VIDEO_BITIS:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, VIDEO_BASLANGIC)
                    continue
                ham = kucult(ham)
        else:
            if ham is None:
                ham = kucult(cv2.imread(FOTO_DOSYASI))

        kare = cv2.flip(ham, 1) if ayna else ham.copy()
        if karart:
            kare = cv2.convertScaleAbs(kare, alpha=KARARTMA, beta=0)
        H, W = kare.shape[:2]
        roi_y = int(H * cv2.getTrackbarPos("ROI ust %", AYAR) / 100)

        h1 = cv2.getTrackbarPos("H1 ust", AYAR)
        h2 = cv2.getTrackbarPos("H2 alt", AYAR)
        sm = cv2.getTrackbarPos("S min", AYAR)
        vm = cv2.getTrackbarPos("V min", AYAR)
        maske = kirmizi_maske_hsv(kare, h1, h2, sm, vm)
        maske[:roi_y, :] = 0
        kutu, alan = en_buyuk_bolge(maske)
        oran = alan / (W * H)

        ekran = kare.copy()
        if roi_y > 0:
            ekran[:roi_y] = (ekran[:roi_y] * 0.45).astype(np.uint8)
        cv2.line(ekran, (0, roi_y), (W - 1, roi_y), (255, 255, 0), 2)
        if kutu is not None and oran >= MIN_ALAN_ORAN:
            x, y, w, h = kutu
            cx, cy = x + w // 2, y + h // 2
            sapma = (cx - W / 2) / (W / 2)
            if sapma < -0.15:
                yon = "SOLDA"
            elif sapma > 0.15:
                yon = "SAGDA"
            else:
                yon = "ORTADA"
            cv2.rectangle(ekran, (x, y), (x + w, y + h), (0, 255, 0), 3)
            cv2.arrowedLine(ekran, (W // 2, H - 5), (cx, cy), (0, 255, 255), 3, tipLength=0.08)
            yazi(ekran, f"Kirmizi alan goruntude {yon}  (alan %{oran * 100:.1f})", 0, (0, 255, 0))
        else:
            yazi(ekran, "Kirmizi alan yok (ya da cok kucuk)", 0, (0, 0, 255))
        yazi(ekran, f"H: 0-{h1} ve {h2}-179   S>={sm}   V>={vm}", 1)
        durum = []
        if karart:
            durum.append(f"KARARTMA x{KARARTMA}")
        if durdu:
            durum.append("DURAKLATILDI")
        if ayna:
            durum.append("AYNA")
        if durum:
            yazi(ekran, "  ".join(durum), 2, (0, 200, 255))

        if tiklanan is not None and tiklanan[0] < W and tiklanan[1] < H:
            tx, ty = tiklanan
            hh, ss, vv = cv2.cvtColor(kare[ty:ty + 1, tx:tx + 1], cv2.COLOR_BGR2HSV)[0, 0]
            bb, gg, rr = kare[ty, tx]
            cv2.drawMarker(ekran, (tx, ty), (255, 255, 255), cv2.MARKER_CROSS, 18, 2)
            metin = f"Tik ({tx},{ty}): H={hh} S={ss} V={vv} | B={bb} G={gg} R={rr}"
            cv2.putText(ekran, metin, (10, H - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
            cv2.putText(ekran, metin, (10, H - 14), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)

        cv2.imshow(PENCERE, ekran)
        if bgr_goster:
            mb = kirmizi_maske_bgr(kare)
            mb[:roi_y, :] = 0
            ikili = np.hstack([maske, mb])
            cv2.putText(ikili, "HSV", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, 128, 2)
            cv2.putText(ikili, "BGR", (W + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, 128, 2)
            cv2.imshow("Maske", ikili)
        else:
            cv2.imshow("Maske", maske)

        bekle = int(1000 / video_fps) if (tur == "video" and not durdu) else 30
        tus = cv2.waitKey(bekle) & 0xFF
        if tus == ord("q"):
            break
        elif tus == ord("p"):
            durdu = not durdu
        elif tus == ord("a"):
            ayna = not ayna
        elif tus == ord("b"):
            bgr_goster = not bgr_goster
        elif tus == ord("k"):
            karart = not karart
        elif tus == ord("s"):
            kare_no += 1
            ad = os.path.join(KLASOR, f"park_{kare_no:03d}.jpg")
            cv2.imwrite(ad, kare)
            print(f"Kaydedildi: {os.path.basename(ad)}")

    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()