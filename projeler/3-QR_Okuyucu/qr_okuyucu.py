import cv2 as cv
import numpy as np

KAYNAK = 0
DOSYA = "okunanlar.txt"

qrcoder = cv.QRCodeDetector()
gorulenler = []


def qr_bul(frame):
    gray = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    data, points, straight_qrcode = qrcoder.detectAndDecode(gray)

    result = np.copy(frame)
    if points is not None:
        if data != "":
            renk = (0, 255, 0)
            yazi = data
        else:
            renk = (0, 0, 255)
            yazi = "okunamadi"
        if len(yazi) > 40:
            yazi = yazi[:40] + "..."

        cv.drawContours(result, [np.int32(points)], 0, renk, 2)
        x = int(points[0][0][0])
        y = int(points[0][0][1]) - 10
        if y < 20:
            y = 20
        cv.putText(result, yazi, (x, y), cv.FONT_HERSHEY_SIMPLEX, 0.6, renk, 2)
    return result, data


def kaydet(data):
    if data != "" and data not in gorulenler:
        gorulenler.append(data)
        print("%d. QR kod: %s" % (len(gorulenler), data))
        with open(DOSYA, "a") as f:
            f.write("%d - %s\n" % (len(gorulenler), data))


if KAYNAK != 0 and (KAYNAK[-4:] == ".png" or KAYNAK[-4:] == ".jpg"):
    src = cv.imread(KAYNAK)
    if src is None:
        print("Resim okunamadi:", KAYNAK)
    else:
        result, data = qr_bul(src)
        kaydet(data)
        if data == "":
            print("QR kod okunamadi")
        cv.imshow("QR Okuyucu", result)
        cv.waitKey(0)
        cv.destroyAllWindows()
else:
    capture = cv.VideoCapture(KAYNAK)
    sayac = 1
    while True:
        ret, frame = capture.read()
        if ret != True:
            break

        result, data = qr_bul(frame)
        kaydet(data)

        cv.putText(result, "Okunan: %d  [c] kaydet [ESC] cikis" % len(gorulenler),
                   (10, result.shape[0] - 10), cv.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv.imshow("QR Okuyucu", result)

        k = cv.waitKey(10) & 0xff
        if k == 27:
            break
        if k == ord('c'):
            cv.imwrite("kayit_%d.png" % sayac, result)
            print("Kaydedildi: kayit_%d.png" % sayac)
            sayac = sayac + 1

    capture.release()
    cv.destroyAllWindows()
