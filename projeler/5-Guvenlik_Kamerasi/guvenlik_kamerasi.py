import argparse
import csv
import os
import sys
import time
from datetime import datetime

import cv2 as cv

# Yollar script dosyasına göre çözülür (hangi klasörden çalıştırılırsa çalıştırılsın)
BURASI = os.path.dirname(os.path.abspath(__file__))
KOK = os.path.abspath(os.path.join(BURASI, "..", ".."))
MODEL_KLASOR = os.path.join(KOK, "501", "Siniflandirma-Nesne_Tanima-Gercek_Zamanli_Nesne_Tanima")
MODEL_BIN = os.path.join(MODEL_KLASOR, "MobileNetSSD_deploy.caffemodel")
MODEL_TXT = os.path.join(MODEL_KLASOR, "MobileNetSSD_deploy.prototxt")
TEST_VIDEO = os.path.join(KOK, "videos", "walking2.mp4")
CIKTI = os.path.join(BURASI, "cikti")

# MobileNetSSD sınıfları (501 dersindeki liste)
objName = [
    "background", "aeroplane", "bicycle", "bird", "boat",
    "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
    "dog", "horse", "motorbike", "person", "pottedplant",
    "sheep", "sofa", "train", "tvmonitor"]
KISI = objName.index("person")


class GuvenlikKamerasi:
    """Kare kare çalışan güvenlik mantığı. imshow kullanmaz, headless çalışabilir."""

    def __init__(self, min_alan=800, skor_esik=0.5, foto_aralik=3.0, kayit_sonrasi=3.0, fps=25.0):
        self.min_alan = min_alan
        self.skor_esik = skor_esik
        self.foto_aralik = foto_aralik      # İki fotoğraf arası en az süre (sn)
        self.kayit_sonrasi = kayit_sonrasi  # Alarm bitince kayda devam süresi (sn)
        self.fps = fps

        # 301 dersi: MOG2 arka plan çıkarıcı
        self.fgbg = cv.createBackgroundSubtractorMOG2(history=500, varThreshold=100)
        self.kernel = cv.getStructuringElement(cv.MORPH_RECT, (3, 3))
        # 501 dersi: Caffe tabanlı MobileNetSSD
        self.net = cv.dnn.readNetFromCaffe(MODEL_TXT, MODEL_BIN)

        for klasor in ("olaylar", "kayitlar"):
            os.makedirs(os.path.join(CIKTI, klasor), exist_ok=True)
        self.csv_yol = os.path.join(CIKTI, "olay_kaydi.csv")
        if not os.path.exists(self.csv_yol):
            with open(self.csv_yol, "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(["zaman", "kisi_sayisi", "skor"])

        self.son_foto = -1e9
        self.son_alarm = -1e9
        self.yazici = None
        # Sayaçlar (test raporu için)
        self.hareket_kare = 0
        self.kisi_kare = 0
        self.foto_sayisi = 0
        self.kayit_sayisi = 0

    def hareket_maskesi(self, frame):
        # Ön plan maskesi + gölgeleri (127) at + morfolojik açma/kapama ile gürültü temizliği
        mask = self.fgbg.apply(frame)
        _, mask = cv.threshold(mask, 200, 255, cv.THRESH_BINARY)
        mask = cv.morphologyEx(mask, cv.MORPH_OPEN, self.kernel)
        mask = cv.morphologyEx(mask, cv.MORPH_CLOSE, self.kernel, iterations=2)
        contours, _ = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
        alan = sum(cv.contourArea(c) for c in contours if cv.contourArea(c) > 150)
        return mask, alan

    def kisi_bul(self, frame):
        # SSD sadece hareket varken çağrılır (CPU tasarrufu)
        h, w = frame.shape[:2]
        blob = cv.dnn.blobFromImage(frame, 0.007843, (300, 300), (127.5, 127.5, 127.5), True, False)
        self.net.setInput(blob)
        cvOut = self.net.forward()
        kisiler = []
        for detection in cvOut[0, 0, :, :]:
            score = float(detection[2])
            if int(detection[1]) == KISI and score > self.skor_esik:
                kutu = (int(detection[3] * w), int(detection[4] * h), int(detection[5] * w), int(detection[6] * h))
                kisiler.append((kutu, score))
        return kisiler

    def isle(self, frame, t):
        """Bir kareyi işler. t: saniye cinsinden zaman (video zamanı ya da gerçek zaman)."""
        mask, alan = self.hareket_maskesi(frame)
        kisiler = []
        if alan >= self.min_alan:
            self.hareket_kare += 1
            kisiler = self.kisi_bul(frame)

        h, w = frame.shape[:2]
        if kisiler:
            self.kisi_kare += 1
            self.son_alarm = t
            for (x1, y1, x2, y2), score in kisiler:
                cv.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2, cv.LINE_8)
                cv.putText(frame, "person:%.2f" % score, (x1, max(y1 - 5, 15)), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            # Kırmızı alarm bandı
            cv.rectangle(frame, (0, 0), (w, 40), (0, 0, 255), -1)
            cv.putText(frame, "ALARM: Kisi tespit edildi", (10, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
            self.olay_kaydet(frame, kisiler, t)
        elif alan >= self.min_alan:
            cv.rectangle(frame, (0, 0), (w, 40), (0, 165, 255), -1)
            cv.putText(frame, "Hareket var", (10, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
        else:
            cv.rectangle(frame, (0, 0), (w, 40), (0, 120, 0), -1)
            cv.putText(frame, "Sakin", (10, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        self.video_kaydi(frame, t)
        return frame, mask, len(kisiler)

    def olay_kaydet(self, frame, kisiler, t):
        # Bekleme süresi dolmadıysa fotoğraf/CSV yazma
        if t - self.son_foto < self.foto_aralik:
            return
        self.son_foto = t
        simdi = datetime.now()
        dosya = os.path.join(CIKTI, "olaylar", "olay_%s.jpg" % simdi.strftime("%Y%m%d_%H%M%S_%f"))
        cv.imwrite(dosya, frame)
        self.foto_sayisi += 1
        en_iyi = max(s for _, s in kisiler)
        with open(self.csv_yol, "a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([simdi.strftime("%Y-%m-%d %H:%M:%S"), len(kisiler), "%.2f" % en_iyi])

    def video_kaydi(self, frame, t):
        # Alarm sürerken + bittikten sonra kayit_sonrasi saniye boyunca klip yaz
        aktif = t - self.son_alarm <= self.kayit_sonrasi
        if aktif and self.yazici is None:
            h, w = frame.shape[:2]
            ad = os.path.join(CIKTI, "kayitlar", "kayit_%s.mp4" % datetime.now().strftime("%Y%m%d_%H%M%S"))
            self.yazici = cv.VideoWriter(ad, cv.VideoWriter_fourcc(*"mp4v"), self.fps, (w, h), True)
            self.kayit_sayisi += 1
        if self.yazici is not None:
            if aktif:
                self.yazici.write(frame)
            else:
                self.kapat()

    def kapat(self):
        if self.yazici is not None:
            self.yazici.release()
            self.yazici = None


def zaman_fps_yaz(frame, fps):
    h = frame.shape[0]
    yazi = "%s  FPS:%.1f" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), fps)
    cv.putText(frame, yazi, (10, h - 12), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)


def kaynak_ac(kaynak):
    # Sayıysa kamera indeksi, değilse video yolu (göreli yol önce cwd, sonra script klasörüne göre denenir)
    if kaynak.isdigit():
        return cv.VideoCapture(int(kaynak)), True
    yol = kaynak if os.path.exists(kaynak) else os.path.join(BURASI, kaynak)
    return cv.VideoCapture(yol), False


def calistir(args):
    cap, kamera = kaynak_ac(args.kaynak)
    if not cap.isOpened():
        print("Kaynak acilamadi:", args.kaynak)
        return 1
    video_fps = cap.get(cv.CAP_PROP_FPS) or 25.0
    if video_fps <= 1:
        video_fps = 25.0
    gk = GuvenlikKamerasi(min_alan=args.min_alan, fps=video_fps)
    maske_goster, durdur = True, False
    kare_no, onceki, fps = 0, time.time(), 0.0
    frame = None
    while True:
        if not durdur:
            ret, frame = cap.read()
            if not ret:
                break
            kare_no += 1
            # Kamerada gerçek zaman, videoda video zamanı kullanılır
            t = time.time() if kamera else kare_no / video_fps
            frame, mask, _ = gk.isle(frame, t)
            simdi = time.time()
            fps = 0.9 * fps + 0.1 * (1.0 / max(simdi - onceki, 1e-6))
            onceki = simdi
            zaman_fps_yaz(frame, fps)
            cv.imshow("guvenlik-kamerasi", frame)
            if maske_goster:
                cv.imshow("maske", cv.resize(mask, None, fx=0.4, fy=0.4))
        k = cv.waitKey(1 if kamera else 30) & 0xff
        if k == 27:
            break
        elif k == ord("m"):
            maske_goster = not maske_goster
            if not maske_goster:
                cv.destroyWindow("maske")
        elif k == ord("p"):
            durdur = not durdur
    gk.kapat()
    cap.release()
    cv.destroyAllWindows()
    return 0


def test(max_kare=200):
    # Headless test: imshow/waitKey yok
    cap = cv.VideoCapture(TEST_VIDEO)
    if not cap.isOpened():
        print("Test videosu acilamadi:", TEST_VIDEO)
        return 1
    video_fps = cap.get(cv.CAP_PROP_FPS) or 25.0
    gk = GuvenlikKamerasi(fps=video_fps)
    kare_no = 0
    while kare_no < max_kare:
        ret, frame = cap.read()
        if not ret:
            break
        kare_no += 1
        gk.isle(frame, kare_no / video_fps)
    gk.kapat()
    cap.release()
    print("Islenen kare:", kare_no)
    print("Hareketli kare:", gk.hareket_kare)
    print("Kisi tespit edilen kare:", gk.kisi_kare)
    print("Kaydedilen fotograf:", gk.foto_sayisi)
    print("Video klip:", gk.kayit_sayisi)
    if gk.kisi_kare == 0:
        print("HATA: kisi tespit edilmedi")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Hareket + MobileNetSSD ile basit guvenlik kamerasi")
    ap.add_argument("--kaynak", default="0", help="0 = webcam, ya da video yolu (ornek: ../../videos/walking2.mp4)")
    ap.add_argument("--min-alan", type=int, default=800, help="Hareket sayilmasi icin toplam en az kontur alani (piksel)")
    ap.add_argument("--test", action="store_true", help="walking2.mp4 uzerinde ~200 kare headless test")
    args = ap.parse_args()
    sys.exit(test() if args.test else calistir(args))
