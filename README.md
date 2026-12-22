# OpenCV ile Görüntü İşleme Projeleri

Python ve OpenCV ile yaptığım altı küçük uygulama. Fotoğraf düzenlemeden QR okumaya, hareket algılayan bir güvenlik kamerasından webcam ile oynanan bir oyuna kadar her proje görüntü işlemenin farklı bir konusunu kullanıyor.

<p>
  <img src="sunum/gorseller/foto_panel.jpg" width="100%">
</p>
<p>
  <img src="sunum/gorseller/guvenlik_alarm.jpg" width="32%">
  <img src="sunum/gorseller/sanal_2.jpg" width="32%">
  <img src="sunum/gorseller/oyun_oyun.jpg" width="32%">
</p>

## Projeler

| No | Proje | Ne yapar | Klasör |
|----|-------|----------|--------|
| 1 | Foto Editör | Klavyeyle parlaklık, kontrast, filtre ve efekt uygular | [1-Foto_Editor](projeler/1-Foto_Editor) |
| 2 | QR Okuyucu | Kamera, video veya resimden QR kod okur ve kaydeder | [2-QR_Okuyucu](projeler/2-QR_Okuyucu) |
| 3 | Güvenlik Kamerası | Hareketi algılar, kişi görünce alarm verir, fotoğraf ve video kaydeder | [3-Guvenlik_Kamerasi](projeler/3-Guvenlik_Kamerasi) |
| 4 | Sanal Arka Plan | GrabCut ile kişiyi ayırıp arka planı değiştirir | [4-Sanal_Arka_Plan](projeler/4-Sanal_Arka_Plan) |
| 5 | Yüz Anonimleştirici | DNN ile yüzleri bulup bulanıklaştırır, pikselleştirir ya da karartır | [5-Yuz_Anonimlestirici](projeler/5-Yuz_Anonimlestirici) |
| 6 | Kafa Oyunu | Webcam'de yüz kutusuyla düşen bombalardan kaçılan oyun | [6-Kafa_Oyunu](projeler/6-Kafa_Oyunu) |

## Kurulum

Python 3 gerekiyor. Kütüphaneler:

```bash
pip install opencv-python numpy matplotlib
```

Matplotlib sadece Foto Editör'deki histogram için kullanılıyor. Hazır DNN modelleri depoda var, ayrıca indirmeye gerek yok:

- `501/Siniflandirma-Nesne_Tanima-Gercek_Zamanli_Nesne_Tanima/MobileNetSSD_deploy.*` (Güvenlik Kamerası, kişi tespiti)
- `501/Yuz_Algilama/res10_300x300_ssd_iter_140000.caffemodel` ve `deploy.prototxt.txt` (Yüz Anonimleştirici ve Kafa Oyunu, yüz tespiti)

Örnek resimler `images/`, örnek videolar `videos/` klasöründe.

## Çalıştırma

Dosya yolları göreli yazıldığı için (`../../images/...`, `../../501/...`) her script kendi klasöründen çalıştırılmalı:

```bash
cd projeler/1-Foto_Editor
python foto_editor.py
```

PyCharm'da dosyaya sağ tıklayıp çalıştırınca çalışma klasörü zaten dosyanın klasörü oluyor.

Ayarlar her dosyanın en üstündeki değişkenlerde (`KAYNAK`, `ESIK`, `RESIM` gibi). Kaynak değiştirmek için oradaki değeri değiştirmek yeterli. `KAYNAK = 0` webcam demek; yerine bir video ya da resim yolu yazılabilir. Programların kaydettiği dosyalar (`kayit_N.jpg` vb.) scriptin kendi klasörüne yazılır.

---

## 1. Foto Editör

Klavyeyle kontrol edilen basit bir fotoğraf düzenleyici. Solda orijinal resim, sağda düzenlenmiş hali yan yana durur. Pencerenin altındaki panelde hangi tuşun ne yaptığı ve seçili mod görünür.

<img src="sunum/gorseller/foto_panel.jpg" width="100%">

*Histogram eşitleme modu (3). Seçili mod panelde yeşil yazılır, geçerli ayarlar sonucun üstünde.*

**Nasıl çalışıyor**

1. Resim okunur, 800 pikselden genişse küçültülür.
2. Parlaklık ve kontrast `convertScaleAbs` ile uygulanır.
3. İstenirse bilateral filtre, Gauss bulanıklık (0-3 seviye) ve `filter2D` ile keskinleştirme eklenir.
4. Seçilen mod uygulanır: normal, gri, histogram eşitleme (`equalizeHist`), Canny (eşikler 100 ve 300), Sobel (x ve y gradyanlarının toplamı) ya da karakalem (gri resim, tersinin bulanık haline bölünür).
5. `h` tuşuyla sonucun B/G/R histogramı Matplotlib ile çizilir.

**Ayarlar**

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `RESIM` | `"../../images/manzara.jpg"` | Düzenlenecek resim |
| `MAKS_GENISLIK` | `800` | Bundan geniş resimler bu genişliğe küçültülür |

**Tuşlar**

| Tuş | İşlev |
|-----|-------|
| `1`-`6` | Mod: normal, gri, eşitleme, canny, sobel, karakalem |
| `w` / `s` | Parlaklık +10 / -10 |
| `e` / `d` | Kontrast +0.1 / -0.1 |
| `b` | Bulanıklık seviyesi (0, 1, 2, 3 arasında döner) |
| `k` | Keskinleştirme aç/kapat |
| `f` | Bilateral filtre aç/kapat |
| `h` | Histogram göster |
| `r` | Tüm ayarları sıfırla |
| `c` | Sonucu kaydet |
| `ESC` | Çıkış |

**Çıktı:** `kayit_1.jpg`, `kayit_2.jpg`, ... (sadece düzenlenmiş resim).

<p>
  <img src="sunum/gorseller/foto_karakalem.jpg" width="49%">
  <img src="sunum/gorseller/foto_canny.jpg" width="49%">
</p>

*Solda karakalem (6), sağda Canny (4).*

---

## 2. QR Okuyucu

Kamera, video ya da tek bir resim üzerinden QR kod bulup içindeki veriyi okur.

<table>
  <tr>
    <td width="40%"><img src="sunum/gorseller/qr_resim.jpg"></td>
    <td width="60%"><img src="sunum/gorseller/qr_video.jpg"></td>
  </tr>
  <tr>
    <td>Resim modu: kod okundu, çerçeve yeşil</td>
    <td>Video modu: eğik duran kod da okunuyor, altta okunan kod sayısı</td>
  </tr>
</table>

**Nasıl çalışıyor**

1. `KAYNAK` değeri `.png` ya da `.jpg` ile bitiyorsa resim modu, değilse kamera/video modu açılır.
2. Kare griye çevrilir, `QRCodeDetector.detectAndDecode` kodu bulup veriyi çözer.
3. Kodun etrafına çerçeve çizilir: okunduysa yeşil, bulunduysa ama okunamadıysa kırmızı (`okunamadi`).
4. Veri kodun üstüne yazılır, 40 karakterden uzunsa kısaltılır.
5. Yeni okunan her veri konsola ve sıra numarasıyla `okunanlar.txt` dosyasına eklenir. Aynı veri ikinci kez yazılmaz.

**Ayarlar**

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `KAYNAK` | `0` | `0` webcam, video yolu ya da `.png`/`.jpg` resim yolu (örn. `"../../images/qr.png"`) |
| `DOSYA` | `"okunanlar.txt"` | Okunan verilerin yazıldığı dosya |

**Tuşlar (kamera / video)**

| Tuş | İşlev |
|-----|-------|
| `c` | Anlık görüntüyü kaydet |
| `ESC` | Çıkış |

Resim modunda sonuç gösterilir, herhangi bir tuşa basınca kapanır.

**Çıktı:** `okunanlar.txt`, `kayit_1.png`, `kayit_2.png`, ...

**Sınırlama:** Bir karede sadece bir QR kod okunuyor (`detectAndDecode` tek kod döndürüyor).

---

## 3. Güvenlik Kamerası

Hareketi algılayan, görüntüde kişi varsa alarm veren ve olayı fotoğraf, video ve metin olarak kaydeden basit bir güvenlik kamerası.

<img src="sunum/gorseller/guvenlik_alarm.jpg" width="100%">

*Alarm: dört kişi tespit edildi, skorlar kutuların üstünde.*

**Nasıl çalışıyor**

1. MOG2 arka plan çıkarma ve `MORPH_OPEN` ile hareket maskesi çıkarılır.
2. 150 pikselden büyük konturların toplam alanı `MIN_ALAN` değerini geçerse kare hareketli sayılır.
3. Sadece hareketli karelerde MobileNetSSD modeli çalışır. Hareket yokken model hiç çağrılmadığı için işlemci boşuna yorulmaz.
4. Skoru `ESIK` üstünde `person` varsa kutu çizilir ve üstte kırmızı "ALARM" bandı çıkar. Hareket var ama kişi yoksa "Hareket var", hiçbiri yoksa "Sakin" yazar.
5. Alarm sırasında en az 3 saniye arayla fotoğraf çekilir ve `olay_kaydi.txt` dosyasına yazılır. Aynı anda video kaydı başlar, kişi 3 saniye görünmezse kayıt kapanır.
6. Program kapanınca işlenen kare, hareketli kare, kişi görülen kare, fotoğraf ve video sayıları konsola yazdırılır.

**Ayarlar**

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `KAYNAK` | `"../../videos/walking2.mp4"` | Video yolu, webcam için `0` |
| `MIN_ALAN` | `800` | Hareket sayılması için gereken toplam kontur alanı (piksel) |
| `ESIK` | `0.5` | Kişi tespiti için en düşük skor |

**Tuşlar:** `ESC` çıkış.

**Çıktı:** `olay_1.jpg`, `olay_2.jpg`, ...; `olay_kaydi.txt`; `kayit_1.mp4`, `kayit_2.mp4`, ...

<table>
  <tr>
    <td width="50%"><img src="sunum/gorseller/guvenlik_maske.jpg"></td>
    <td width="50%"><img src="sunum/gorseller/guvenlik_hareket.jpg"></td>
  </tr>
  <tr>
    <td>Aynı karenin hareket maskesi (MOG2 + açma)</td>
    <td>Hareket var ama eşiği geçen kişi yok</td>
  </tr>
</table>

`walking2.mp4` ile denediğimde 734 karenin 605'inde hareket bulundu, 397 karede kişi tespit edildi; 9 fotoğraf ve 1 video kaydedildi.

---

## 4. Sanal Arka Plan

Resimdeki kişiyi GrabCut ile arka plandan ayırıp arka planı dört farklı şekilde değiştirir.

<p>
  <img src="sunum/gorseller/sanal_1.jpg" width="49%">
  <img src="sunum/gorseller/sanal_2.jpg" width="49%">
</p>

*Solda yeni arka plan (`cicek.jpg`), sağda portre modu (arka plan bulanık).*

**Nasıl çalışıyor**

1. Resim 1000 pikselden genişse küçültülür.
2. Açılan pencerede fare ile kişiyi içine alan dikdörtgen seçilir (`selectROI`), Enter ya da Space ile onaylanır. Seçim yapılmazsa tüm resim kullanılır.
3. `grabCut` dikdörtgen modunda çalışır. Kesin ve muhtemel ön plan beyaz yapılır, kenarlar `dilate` ve Gauss ile yumuşatılır.
4. Alfa harmanlama ile kişi orijinal resimden, gerisi yeni arka plandan alınır.
5. Dört sonuç bir kez hesaplanır, tuşla aralarında geçilir. Maske ayrı bir pencerede görünür.

**Ayarlar**

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `RESIM` | `"../../images/kadin.jpg"` | Kişinin olduğu resim |
| `ARKA_PLAN` | `"../../images/cicek.jpg"` | Yeni arka plan resmi |
| `ITERASYON` | `5` | GrabCut iterasyon sayısı |

**Tuşlar**

| Tuş | İşlev |
|-----|-------|
| `1` | Yeni arka plan |
| `2` | Portre modu (bulanık arka plan) |
| `3` | Gri arka plan, kişi renkli |
| `4` | Siyah arka plan |
| `c` | Seçili sonucu kaydet |
| `ESC` | Çıkış |

**Çıktı:** `kayit_1.jpg`, `kayit_2.jpg`, ...

<p>
  <img src="sunum/gorseller/sanal_3.jpg" width="49%">
  <img src="sunum/gorseller/sanal_4.jpg" width="49%">
</p>

*Solda gri arka plan, sağda siyah arka plan.*

**Sınırlama:** GrabCut, kişinin resim kenarına değen kısımlarını (omuz, ceket) bazen arka plan sayıyor. Siyah arka planlı örnekte alttaki ceketin kesilmesi bundan.

---

## 5. Yüz Anonimleştirici

Webcam, video ya da resimdeki yüzleri DNN ile bulur ve sadece yüz bölgesini gizler. Pencerenin altındaki panelde modlar, tuşlar, kaynak ve eşik değeri yazar.

<table>
  <tr>
    <td width="57%"><img src="sunum/gorseller/yuz_panel_video.jpg"></td>
    <td width="43%"><img src="sunum/gorseller/yuz_panel_resim.jpg"></td>
  </tr>
  <tr>
    <td>Mod 2 (piksel), seçili mod panelde yeşil</td>
    <td>Resim modu, mod 1 (bulanık)</td>
  </tr>
</table>

**Nasıl çalışıyor**

1. res10_300x300 SSD yüz modeli (Caffe) yüklenir, OpenCV üzerinde CPU ile çalışır.
2. Kare 300x300 blob'a çevrilir, skoru `ESIK` üstündeki tüm yüzler alınır.
3. Koordinatlar resim sınırına kırpılır ve yüz bölgesi (ROI) kesilir.
4. Mod 1: Gauss bulanıklık (çekirdek yaklaşık yüz genişliği / 3). Mod 2: yüz 8x8'e küçültülüp geri büyütülür. Mod 3: siyah kutu.
5. Sol üste yüz sayısı, FPS ve mod yazılır. Webcam görüntüsü ayna gibi çevrilir.

**Ayarlar**

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `KAYNAK` | `0` | `0` webcam, video yolu (örn. `"../../videos/man_speak.mp4"`) ya da `.jpg`/`.png` resim yolu |
| `MOD` | `1` | Başlangıç modu: 1 bulanık, 2 piksel, 3 siyah |
| `ESIK` | `0.5` | Yüz tespiti için en düşük skor |
| `KAYDET` | `False` | `True` olursa sonuç `anonim.jpg` ya da `anonim.mp4` olarak kaydedilir |

**Tuşlar (webcam / video)**

| Tuş | İşlev |
|-----|-------|
| `1` / `2` / `3` | Bulanık / piksel / siyah |
| `c` | Anlık görüntüyü kaydet |
| `ESC` | Çıkış |

Resim modunda mod `MOD` değişkeninden alınır, herhangi bir tuşa basınca program kapanır.

**Çıktı:** `kayit_1.jpg`, `kayit_2.jpg`, ...; `KAYDET = True` ise `anonim.jpg` (resim) ya da `anonim.mp4` (webcam/video).

<p>
  <img src="sunum/gorseller/yuz_video_bulanik.jpg" width="49%">
  <img src="sunum/gorseller/yuz_siyah.jpg" width="30%">
</p>

*Solda video, mod 1 (bulanık); sağda resim, mod 3 (siyah kutu).*

---

## 6. Kafa Oyunu

Webcam ile kafayla oynanan bir oyun. Ekrandaki yeşil yüz kutusu oyuncu: kafanı oynatarak yukarıdan düşen bombalardan kaçıyor, altınları topluyorsun.

<p>
  <img src="sunum/gorseller/oyun_oyun.jpg" width="100%">
</p>

*Bomba çarptı: kırmızı çerçeve ve can 2'ye düştü.*

**Nasıl çalışıyor**

1. Webcam görüntüsü aynalanır ve `PENCERE_GENISLIK` genişliğine getirilir. res10 SSD modeliyle skoru en yüksek yüz bulunur.
2. Belli aralıklarla rastgele bomba (%80) ya da altın (%20) düşer.
3. Bomba yüz kutusuna değerse 1 can gider ve ekranın etrafında kısa süre kırmızı çerçeve çıkar. Altın 5 puan, aşağıdan kaçırılan her bomba 1 puan.
4. Seviye = puan // 20 + 1. Seviye arttıkça nesneler hızlanır ve daha sık düşer (düşme aralığı her seviyede 4 kare azalır, en düşük 8 kare).
5. Yüz bulunamazsa nesneler durur, oyun beklemeye geçer. Can bitince oyun biter, puan ve seviye `skorlar.txt` dosyasına eklenir.

Oyunun üç ekranı var: başlangıç, oyun ve oyun bitti. Rekor program açık kaldığı sürece tutulur.

**Ayarlar**

| Değişken | Varsayılan | Açıklama |
|----------|------------|----------|
| `KAYNAK` | `0` | Webcam (video yolu da verilebilir) |
| `ESIK` | `0.5` | Yüz tespiti için en düşük skor |
| `BASLANGIC_CAN` | `3` | Başlangıç canı |
| `BASLANGIC_HIZ` | `4` | Nesnelerin başlangıç düşme hızı (piksel/kare) |
| `BASLANGIC_ARALIK` | `30` | 1. seviyede iki nesne arasındaki kare sayısı |
| `PENCERE_GENISLIK` | `800` | Oyun penceresinin genişliği |

**Tuşlar**

| Tuş | İşlev |
|-----|-------|
| `SPACE` | Başlangıç ekranından oyunu başlat |
| `r` | Oyun bitince tekrar oyna |
| `c` | Anlık görüntüyü kaydet |
| `ESC` | Çıkış |

**Çıktı:** `skorlar.txt`; `kayit_1.jpg`, `kayit_2.jpg`, ...

<p>
  <img src="sunum/gorseller/oyun_baslangic.jpg" width="49%">
  <img src="sunum/gorseller/oyun_bitti.jpg" width="49%">
</p>

*Solda başlangıç ekranı (kurallar ve yüz durumu), sağda oyun bitti ekranı.*

---

## Klasör yapısı

```
opencv/
├── projeler/
│   ├── 1-Foto_Editor/foto_editor.py
│   ├── 2-QR_Okuyucu/qr_okuyucu.py
│   ├── 3-Guvenlik_Kamerasi/guvenlik_kamerasi.py
│   ├── 4-Sanal_Arka_Plan/sanal_arka_plan.py
│   ├── 5-Yuz_Anonimlestirici/yuz_anonimlestirici.py
│   └── 6-Kafa_Oyunu/kafa_oyunu.py
├── images/          örnek resimler
├── videos/          örnek videolar
├── sunum/           proje sunumu (HTML, PDF) ve ekran görüntüleri
├── Sertifikalar/    kurs sertifikaları
└── 201/ 301/ 401/ 501/   öğrenim dosyaları (501'de DNN modelleri de var)
```

## Sunum

Projelerin anlatıldığı sunum: [sunum/OpenCV_Projeler_Sunumu.pdf](sunum/OpenCV_Projeler_Sunumu.pdf)
