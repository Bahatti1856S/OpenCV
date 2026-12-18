# Yüz Anonimleştirici: DNN ile yüz bul, yüz bölgesini (ROI) bulanıklaştır / pikselleştir / karart

import argparse
import os
import sys
import time

import cv2 as cv
import numpy as np

# Yollar betiğin bulunduğu klasöre göre çözülür (nereden çalıştırılırsa çalıştırılsın)
BETIK_DIZIN = os.path.dirname(os.path.abspath(__file__))
KOK_DIZIN = os.path.abspath(os.path.join(BETIK_DIZIN, "..", ".."))
MODEL_DIZIN = os.path.join(KOK_DIZIN, "501", "Yuz_Algilama")
MODEL_BIN = os.path.join(MODEL_DIZIN, "res10_300x300_ssd_iter_140000.caffemodel")
CONFIG_TEXT = os.path.join(MODEL_DIZIN, "deploy.prototxt.txt")
RESIM_DIZIN = os.path.join(KOK_DIZIN, "images")
VIDEO_DIZIN = os.path.join(KOK_DIZIN, "videos")
CIKTI_DIZIN = os.path.join(BETIK_DIZIN, "cikti")

MODLAR = ["bulanik", "piksel", "siyah", "emoji"]
RESIM_UZANTI = (".jpg", ".jpeg", ".png", ".bmp")


def model_yukle():
    # Önceden eğitilmiş Caffe SSD yüz modelini yükle, CPU üzerinde çalıştır
    net = cv.dnn.readNetFromCaffe(CONFIG_TEXT, MODEL_BIN)
    net.setPreferableBackend(cv.dnn.DNN_BACKEND_OPENCV)
    net.setPreferableTarget(cv.dnn.DNN_TARGET_CPU)
    return net


def yuzleri_bul(frame, net, esik):
    # Kareyi 300x300 blob'a çevirip modele ver, eşiği geçen kutuları döndür
    h, w = frame.shape[:2]
    blob = cv.dnn.blobFromImage(frame, 1.0, (300, 300), [104, 177, 123], False, False)
    net.setInput(blob)
    cikti = net.forward()

    kutular = []
    for detection in cikti[0, 0, :, :]:
        skor = float(detection[2])
        if skor < esik:
            continue
        # Normalize koordinatları piksel değerine çevir
        sol, ust = int(detection[3] * w), int(detection[4] * h)
        sag, alt = int(detection[5] * w), int(detection[6] * h)

        # Kutuyu %15 büyüt (saç/çene de kapansın)
        bw, bh = sag - sol, alt - ust
        dx, dy = int(bw * 0.15), int(bh * 0.15)
        sol, ust, sag, alt = sol - dx, ust - dy, sag + dx, alt + dy

        # Kutuyu kare sınırları içine sıkıştır (clamp)
        sol, ust = max(0, sol), max(0, ust)
        sag, alt = min(w, sag), min(h, alt)
        if sag - sol < 2 or alt - ust < 2:
            continue
        kutular.append((sol, ust, sag, alt, skor))
    return kutular


def roi_anonimlestir(roi, mod):
    # Sadece verilen ROI üzerinde anonimleştirme uygula
    rh, rw = roi.shape[:2]
    if mod == "bulanik":
        # Çekirdek boyutu yüz boyutuyla orantılı ve tek sayı olmalı
        k = max(3, (min(rw, rh) // 3) | 1)
        return cv.GaussianBlur(roi, (k, k), 0)
    if mod == "piksel":
        # Küçült -> en yakın komşu ile büyüt = piksel bloklar
        bloklar = 8
        kucuk = cv.resize(roi, (bloklar, bloklar), interpolation=cv.INTER_LINEAR)
        return cv.resize(kucuk, (rw, rh), interpolation=cv.INTER_NEAREST)
    if mod == "siyah":
        return np.zeros_like(roi)
    if mod == "emoji":
        # Sarı dolu elips + basit göz/ağız (emoji benzeri)
        sonuc = cv.GaussianBlur(roi, (0, 0), 15)
        merkez = (rw // 2, rh // 2)
        cv.ellipse(sonuc, merkez, (rw // 2, rh // 2), 0, 0, 360, (0, 215, 255), -1)
        goz_r = max(2, min(rw, rh) // 12)
        cv.circle(sonuc, (rw // 3, rh * 2 // 5), goz_r, (0, 0, 0), -1)
        cv.circle(sonuc, (rw * 2 // 3, rh * 2 // 5), goz_r, (0, 0, 0), -1)
        cv.ellipse(sonuc, (rw // 2, rh * 3 // 5), (rw // 5, rh // 8), 0, 0, 180,
                   (0, 0, 0), max(2, goz_r // 2))
        return sonuc
    raise ValueError("Bilinmeyen mod: %s" % mod)


def anonimlestir(frame, net, mod, esik=0.5, kutular=None):
    # Saf fonksiyon: girdi kareyi değiştirmez, (yeni kare, yüz sayısı) döndürür
    sonuc = frame.copy()
    if kutular is None:
        kutular = yuzleri_bul(frame, net, esik)
    for sol, ust, sag, alt, _ in kutular:
        sonuc[ust:alt, sol:sag] = roi_anonimlestir(sonuc[ust:alt, sol:sag], mod)
    return sonuc, len(kutular)


def debug_ciz(img, kutular):
    # Yüz kutularını ve güven skorlarını çiz
    for sol, ust, sag, alt, skor in kutular:
        cv.rectangle(img, (sol, ust), (sag, alt), (0, 255, 0), 2)
        cv.putText(img, "score:%.2f" % skor, (sol, max(15, ust - 5)),
                   cv.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)


def bilgi_yaz(img, yuz_sayisi, fps, mod):
    # Sol üst köşeye yüz sayısı, FPS ve mod bilgisi
    metin = "Yuz: %d  FPS: %.1f  Mod: %s" % (yuz_sayisi, fps, mod)
    cv.putText(img, metin, (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4)
    cv.putText(img, metin, (10, 25), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 1)


def resim_isle(yol, net, mod, esik, kaydet):
    src = cv.imread(yol)
    if src is None:
        sys.exit("Resim okunamadi: %s" % yol)
    debug = False
    while True:
        t0 = time.perf_counter()
        kutular = yuzleri_bul(src, net, esik)
        sonuc, sayi = anonimlestir(src, net, mod, esik, kutular)
        fps = 1.0 / max(time.perf_counter() - t0, 1e-6)
        if kaydet:
            cv.imwrite(kaydet, sonuc)
            print("Kaydedildi:", kaydet)
            kaydet = None
        goster = sonuc.copy()
        if debug:
            debug_ciz(goster, kutular)
        bilgi_yaz(goster, sayi, fps, mod)
        cv.imshow("Yuz Anonimlestirici", goster)
        c = cv.waitKey(0) & 0xFF
        if c == 27:
            break
        mod, debug = tus_isle(c, mod, debug, sonuc)
    cv.destroyAllWindows()


def tus_isle(c, mod, debug, kare):
    # 1/2/3/4: mod değiştir, d: debug aç/kapa, s: anlık görüntü kaydet
    if ord("1") <= c <= ord("4"):
        mod = MODLAR[c - ord("1")]
    elif c == ord("d"):
        debug = not debug
    elif c == ord("s"):
        os.makedirs(CIKTI_DIZIN, exist_ok=True)
        yol = os.path.join(CIKTI_DIZIN, "anlik_%d.jpg" % int(time.time() * 1000))
        cv.imwrite(yol, kare)
        print("Anlik goruntu:", yol)
    return mod, debug


def video_isle(kaynak, net, mod, esik, kaydet):
    cap = cv.VideoCapture(kaynak)
    if not cap.isOpened():
        sys.exit("Kaynak acilamadi: %s" % kaynak)
    yazici = None
    if kaydet:
        w = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
        h = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
        fps_kaynak = cap.get(cv.CAP_PROP_FPS) or 25
        yazici = cv.VideoWriter(kaydet, cv.VideoWriter_fourcc(*"mp4v"), fps_kaynak, (w, h))

    kamera = isinstance(kaynak, int)
    debug = False
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if kamera:
            frame = cv.flip(frame, 1)  # Kamerada ayna görüntüsü
        t0 = time.perf_counter()
        kutular = yuzleri_bul(frame, net, esik)
        sonuc, sayi = anonimlestir(frame, net, mod, esik, kutular)
        fps = 1.0 / max(time.perf_counter() - t0, 1e-6)
        if yazici is not None:
            yazici.write(sonuc)
        goster = sonuc.copy()
        if debug:
            debug_ciz(goster, kutular)
        bilgi_yaz(goster, sayi, fps, mod)
        cv.imshow("Yuz Anonimlestirici", goster)
        c = cv.waitKey(1) & 0xFF
        if c == 27:
            break
        mod, debug = tus_isle(c, mod, debug, sonuc)

    cap.release()
    if yazici is not None:
        yazici.release()
        print("Video kaydedildi:", kaydet)
    cv.destroyAllWindows()


def test_calistir(net, esik):
    # Pencere açmadan tüm resim ve modlarda dene, video üzerinde ~60 kare işle
    os.makedirs(CIKTI_DIZIN, exist_ok=True)
    resimler = ["kadin.jpg", "surat.jpg"]
    for ad in sorted(os.listdir(RESIM_DIZIN)):
        if ad.lower().endswith(RESIM_UZANTI) and ad not in resimler:
            resimler.append(ad)

    yuzlu_resim = 0
    for ad in resimler:
        src = cv.imread(os.path.join(RESIM_DIZIN, ad))
        if src is None:
            continue
        kutular = yuzleri_bul(src, net, esik)
        if not kutular:
            continue  # Yüz içermeyen resimleri atla
        yuzlu_resim += 1
        for mod in MODLAR:
            sonuc, sayi = anonimlestir(src, net, mod, esik, kutular)
            assert sonuc.shape == src.shape
            assert not np.array_equal(sonuc, src), "%s/%s degismedi" % (ad, mod)
            cv.imwrite(os.path.join(CIKTI_DIZIN, "%s_%s.jpg" % (os.path.splitext(ad)[0], mod)), sonuc)
        print("[resim] %-15s yuz=%d" % (ad, len(kutular)))
    assert yuzlu_resim >= 1, "Hicbir resimde yuz bulunamadi"

    # Video testi: 60 kare işle ve mp4v ile yaz
    video = os.path.join(VIDEO_DIZIN, "man_speak.mp4")
    cap = cv.VideoCapture(video)
    assert cap.isOpened(), "Video acilamadi: %s" % video
    w = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
    fps_kaynak = cap.get(cv.CAP_PROP_FPS) or 25
    cikti_video = os.path.join(CIKTI_DIZIN, "man_speak_bulanik.mp4")
    yazici = cv.VideoWriter(cikti_video, cv.VideoWriter_fourcc(*"mp4v"), fps_kaynak, (w, h))
    kare_sayisi, yuzlu_kare = 0, 0
    t0 = time.perf_counter()
    while kare_sayisi < 60:
        ret, frame = cap.read()
        if not ret:
            break
        sonuc, sayi = anonimlestir(frame, net, "bulanik", esik)
        yazici.write(sonuc)
        kare_sayisi += 1
        yuzlu_kare += sayi > 0
    gecen = time.perf_counter() - t0
    cap.release()
    yazici.release()
    print("[video] man_speak.mp4  kare=%d yuzlu_kare=%d  ort. FPS=%.1f"
          % (kare_sayisi, yuzlu_kare, kare_sayisi / max(gecen, 1e-6)))
    assert yuzlu_kare >= 1, "Videoda yuz bulunamadi"
    print("Yuzlu resim: %d / %d" % (yuzlu_resim, len(resimler)))
    print("Ciktilar:", CIKTI_DIZIN)
    print("OK")


def main():
    parser = argparse.ArgumentParser(description="DNN tabanli yuz anonimlestirici")
    parser.add_argument("--kaynak", default="0", help="0 (webcam), resim yolu veya video yolu")
    parser.add_argument("--mod", default="bulanik", choices=MODLAR)
    parser.add_argument("--esik", type=float, default=0.5, help="Guven esigi (0-1)")
    parser.add_argument("--kaydet", default=None, help="Cikti dosya yolu (resim veya video)")
    parser.add_argument("--test", action="store_true", help="Pencere acmadan otomatik test")
    args = parser.parse_args()

    net = model_yukle()
    if args.test:
        test_calistir(net, args.esik)
        return

    kaynak = args.kaynak
    if kaynak.isdigit():
        video_isle(int(kaynak), net, args.mod, args.esik, args.kaydet)
    elif kaynak.lower().endswith(RESIM_UZANTI):
        resim_isle(kaynak, net, args.mod, args.esik, args.kaydet)
    else:
        video_isle(kaynak, net, args.mod, args.esik, args.kaydet)


if __name__ == "__main__":
    main()
