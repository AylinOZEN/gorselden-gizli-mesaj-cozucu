# Görselden Gizli Mesaj Çözücü

Dijital Görüntü Çözümleme dersi için geliştirilen Python masaüstü uygulamasıdır. Görsellere gizlenmiş mesajları, desteklenen gizleme düzenine uygun olarak çıkarmayı amaçlar.

## Mevcut durum: 1. aşama

Bu aşamada görsel seçme ve önizleme arayüzü, temel tek bit RGB LSB çözümleyicisi ve mesaj sonuç alanı hazırlanmıştır. Uygulama logosu ve Windows pencere simgesi eklenmiş, kurulum dosyaları oluşturulmuştur. Desteklenen örnek PNG görselinden mesaj çıkarılması doğrulanmıştır.

## Özellikler

- CustomTkinter ile açık renkli masaüstü arayüzü
- PNG, BMP ve JPG/JPEG görsel seçme ve önizleme
- Dosya adını, piksel boyutlarını ve gerçek dosya biçimini gösterme
- Desteklenen PNG/BMP görsellerden tek bit RGB LSB ile mesaj çıkarma
- Bulunan mesajı salt okunur sonuç alanında gösterme
- Yeni bir görsel seçildiğinde önizlemeyi ve bilgileri güncelleme, önceki sonucu temizleme
- Dosya seçimi iptal edildiğinde mevcut görseli koruma
- Okunamayan dosyalarda ve görsel seçilmeden çözümleme yapılmak istendiğinde uyarı gösterme
- Uyumlu mesaj bulunamadığında sonuç alanında bilgi verme
- Başlık yanında PNG logo ve Windows başlık çubuğunda ICO simgesi

Önizleme için ayrı bir görüntü oluşturulur; kaynak görsel dosyası değiştirilmez. Uygulamanın amacı mesaj çıkarmaktır; mesaj gizleme özelliği bulunmaz.

## Desteklenen LSB düzeni

- Gerçek dosya biçimi PNG veya BMP, renk modu RGB veya RGBA olmalıdır.
- Pikseller sol üstten başlayarak satır sırasıyla, renk değerleri R-G-B sırasıyla okunur.
- Her renk değerinin son tek biti alınır. RGBA görsellerde alfa kanalı kullanılmaz.
- Mesaj verisi, ASCII rakamlarıyla yazılmış UTF-8 mesaj bayt sayısı, `:` ayıracı ve UTF-8 mesaj baytlarından oluşmalıdır. Bu düzen, Stegano aracının varsayılan sıralı RGB LSB düzeniyle uyumludur.

JPEG görseller önizlenebilir; bu aşamadaki LSB çözümleyicisi JPEG desteklemez. Bit sayısı ve kanal seçme menüleri bu aşamada bulunmaz.

## Kurulum ve çalıştırma — Windows

Geliştirme ortamında Python 3.14.3 kullanılmıştır. Bilgisayarda Python 3.14 ve Tkinter desteği bulunmalıdır. Python paketleri `requirements.txt` dosyasında listelenmiştir.

Projeyi indirin ve ZIP indirdiyseniz arşivden çıkarın. `app.py`, `requirements.txt`, `cozumleyiciler` ve `varliklar` öğelerinin birlikte bulunduğu proje klasöründe PowerShell açın. Komutları ayrı satırlar halinde sırayla çalıştırın:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

`py` komutu bulunamıyorsa Python 3.14 kurulumunu ve Windows komut ayarlarını kontrol edin. `.venv` klasörü her bilgisayarda yeniden oluşturulur ve GitHub'a yüklenmez.

## Kullanım

1. Uygulamadaki **Görsel Seç** butonuna basın.
2. Bilgisayarınızdan bir görsel seçin; önizleme ve dosya bilgileri görüntülenir.
3. Desteklenen LSB düzeninde mesaj içeren bir PNG veya BMP seçtiyseniz **LSB ile Çözümle** butonuna basın.
4. Mesajı **Çözümleme Sonucu** alanından okuyun. Uyumlu veri bulunamazsa bu durum belirtilir.
5. Başka bir görsel seçtiğinizde önceki çözümleme sonucu temizlenir.

## Dosyalar

- `app.py`: Arayüz, görsel seçimi, önizleme, LSB çözümleyicisini çağırma ve sonucu gösterme.
- `cozumleyiciler/__init__.py`: Çözümleyici paketinin başlangıç dosyası.
- `cozumleyiciler/lsb.py`: Temel tek bit RGB LSB çözümleyicisi.
- `varliklar/uygulama.png`: Başlık yanında kullanılan uygulama logosu.
- `varliklar/uygulama.ico`: Windows pencere simgesi.
- `ornekler/lsb_rgb.png`: Doğrulamada kullanılan örnek mesajlı PNG görseli.
- `requirements.txt`: Python paketleri ve sürümleri.
- `.gitignore`: Yerel ortam ve geçici dosyaların Git dışında tutulmasını sağlayan kurallar.
- `README.md`: Projenin mevcut durumu, kurulumu ve kullanımı.

`cozumleyiciler` ve `varliklar` klasörlerinin adları ve konumları korunmalıdır.

## Kontrol edilen durumlar

- İki farklı PNG görselin açılması ve bilgilerinin güncellenmesi
- Dosya seçimi iptal edildiğinde önceki görselin korunması
- `.txt` dosyası seçildiğinde uygulama kapanmadan hata mesajı gösterilmesi
- Desteklenen örnek PNG görselindeki mesajın sonuç alanında gösterilmesi
- Kurulum komutlarının aynı bilgisayarda ayrı bir `.venv` ortamında çalıştırılması

Örnek görselde beklenen mesaj:

```text
Merhaba! Bu mesaj Stegano ile hazirlandi.
```

Örnek kapak görseli bu proje için üretilmiş, mesaj bağımsız Stegano aracının varsayılan sıralı RGB düzeniyle gizlenmiştir. Referans araç: [Stegano](https://github.com/cedricbonhomme/Stegano)

## Geliştirme aşamaları

1. **Temel arayüz ve tek bit LSB:** Görsel seçme, önizleme, dosya bilgileri, ayrı LSB çözümleyicisi, sonuç alanı, logo, pencere simgesi ve kurulum dosyaları.

2. **LSB geliştirmeleri ve sekmeli arayüz:** 1–4 bit ve RGB/R/G/B kanal seçenekleri, arayüzden ayar seçimi ve yöntem sekmeleri.

3. **PVD ve JSteg desteği:** Klasik PVD ve DCT tabanlı JSteg çözümleyicilerinin geliştirilmesi ve kendi sekmelerine bağlanması.

4. **Kullanım örnekleri ve belgeler:** Üç yönteme ait örnek görseller, beklenen çıktılar, desteklenen biçimler ve ayarlar, tamamlanmış kurulum ve kullanım yönergeleri.
