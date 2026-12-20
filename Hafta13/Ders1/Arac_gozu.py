import os
import platform
import time

import cv2

KAMERA_NO = 5
KLASOR = os.path.dirname(os.path.abspath(__file__))
YEDEK_VIDEO = os.path.join(KLASOR, "pist_video.mp4")
GENISLIK = 640
YUKSEKLIK = 480
ARAC_HIZI_CM_S = 50
PENCERE = "Aracin gozu"
MODLAR = ["tam kare", "ROI", "ROI + kucuk"]


def kaynak_ac():
    api = cv2.CAP_DSHOW if platform.system() == "Windows" else cv2.CAP_ANY
    cap = cv2.VideoCapture(KAMERA_NO, api)
    if cap.isOpened():
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, GENISLIK)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, YUKSEKLIK)
        ok, _ = cap.read()
        if ok:
            return cap, "kamera"
    cap.release()
    cap = cv2.VideoCapture(YEDEK_VIDEO)
    if not cap.isOpened():
        raise SystemExit(f"Kamera da {YEDEK_VIDEO} da açılamadı (dosya bu klasörde mi?).")
    print(f"Kamera açılamadı → {os.path.basename(YEDEK_VIDEO)} oynatılıyor.")
    return cap, "video"


def isle(goruntu):
    gri = cv2.cvtColor(goruntu, cv2.COLOR_BGR2GRAY)
    yumus = cv2.GaussianBlur(gri, (9, 9), 0)
    return cv2.Canny(yumus, 50, 150)


def yazi(img, metin, satir, renk=(255, 255, 255)):
    y = 28 + satir * 26
    cv2.putText(img, metin, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.62, (0, 0, 0), 4)
    cv2.putText(img, metin, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.62, renk, 2)


def main():
    cap, tur = kaynak_ac()
    video_fps = cap.get(cv2.CAP_PROP_FPS) if tur == "video" else 0.0
    if not 1 <= video_fps <= 120:
        video_fps = 30.0
    if tur == "video":
        print(f"Video dosyası {video_fps:.0f} FPS; bu hızda oynatılacak.")
    cv2.namedWindow(PENCERE)
    cv2.createTrackbar("ROI ust %", PENCERE, 50, 90, lambda v: None)

    mod, ayna = 0, False
    kayit, kayit_no = None, 0
    kare_no = 0
    fps, isleme_ms = 0.0, 0.0
    onceki = time.perf_counter()
    ilk = True

    while True:
        ok, kare = cap.read()
        if not ok:
            if tur == "video":
                cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
                continue
            print("Kameradan kare gelmiyor.")
            break
        H, W = kare.shape[:2]
        if ilk:
            print(f"Kaynak: {tur}, gelen kare {W}x{H}")
            ilk = False
        if ayna:
            kare = cv2.flip(kare, 1)

        roi_y = int(H * cv2.getTrackbarPos("ROI ust %", PENCERE) / 100)
        roi = kare[roi_y:H, 0:W]

        t0 = time.perf_counter()
        if mod == 0:
            sonuc = isle(kare)
        elif mod == 1:
            sonuc = isle(roi)
        else:
            kucuk = cv2.resize(roi, (roi.shape[1] // 2, roi.shape[0] // 2))
            sonuc = isle(kucuk)
        isleme_ms = 0.9 * isleme_ms + 0.1 * (time.perf_counter() - t0) * 1000

        simdi = time.perf_counter()
        fps = 0.9 * fps + 0.1 / max(simdi - onceki, 1e-6)
        onceki = simdi
        cm_kare = ARAC_HIZI_CM_S / max(fps, 1e-6)

        if kayit is not None:
            kayit.write(kare)

        ekran = kare.copy()
        cv2.rectangle(ekran, (0, roi_y), (W - 1, H - 1), (0, 255, 255), 2)
        yazi(ekran, f"Kaynak: {tur} {W}x{H}", 0)
        yazi(ekran, f"Uygulama FPS: {fps:4.1f}  -> {cm_kare:4.1f} cm/kare", 1)
        yazi(ekran, f"Isleme ({MODLAR[mod]}): {isleme_ms:5.1f} ms", 2, (0, 255, 255))
        yazi(ekran, f"Ayna (yazilim): {'acik' if ayna else 'kapali'}", 3)
        if kayit is not None:
            cv2.circle(ekran, (W - 30, 30), 10, (0, 0, 255), -1)
            cv2.putText(ekran, "KAYIT", (W - 110, 37), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        cv2.imshow(PENCERE, ekran)
        cv2.imshow("Islenen", sonuc)

        if tur == "video":
            kalan = 1 / video_fps - (time.perf_counter() - onceki)
            if kalan > 0:
                time.sleep(kalan)

        tus = cv2.waitKey(1) & 0xFF
        if tus == ord("q"):
            break
        elif tus == ord("m"):
            mod = (mod + 1) % len(MODLAR)
        elif tus == ord("a"):
            ayna = not ayna
        elif tus == ord("s"):
            kare_no += 1
            cv2.imwrite(os.path.join(KLASOR, f"kare_{kare_no:03d}.jpg"), kare)
            print(f"Kaydedildi: kare_{kare_no:03d}.jpg")
        elif tus == ord("r"):
            if kayit is None:
                kayit_no += 1
                ad = os.path.join(KLASOR, f"kayit_{kayit_no:02d}.mp4")
                kodek = cv2.VideoWriter_fourcc(*"mp4v")
                hiz = max(5, round(fps))
                kayit = cv2.VideoWriter(ad, kodek, hiz, (W, H))
                if not kayit.isOpened():
                    print("Kayıt açılamadı (kodek ya da klasör sorunu).")
                    kayit = None
                else:
                    print(f"Kayıt başladı: {os.path.basename(ad)} ({hiz} FPS, kayıt boyunca sabit)")
            else:
                kayit.release()
                kayit = None
                print("Kayıt durdu.")

    if kayit is not None:
        kayit.release()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()