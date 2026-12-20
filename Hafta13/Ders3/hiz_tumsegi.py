import os
os.environ["OPENCV_FFMPEG_LOGLEVEL"] = "-8"

import time
import cv2
import numpy as np

KLASOR = os.path.dirname(os.path.abspath(__file__))
YEDEK_VIDEO = os.path.join(KLASOR, "pist_video.mp4")
FOTO_DOSYASI = os.path.join(KLASOR, "kart07_hiz_tumsegi.png")
VIDEO_BASLANGIC = 560
ISLEME_GENISLIK = 640
MIN_LEKE_PX = 60
MIN_YAYILIM = 0.35
BENZER_ORAN = 3.0
YAKIN_ORAN = 0.55
ALT_ORAN = 0.85
HAFIZA_SN = 1.0
PENCERE, AYAR = "Ders 3", "Ayarlar"


def kaynak_ac():
    if os.path.exists(YEDEK_VIDEO):
        cap = cv2.VideoCapture(YEDEK_VIDEO)
        if cap.isOpened():
            toplam = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            bas = VIDEO_BASLANGIC if 0 < VIDEO_BASLANGIC < toplam else 0
            cap.set(cv2.CAP_PROP_POS_FRAMES, bas)
            print(f"{os.path.basename(YEDEK_VIDEO)} oynatılıyor ({bas}. kareden).")
            return cap, "video", bas
        cap.release()

    if os.path.exists(FOTO_DOSYASI):
        img = cv2.imread(FOTO_DOSYASI)
        if img is not None:
            print(f"Video açılamadı → {os.path.basename(FOTO_DOSYASI)} kullanılıyor.")
            return None, "foto", 0

    raise SystemExit(f"Ne {YEDEK_VIDEO} ne de {FOTO_DOSYASI} açılabildi.")


def kucult(kare):
    h, w = kare.shape[:2]
    if w <= ISLEME_GENISLIK:
        return kare
    return cv2.resize(kare, (ISLEME_GENISLIK, int(h * ISLEME_GENISLIK / w)))


def sari_maske(kare, h_alt, h_ust, s_min, v_min, roi_y):
    hsv = cv2.cvtColor(kare, cv2.COLOR_BGR2HSV)
    alt = np.array([h_alt, s_min, v_min], np.uint8)
    ust = np.array([h_ust, 255, 255], np.uint8)
    maske = cv2.inRange(hsv, alt, ust)
    maske[:roi_y, :] = 0
    return cv2.morphologyEx(maske, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))


def lekeler(maske):
    konturlar, _ = cv2.findContours(maske, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    sonuc = []
    for k in konturlar:
        alan = cv2.contourArea(k)
        if alan >= MIN_LEKE_PX:
            x, y, w, h = cv2.boundingRect(k)
            sonuc.append((x, y, w, h, alan))
    return sonuc


def ayni_hizadakiler(liste):
    en_iyi = []
    for (x, y, w, h, a) in liste:
        cy = y + h / 2
        grup = [l for l in liste if abs((l[1] + l[3] / 2) - cy) < max(h, l[3]) / 2]
        if len(grup) > len(en_iyi):
            en_iyi = grup
    return en_iyi


def benzer_boyuttakiler(grup):
    if len(grup) < 3:
        return grup
    ortanca = float(np.median([l[4] for l in grup]))
    return [l for l in grup if ortanca / BENZER_ORAN <= l[4] <= ortanca * BENZER_ORAN]


def tumsek_karari(liste, W, H, min_serit):
    if not liste:
        return False, [], 0.0, 0.0, "Sari yok"
    grup = benzer_boyuttakiler(ayni_hizadakiler(liste))
    if not grup:
        return False, [], 0.0, 0.0, "Sari yok"
    sol = min(l[0] for l in grup)
    sag = max(l[0] + l[2] for l in grup)
    yayilim = (sag - sol) / W
    alt_oran = max(l[1] + l[3] for l in grup) / H
    if len(grup) < min_serit:
        return False, grup, alt_oran, yayilim, f"Serit sayisi {len(grup)} < {min_serit}: tumsek DEGIL"
    if yayilim < MIN_YAYILIM:
        return False, grup, alt_oran, yayilim, f"Yayilim %{yayilim * 100:.0f} < %{MIN_YAYILIM * 100:.0f}: kabul edilmedi"
    return True, grup, alt_oran, yayilim, "TUMSEK kabul edildi"


def yazi(img, metin, satir, renk=(255, 255, 255), olcek=0.6):
    y = 26 + satir * 26
    cv2.putText(img, metin, (10, y), cv2.FONT_HERSHEY_SIMPLEX, olcek, (0, 0, 0), 4)
    cv2.putText(img, metin, (10, y), cv2.FONT_HERSHEY_SIMPLEX, olcek, renk, 2)


def main():
    cap, tur, bas = kaynak_ac()
    video_fps = cap.get(cv2.CAP_PROP_FPS) if tur == "video" else 0.0
    if not 1 <= video_fps <= 120:
        video_fps = 30.0
    cv2.namedWindow(PENCERE)
    cv2.namedWindow(AYAR)
    cv2.createTrackbar("ROI ust %", AYAR, 20, 90, lambda v: None)
    cv2.createTrackbar("H alt", AYAR, 15, 179, lambda v: None)
    cv2.createTrackbar("H ust", AYAR, 35, 179, lambda v: None)
    cv2.createTrackbar("S min", AYAR, 100, 255, lambda v: None)
    cv2.createTrackbar("V min", AYAR, 100, 255, lambda v: None)
    cv2.createTrackbar("Min serit", AYAR, 3, 10, lambda v: None)

    ayna, durdu, kare_no, ham = False, False, 0, None
    son_karar, son_zaman = None, -99.0
    while True:
        if tur == "video":
            if not durdu or ham is None:
                ok, ham = cap.read()
                if not ok:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, bas)
                    continue
                ham = kucult(ham)
        else:
            if ham is None:
                ham = kucult(cv2.imread(FOTO_DOSYASI))

        kare = cv2.flip(ham, 1) if ayna else ham
        H, W = kare.shape[:2]
        roi_y = int(H * cv2.getTrackbarPos("ROI ust %", AYAR) / 100)

        maske = sari_maske(
            kare,
            cv2.getTrackbarPos("H alt", AYAR),
            cv2.getTrackbarPos("H ust", AYAR),
            cv2.getTrackbarPos("S min", AYAR),
            cv2.getTrackbarPos("V min", AYAR),
            roi_y,
        )
        liste = lekeler(maske)
        tumsek, grup, alt_oran, yayilim, aciklama = tumsek_karari(
            liste, W, H, cv2.getTrackbarPos("Min serit", AYAR)
        )

        ekran = kare.copy()
        renkli = cv2.cvtColor(maske, cv2.COLOR_GRAY2BGR)
        if roi_y > 0:
            ekran[:roi_y] = (ekran[:roi_y] * 0.45).astype(np.uint8)
        cv2.line(ekran, (0, roi_y), (W - 1, roi_y), (255, 255, 0), 2)
        for l in liste:
            x, y, w, h, _ = l
            renk = (0, 255, 0) if (tumsek and l in grup) else (0, 0, 255)
            cv2.rectangle(ekran, (x, y), (x + w, y + h), renk, 2)
            cv2.rectangle(renkli, (x, y), (x + w, y + h), renk, 2)

        if tumsek:
            cv2.line(ekran, (0, int(alt_oran * H)), (W - 1, int(alt_oran * H)), (0, 255, 255), 2)
            if alt_oran < YAKIN_ORAN:
                durum, hiz, r = "UZAKTA", "NORMAL HIZ", (0, 255, 0)
            elif alt_oran < ALT_ORAN:
                durum, hiz, r = "YAKLASIYOR", "YAVASLA", (0, 200, 255)
            else:
                durum, hiz, r = "ALTINA ULASTI", "YAVAS + DUZ", (0, 0, 255)
            if hiz != "NORMAL HIZ":
                son_karar, son_zaman = (durum, hiz, r), time.time()
            yazi(ekran, f"{durum}  ->  {hiz}", 0, r, 0.8)
        elif son_karar is not None and time.time() - son_zaman < HAFIZA_SN:
            durum, hiz, r = son_karar
            yazi(ekran, f"{durum} (hafiza)  ->  {hiz}", 0, r, 0.8)
        else:
            son_karar = None
            yazi(ekran, "Tumsek yok  ->  NORMAL HIZ", 0, (0, 255, 0), 0.8)
        yazi(ekran, aciklama, 1)
        yazi(ekran, f"Leke: {len(liste)}   Gruptaki serit: {len(grup)}   Yayilim: %{yayilim * 100:.0f}", 2, (0, 255, 255))
        yazi(ekran, f"Alt kenar: goruntu yuksekliginin %{alt_oran * 100:.0f}'i", 3)
        if durdu:
            yazi(ekran, "DURAKLATILDI (p)", 4, (0, 255, 255))

        cv2.imshow(PENCERE, ekran)
        cv2.imshow("Maske", renkli)

        bekle = int(1000 / video_fps) if (tur == "video" and not durdu) else 30
        tus = cv2.waitKey(bekle) & 0xFF
        if tus == ord("q"):
            break
        elif tus == ord("p"):
            durdu = not durdu
        elif tus == ord("a"):
            ayna = not ayna
        elif tus == ord("s"):
            kare_no += 1
            ad = os.path.join(KLASOR, f"tumsek_{kare_no:03d}.jpg")
            cv2.imwrite(ad, kare)
            print(f"Kaydedildi: {os.path.basename(ad)}")

    if cap is not None:
        cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()