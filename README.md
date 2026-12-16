# Görselden Gizli Mesaj Çözücü

Dijital Görüntü Çözümleme dersi için geliştirilen Python masaüstü uygulamasıdır. Projenin amacı, desteklenen yöntemlerle görsellerde gizlenen mesajları çıkarmaktır.

## Mevcut durum: 2. aşama

Bu sürümde temel 1-bit RGB LSB çözümleyicisi, 1/2/3/4-bit ve RGB/R/G/B kanal seçenekleriyle genişletilmiştir. LSB butonu ve ayarları kendi yöntem sekmesinde toplanmıştır. Bulunan mesaj ortak sonuç alanında gösterilir. PVD ve JSteg çözümleyicileri sonraki aşamada eklenecektir.

- PNG, BMP ve JPG/JPEG görsel seçme
- Seçilen görselin önizlemesini gösterme
- Dosya adı, piksel boyutları ve dosya biçimini gösterme
- Farklı bir görsel seçildiğinde ekranı güncelleme
- Dosya seçimi iptal edildiğinde mevcut görseli koruma
- Okunamayan dosyalarda hata mesajı gösterme
- Desteklenen LSB düzenindeki mesajı çıkarma ve sonuç alanında gösterme
- Görsel seçilmeden çözümleme yapılmak istendiğinde uyarı gösterme
- Uyumlu mesaj bulunamadığında bilgi verme
- Yeni bir görsel seçildiğinde önceki çözümleme sonucunu temizleme
- Başlık yanında PNG logo ve Windows pencere çubuğunda ICO simgesi

Önizleme için ayrı bir görüntü oluşturulur; kaynak görsel dosyasına yazılmaz.

## İkinci aşamada eklenenler

- Temel 1-bit RGB LSB desteğinin 1/2/3/4-bit ve RGB/R/G/B kanal seçenekleriyle genişletilmesi
- Bit ve kanal seçimlerinin arayüzden yapılabilmesi
- LSB butonunun ve ayarlarının LSB sekmesinde toplanması
- Üç yöntem için sekme düzeni; PVD ve JSteg sekmelerinde henüz eklenmediklerini belirten durum bilgisi
- Bit, kanal veya yöntem sekmesi değiştirildiğinde önceki sonucun temizlenmesi
- Yöntem sekmelerine yer açmak için önizleme boyutunun düzenlenmesi

## Desteklenen çözümleme düzeni

Mevcut çözümleyici, gerçek dosya biçimi PNG veya BMP olan RGB/RGBA görselleri destekler. Pikseller satır sırasıyla okunur. RGB seçeneğinde renk değerleri R-G-B sırasıyla, R/G/B seçeneklerinde yalnızca seçilen kanal okunur. Her renk değerinin son 1, 2, 3 veya 4 biti kullanılır; alfa kanalı okunmaz. Seçilen bit grubunun bitleri büyük basamaktan küçük basamağa doğru okunur: örneğin 3-bit seçeneğinde 2., 1. ve 0. bitler alınır.

Mesaj verisi, Stegano aracının varsayılan sıralı RGB düzenindeki gibi, ASCII rakamlarıyla yazılmış UTF-8 mesaj bayt sayısı, `:` ayıracı ve UTF-8 mesaj baytlarından oluşmalıdır. Bu sürüm tüm LSB uygulamaları için genel bir çözücü değildir.

JPEG görseller seçilip önizlenebilir; bu sürümde JPEG için LSB çözümlemesi yapılmaz. Klasik PVD ve DCT tabanlı JSteg yöntemleri de sonraki aşamada eklenecektir. Uygulamada mesaj gizleme özelliği bulunmaz.

## Kurulum ve çalıştırma — Windows

Geliştirme ortamında Python 3.14.3 kullanılmıştır. Bilgisayarda Python ve Tkinter desteği bulunmalıdır.

Projeyi indirin ve ZIP indirdiyseniz arşivden çıkarın. `app.py` ile `requirements.txt` dosyalarının birlikte bulunduğu klasörde PowerShell açın. `cozumleyiciler` ve `varliklar` klasörleri de `app.py` ile aynı klasörde bulunmalıdır. Aşağıdaki komutları ayrı satırlar halinde sırayla çalıştırın:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

`py` komutu bulunamıyorsa Python 3.14 kurulumunu ve Windows komut ayarlarını kontrol edin. `.venv` klasörü her bilgisayarda yeniden oluşturulur.

## Kullanım

1. Uygulama açıldığında **Görsel Seç** butonuna basın.
2. Bilgisayarınızdan bir görsel seçin.
3. Önizlemeyi ve alttaki dosya bilgilerini inceleyin.
4. **LSB** sekmesinde görselin gizleme düzenine uygun **Bit sayısı** ve **Kanal** seçeneklerini belirleyin. Varsayılan seçim 1-bit ve RGB'dir; ayarlar otomatik belirlenmez.
5. Desteklenen düzende mesaj içeren bir PNG veya BMP seçtiyseniz **LSB ile Çözümle** butonuna basın.
6. Bulunan mesajı **Çözümleme Sonucu** alanından okuyun. Seçilen ayarlarla uyumlu veri bulunamazsa bu durum sonuç alanında belirtilir.
7. Görseli değiştirmek için **Görsel Seç** butonundan başka bir dosya seçin.

## Deneme görselleri

Görseli seçtikten sonra aşağıdaki bit ve kanal ayarlarıyla çözümleme yapın. Dosyaları orijinal PNG biçiminde kullanın.

| Görsel | Bit sayısı | Kanal | Beklenen mesaj |
| --- | --- | --- | --- |
| [lsb_rgb.png](ornekler/lsb_rgb.png) | 1 | RGB | `Merhaba! Bu mesaj Stegano ile hazirlandi.` |
| [lsb_3bit_g.png](ornekler/lsb_3bit_g.png) | 3 | G | `ö` |

İlk örnek varsayılan tek bit RGB çözümlemesini, ikinci örnek 3-bit G kanalıyla iki baytlık UTF-8 karakterin okunmasını gösterir.

## Dosyalar

- `app.py`: Arayüz, görsel seçimi, önizleme, çözümleyiciyi çağırma ve sonucu gösterme işlemleri.
- `cozumleyiciler/__init__.py`: Çözümleyici paketinin başlangıç dosyası.
- `cozumleyiciler/lsb.py`: Desteklenen 1/2/3/4-bit LSB ve RGB/R/G/B düzenlerindeki mesajı çıkaran kod.
- `varliklar/uygulama.png`: Arayüz başlığının yanındaki uygulama logosu.
- `varliklar/uygulama.ico`: Windows pencere simgesi.
- `ornekler/lsb_rgb.png`: Tek bit RGB LSB deneme görseli.
- `ornekler/lsb_3bit_g.png`: 3-bit G kanalı LSB deneme görseli.
- `requirements.txt`: Çalışan geliştirme ortamındaki Python paketleri ve sürümleri.
- `.gitignore`: Yerel Python ortamı ve geçici dosyalar için Git hariç tutma kuralları.
- `README.md`: Projenin durumu, kurulumu ve kullanımı.

`cozumleyiciler` ve `varliklar` klasörleri `app.py` ile aynı klasörde bulunmalıdır. Dosyalar indirilirken bu klasör yapısı korunmalıdır.

## Elle kontrol edilen durumlar

- İki farklı PNG görselin açılması ve bilgilerinin gösterilmesi
- Görsel değiştirildiğinde önizlemenin ve bilgilerin güncellenmesi
- Dosya seçiminin iptal edilmesiyle önceki görselin korunması
- `.txt` dosyası seçildiğinde uygulama kapanmadan hata mesajı gösterilmesi
- Uyumlu örnek PNG içindeki mesajın LSB butonuyla sonuç alanında gösterilmesi

## Geliştirme aşamaları

1. **Temel arayüz ve tek bit LSB:** Görsel seçme, önizleme, dosya bilgileri, temel 1-bit RGB LSB çözümleyicisi, mesaj sonuç alanı, uygulama logosu, pencere simgesi ve kurulum dosyaları.
2. **LSB geliştirmeleri ve sekmeli arayüz:** LSB desteğinin 1/2/3/4-bit ve RGB/R/G/B kanal seçenekleriyle genişletilmesi, arayüzden bit ve kanal seçimi ve yöntem sekmeleri. Bu aşamada PVD ve JSteg sekmeleri sonraki aşama için hazırlanır; çözümleyicileri henüz eklenmez.
3. **PVD ve JSteg desteği:** Klasik PVD ve DCT tabanlı JSteg çözümleyicilerinin ayrı dosyalarda geliştirilmesi ve kendi sekmelerine bağlanması; üç yöntemle mesaj çıkarma desteği.
4. **Kullanım örnekleri ve belgeler:** Örnek görseller, beklenen çıktılar, desteklenen biçimler ve ayarlar, tamamlanmış kurulum ve kullanım yönergeleri.
