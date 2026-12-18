# 7 - Sanal Arka Plan

Resimdeki kişiyi GrabCut ile arka plandan ayırır ve arka planı değiştirir. Fare ile kişiyi içine alan dikdörtgeni seçersiniz. Maske bir kez hesaplanır, sonra dört sonuç arasında tuşla geçilir:

1. Yeni arka plan (`ARKA_PLAN` resmi)
2. Portre modu (arka plan resmin kendisinin bulanık hali)
3. Renkli kişi, gri arka plan
4. Sadece kişi, siyah arka plan

Ekranda solda orijinal, sağda sonuç görünür. Ayrı bir pencerede maske gösterilir.

## Nasıl çalıştırılır

Betik kendi klasöründen çalıştırılmalı (PyCharm böyle çalıştırır), çünkü resim yolları göreli: `python sanal_arka_plan.py`

1. Açılan pencerede fare ile kişiyi içine alan dikdörtgeni çizin.
2. ENTER ya da SPACE ile onaylayın. GrabCut birkaç saniye sürebilir.

## Ayarlar

Ayarlar dosyanın başındaki değişkenlerden değiştirilir:

| Ayar | Açıklama |
|---|---|
| `RESIM` | Kişinin olduğu resim, varsayılan `"../../images/kadin.jpg"` |
| `ARKA_PLAN` | Mod 1'deki yeni arka plan, varsayılan `"../../images/cicek.jpg"` |
| `ITERASYON` | GrabCut iterasyon sayısı, varsayılan `5` (arttıkça daha iyi ama daha yavaş) |

Genişliği 1000 pikselden büyük resimler önce küçültülür.

## Tuşlar

| Tuş | İşlev |
|---|---|
| `1` / `2` / `3` / `4` | Yeni arka plan / portre / gri arka plan / siyah arka plan |
| `c` | Gösterilen sonucu `kayit_1.jpg`, `kayit_2.jpg` ... olarak kaydet |
| `ESC` | Çıkış |

## Kullanılan dersler

- `301/19-Grabcut_Goruntu_Segmentasyonu.py`: `cv.selectROI`, `cv.grabCut` (`GC_INIT_WITH_RECT`), `(mask == 1) + (mask == 3)` ile maske
- `301/20-Grabcut_Arkaplan_Degistirme.py`: `dilate` + `GaussianBlur` ile kenar yumuşatma, alfa harmanlama formülü
- `301/8-Gauss_Duzlestirme_Filtresi.py`: `cv.GaussianBlur` (portre modu)
- `301/3-Ilgilenlen_Alan.py`: `cv.resize` ile büyük resmi küçültme
- `201/7-Resim_Birlestirme.py`: `np.hstack` ile orijinal ve sonucu yan yana gösterme
- `201/3-Kanal_Ayirma_Birlestirme.py`: `cv.merge` ile gri resmi 3 kanala çevirme

Not: GrabCut, kişinin resim kenarına değen kısımlarını (ör. omuz, ceket) bazen arka plan sayabilir. Dikdörtgeni kişiyi tam içine alacak şekilde çizin, gerekirse `ITERASYON` değerini artırın.
