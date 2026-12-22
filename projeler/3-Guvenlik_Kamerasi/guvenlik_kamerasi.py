import cv2 as cv

KAYNAK = "../../videos/walking2.mp4"
MIN_ALAN = 800
ESIK = 0.5

model_bin = "../../501/Siniflandirma-Nesne_Tanima-Gercek_Zamanli_Nesne_Tanima/MobileNetSSD_deploy.caffemodel"
config_text = "../../501/Siniflandirma-Nesne_Tanima-Gercek_Zamanli_Nesne_Tanima/MobileNetSSD_deploy.prototxt"

objName = [
    "background", "aeroplane", "bicycle", "bird", "boat",
    "bottle", "bus", "car", "cat", "chair", "cow", "diningtable",
    "dog", "horse", "motorbike", "person", "pottedplant",
    "sheep", "sofa", "train", "tvmonitor"]

net = cv.dnn.readNetFromCaffe(config_text, model_bin)
net.setPreferableBackend(cv.dnn.DNN_BACKEND_OPENCV)
net.setPreferableTarget(cv.dnn.DNN_TARGET_CPU)

cap = cv.VideoCapture(KAYNAK)
width = int(cap.get(cv.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv.CAP_PROP_FPS)
if fps < 1:
    fps = 30
fps = int(fps)
print(height, width, fps)

fgbg = cv.createBackgroundSubtractorMOG2(history=500, varThreshold=100)
line = cv.getStructuringElement(cv.MORPH_RECT, (1, 5))

kare = 0
hareket_kare = 0
kisi_kare = 0
foto_no = 0
kayit_no = 0
son_foto = -fps * 3
son_kisi = 0
out = None

while True:
    ret, frame = cap.read()
    if not ret:
        break
    kare = kare + 1
    h, w = frame.shape[:2]

    mask = fgbg.apply(frame)
    mask = cv.morphologyEx(mask, cv.MORPH_OPEN, line)
    contours, hierarchy = cv.findContours(mask, cv.RETR_EXTERNAL, cv.CHAIN_APPROX_SIMPLE)
    toplam = 0
    for c in range(len(contours)):
        area = cv.contourArea(contours[c])
        if area > 150:
            toplam = toplam + area

    kisi = 0
    if toplam > MIN_ALAN:
        hareket_kare = hareket_kare + 1
        blobImage = cv.dnn.blobFromImage(frame, 0.007843, (300, 300), (127.5, 127.5, 127.5), True, False)
        net.setInput(blobImage)
        cvOut = net.forward()

        for detection in cvOut[0, 0, :, :]:
            score = float(detection[2])
            objIndex = int(detection[1])
            if score > ESIK and objName[objIndex] == "person":
                kisi = kisi + 1
                left = int(detection[3] * w)
                top = int(detection[4] * h)
                right = int(detection[5] * w)
                bottom = int(detection[6] * h)
                cv.rectangle(frame, (left, top), (right, bottom), (0, 0, 255), 2)
                cv.putText(frame, "score:%.2f,%s" % (score, objName[objIndex]), (left, top - 5), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

        t, _ = net.getPerfProfile()
        ssd_fps = 1000 / (t * 1000 / cv.getTickFrequency())
        cv.putText(frame, "FPS: %.2f" % ssd_fps, (10, h - 15), cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    if kisi > 0:
        kisi_kare = kisi_kare + 1
        son_kisi = kare
        cv.rectangle(frame, (0, 0), (w, 40), (0, 0, 255), -1)
        cv.putText(frame, "ALARM: Kisi var (%d)" % kisi, (10, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    if kisi == 0 and toplam > MIN_ALAN:
        cv.putText(frame, "Hareket var", (10, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 165, 255), 2)
    if kisi == 0 and toplam <= MIN_ALAN:
        cv.putText(frame, "Sakin", (10, 28), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

    if kisi > 0 and kare - son_foto >= fps * 3:
        son_foto = kare
        foto_no = foto_no + 1
        cv.imwrite("olay_%d.jpg" % foto_no, frame)
        with open("olay_kaydi.txt", "a") as f:
            f.write("kare: %d, kisi sayisi: %d, foto: olay_%d.jpg\n" % (kare, kisi, foto_no))

    if kisi > 0 and out is None:
        kayit_no = kayit_no + 1
        out = cv.VideoWriter("kayit_%d.mp4" % kayit_no, cv.VideoWriter_fourcc('m', 'p', '4', 'v'), fps, (w, h), True)

    if out is not None:
        out.write(frame)
        if kare - son_kisi > fps * 3:
            out.release()
            out = None

    cv.imshow("mask", mask)
    cv.imshow("guvenlik-kamerasi", frame)
    k = cv.waitKey(10) & 0xff
    if k == 27:
        break

if out is not None:
    out.release()
cap.release()
cv.destroyAllWindows()

print("Islenen kare:", kare)
print("Hareketli kare:", hareket_kare)
print("Kisi tespit edilen kare:", kisi_kare)
print("Kaydedilen fotograf:", foto_no)
print("Video kaydi:", kayit_no)
