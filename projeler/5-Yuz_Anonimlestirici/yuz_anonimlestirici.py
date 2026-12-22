import cv2 as cv
import numpy as np

KAYNAK = 0
MOD = 1
ESIK = 0.5
KAYDET = False

model_bin = "../../501/Yuz_Algilama/res10_300x300_ssd_iter_140000.caffemodel"
config_text = "../../501/Yuz_Algilama/deploy.prototxt.txt"

net = cv.dnn.readNetFromCaffe(config_text, model_bin)
net.setPreferableBackend(cv.dnn.DNN_BACKEND_OPENCV)
net.setPreferableTarget(cv.dnn.DNN_TARGET_CPU)

mod_adlari = ["Bulanik", "Piksel", "Siyah"]


def yuz_gizle(image):
    h, w = image.shape[:2]
    blobImage = cv.dnn.blobFromImage(image, 1.0, (300, 300), [104, 177, 123], False, False)
    net.setInput(blobImage)
    cvOut = net.forward()

    sayi = 0
    for detection in cvOut[0, 0, :, :]:
        score = float(detection[2])
        if score > ESIK:
            left = int(detection[3] * w)
            top = int(detection[4] * h)
            right = int(detection[5] * w)
            bottom = int(detection[6] * h)

            if left < 0:
                left = 0
            if top < 0:
                top = 0
            if right > w:
                right = w
            if bottom > h:
                bottom = h
            if right - left > 1 and bottom - top > 1:
                sayi = sayi + 1

                roi = image[top:bottom, left:right, :]
                yw = right - left
                yh = bottom - top

                if MOD == 1:
                    k = yw // 3
                    if k % 2 == 0:
                        k = k + 1
                    image[top:bottom, left:right, :] = cv.GaussianBlur(roi, (k, k), 0)
                if MOD == 2:
                    kucuk = cv.resize(roi, (8, 8))
                    image[top:bottom, left:right, :] = cv.resize(kucuk, (yw, yh))
                if MOD == 3:
                    cv.rectangle(image, (left, top), (right, bottom), (0, 0, 0), -1)

    t, _ = net.getPerfProfile()
    fps = 1000 / (t * 1000 / cv.getTickFrequency())
    cv.putText(image, "Yuz: %d  FPS: %.2f  Mod: %d" % (sayi, fps, MOD), (10, 25),
               cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return image


def panel_ekle(image):
    y = image.shape[0]
    pencere = np.zeros((y + 105, image.shape[1], 3), np.uint8)
    pencere[0:y, :] = image
    cv.putText(pencere, "Mod:", (10, y + 30), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    if resim:
        cv.putText(pencere, str(MOD) + " " + mod_adlari[MOD - 1], (70, y + 30), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        cv.putText(pencere, "Herhangi bir tus: Cikis", (10, y + 60), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    else:
        for i in range(3):
            renk = (255, 255, 255)
            if i + 1 == MOD:
                renk = (0, 255, 0)
            cv.putText(pencere, str(i + 1) + " " + mod_adlari[i], (70 + i * 130, y + 30), cv.FONT_HERSHEY_SIMPLEX, 0.6, renk, 2)
        cv.putText(pencere, "C: Kaydet   ESC: Cikis", (10, y + 60), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
    cv.putText(pencere, "Kaynak: %s   Esik: %.2f" % (kaynak_adi, ESIK), (10, y + 90), cv.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    return pencere


resim = False
if KAYNAK != 0:
    if KAYNAK[-4:] == ".jpg" or KAYNAK[-4:] == ".png":
        resim = True

kaynak_adi = "Webcam"
if KAYNAK != 0:
    kaynak_adi = "Video"
if resim:
    kaynak_adi = "Resim"

if resim:
    src = cv.imread(KAYNAK)
    dst = yuz_gizle(src.copy())
    cv.imshow("Yuz Anonimlestirici", panel_ekle(dst))
    cv.waitKey(0)
    if KAYDET:
        cv.imwrite("anonim.jpg", dst)
        print("Kaydedildi: anonim.jpg")
else:
    cap = cv.VideoCapture(KAYNAK)
    out = None
    if KAYDET:
        width = cap.get(cv.CAP_PROP_FRAME_WIDTH)
        height = cap.get(cv.CAP_PROP_FRAME_HEIGHT)
        fps_video = cap.get(cv.CAP_PROP_FPS)
        if fps_video == 0:
            fps_video = 25
        out = cv.VideoWriter("anonim.mp4", cv.VideoWriter_fourcc('m', 'p', '4', 'v'),
                             fps_video, (int(width), int(height)), True)

    n = 0
    while True:
        ret, frame = cap.read()
        if ret is False:
            break
        if KAYNAK == 0:
            frame = cv.flip(frame, 1)

        dst = yuz_gizle(frame)
        if out is not None:
            out.write(dst)
        cv.imshow("Yuz Anonimlestirici", panel_ekle(dst))

        k = cv.waitKey(10) & 0xff
        if k == 27:
            break
        if k == ord('1'):
            MOD = 1
        if k == ord('2'):
            MOD = 2
        if k == ord('3'):
            MOD = 3
        if k == ord('c'):
            n = n + 1
            cv.imwrite("kayit_%d.jpg" % n, dst)
            print("Kaydedildi: kayit_%d.jpg" % n)

    cap.release()
    if out is not None:
        out.release()
        print("Kaydedildi: anonim.mp4")

cv.destroyAllWindows()
