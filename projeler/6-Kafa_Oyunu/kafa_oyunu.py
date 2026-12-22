import cv2 as cv
import numpy as np

KAYNAK = 0
ESIK = 0.5
BASLANGIC_CAN = 3
BASLANGIC_HIZ = 4
BASLANGIC_ARALIK = 30
PENCERE_GENISLIK = 800

model_bin = "../../501/Yuz_Algilama/res10_300x300_ssd_iter_140000.caffemodel"
config_text = "../../501/Yuz_Algilama/deploy.prototxt.txt"

net = cv.dnn.readNetFromCaffe(config_text, model_bin)
net.setPreferableBackend(cv.dnn.DNN_BACKEND_OPENCV)
net.setPreferableTarget(cv.dnn.DNN_TARGET_CPU)

font = cv.FONT_HERSHEY_SIMPLEX


def yuz_bul(image):
    h, w = image.shape[:2]
    blobImage = cv.dnn.blobFromImage(image, 1.0, (300, 300), [104, 177, 123], False, False)
    net.setInput(blobImage)
    cvOut = net.forward()

    en_iyi = ESIK
    yuz = None
    for detection in cvOut[0, 0, :, :]:
        score = float(detection[2])
        if score > en_iyi:
            en_iyi = score
            left = int(detection[3] * w)
            top = int(detection[4] * h)
            right = int(detection[5] * w)
            bottom = int(detection[6] * h)
            yuz = [left, top, right, bottom]
    return yuz


def karart(image, y1, y2, oran):
    roi = image[y1:y2, :, :]
    image[y1:y2, :, :] = (roi * oran).astype(np.uint8)


def ciz_hud(image):
    w = image.shape[1]
    karart(image, 0, 50, 0.35)
    cv.putText(image, "Puan: %d" % puan, (15, 35), font, 0.9, (255, 255, 255), 2)
    cv.putText(image, "Seviye: %d" % seviye, (w // 2 + 20, 35), font, 0.9, (0, 255, 255), 2)
    cv.putText(image, "Rekor: %d" % rekor, (w - 170, 35), font, 0.9, (0, 215, 255), 2)
    cv.putText(image, "Can:", (190, 35), font, 0.9, (255, 255, 255), 2)
    for i in range(can):
        cv.circle(image, (280 + i * 28, 26), 10, (0, 0, 255), -1, cv.LINE_AA)


def ciz_nesne(image, nes):
    x, y, r = nes[0], nes[1], nes[2]
    if nes[4] == "bomba":
        cv.line(image, (x, y - r), (x + r // 2, y - r - 10), (200, 200, 200), 2)
        cv.circle(image, (x + r // 2, y - r - 10), 4, (0, 165, 255), -1)
        cv.circle(image, (x, y), r, (0, 0, 220), -1, cv.LINE_AA)
        cv.circle(image, (x, y), r // 3, (30, 30, 30), -1, cv.LINE_AA)
    else:
        cv.circle(image, (x, y), r, (0, 215, 255), -1, cv.LINE_AA)
        cv.circle(image, (x, y), r, (0, 140, 200), 3, cv.LINE_AA)
        cv.putText(image, "$", (x - 8, y + 9), font, 0.7, (0, 120, 180), 2)


cap = cv.VideoCapture(KAYNAK)
durum = "baslangic"
puan = 0
can = BASLANGIC_CAN
seviye = 1
rekor = 0
nesneler = []
sayac = 0
vurus = 0
n = 0

while True:
    ret, frame = cap.read()
    if ret is False:
        break
    if KAYNAK == 0:
        frame = cv.flip(frame, 1)
    h, w = frame.shape[:2]
    frame = cv.resize(frame, (PENCERE_GENISLIK, int(h * PENCERE_GENISLIK / w)))
    h, w = frame.shape[:2]

    yuz = yuz_bul(frame)

    if durum == "oyun":
        seviye = puan // 20 + 1
        if yuz is not None:
            cv.rectangle(frame, (yuz[0], yuz[1]), (yuz[2], yuz[3]), (0, 255, 0), 3)
        if yuz is None:
            cv.putText(frame, "Yuz bulunamadi", (w // 2 - 140, h // 2), font, 1.1, (0, 0, 255), 3)
        else:
            sayac = sayac + 1
            aralik = BASLANGIC_ARALIK - (seviye - 1) * 4
            if aralik < 8:
                aralik = 8
            if sayac >= aralik:
                sayac = 0
                tur = "bomba"
                if np.random.randint(0, 10) < 2:
                    tur = "altin"
                boyut = np.random.randint(18, 32)
                x = np.random.randint(boyut, w - boyut)
                hiz = BASLANGIC_HIZ + seviye + np.random.randint(0, 3)
                nesneler.append([x, -boyut, boyut, hiz, tur])

            left, top, right, bottom = yuz
            yeni = []
            for nes in nesneler:
                nes[1] = nes[1] + nes[3]
                r = nes[2]
                carpti = nes[0] > left - r and nes[0] < right + r and nes[1] > top - r and nes[1] < bottom + r
                if carpti:
                    if nes[4] == "bomba":
                        can = can - 1
                        vurus = 8
                    else:
                        puan = puan + 5
                else:
                    if nes[1] - r > h:
                        if nes[4] == "bomba":
                            puan = puan + 1
                    else:
                        yeni.append(nes)
            nesneler = yeni

            if can <= 0:
                durum = "bitti"
                if puan > rekor:
                    rekor = puan
                with open("skorlar.txt", "a") as f:
                    f.write("puan: %d, seviye: %d\n" % (puan, seviye))

        for nes in nesneler:
            ciz_nesne(frame, nes)
        if vurus > 0:
            vurus = vurus - 1
            cv.rectangle(frame, (0, 0), (w - 1, h - 1), (0, 0, 255), 15)
        ciz_hud(frame)

    if durum == "baslangic":
        karart(frame, 0, h, 0.45)
        cv.putText(frame, "KAFA OYUNU", (w // 2 - 170, 110), font, 1.8, (0, 255, 255), 4)
        cv.putText(frame, "Kafani oynatarak bombalardan kac", (w // 2 - 260, 190), font, 0.85, (255, 255, 255), 2)
        cv.circle(frame, (w // 2 - 230, 240), 14, (0, 0, 220), -1)
        cv.putText(frame, "Bomba: -1 can, kacarsan +1 puan", (w // 2 - 200, 250), font, 0.75, (255, 255, 255), 2)
        cv.circle(frame, (w // 2 - 230, 290), 14, (0, 215, 255), -1)
        cv.putText(frame, "Altin: +5 puan", (w // 2 - 200, 300), font, 0.75, (255, 255, 255), 2)
        if yuz is None:
            cv.putText(frame, "Yuz bulunamadi", (w // 2 - 120, 360), font, 0.9, (0, 0, 255), 2)
        else:
            cv.putText(frame, "Yuz bulundu", (w // 2 - 100, 360), font, 0.9, (0, 255, 0), 2)
        cv.putText(frame, "Baslamak icin SPACE", (w // 2 - 190, h - 50), font, 1.1, (0, 255, 0), 3)

    if durum == "bitti":
        karart(frame, 0, h, 0.35)
        cv.putText(frame, "OYUN BITTI", (w // 2 - 190, h // 2 - 70), font, 2, (0, 0, 255), 5)
        cv.putText(frame, "Puan: %d" % puan, (w // 2 - 90, h // 2), font, 1.2, (255, 255, 255), 3)
        cv.putText(frame, "Rekor: %d" % rekor, (w // 2 - 95, h // 2 + 50), font, 1.2, (0, 215, 255), 3)
        cv.putText(frame, "Tekrar: R  Cikis: ESC", (w // 2 - 190, h // 2 + 120), font, 1, (0, 255, 0), 2)

    cv.imshow("Kafa Oyunu", frame)

    k = cv.waitKey(1) & 0xff
    if k == 27:
        break
    if k == 32 and durum == "baslangic":
        durum = "oyun"
    if k == ord('r') and durum == "bitti":
        puan = 0
        can = BASLANGIC_CAN
        seviye = 1
        nesneler = []
        sayac = 0
        vurus = 0
        durum = "oyun"
    if k == ord('c'):
        n = n + 1
        cv.imwrite("kayit_%d.jpg" % n, frame)
        print("Kaydedildi: kayit_%d.jpg" % n)

cap.release()
cv.destroyAllWindows()
