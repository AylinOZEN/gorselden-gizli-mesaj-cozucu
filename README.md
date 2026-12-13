# Görselden Gizli Mesaj Çözücü

Dijital Görüntü Çözümleme dersi için geliştirilen Python masaüstü uygulamasıdır. Projenin amacı, desteklenen yöntemlerle görsellerde gizlenen mesajları çıkarmaktır.

## Mevcut durum: 1. aşama

Bu sürümde görsel seçme ve önizleme özellikleri tamamlanmıştır. Mesaj çıkarma yöntemleri sonraki aşamalarda eklenecektir.

- PNG, BMP ve JPG/JPEG görsel seçme
- Seçilen görselin önizlemesini gösterme
- Dosya adı, piksel boyutları ve dosya biçimini gösterme
- Farklı bir görsel seçildiğinde ekranı güncelleme
- Dosya seçimi iptal edildiğinde mevcut görseli koruma
- Okunamayan dosyalarda hata mesajı gösterme

Önizleme için ayrı bir görüntü oluşturulur; kaynak görsel dosyasına yazılmaz.

## Kurulum ve çalıştırma — Windows

Geliştirme ortamında Python 3.14.3 kullanılmıştır. Bilgisayarda Python ve Tkinter desteği bulunmalıdır.

Projeyi indirin ve ZIP indirdiyseniz arşivden çıkarın. `app.py` ile `requirements.txt` dosyalarının birlikte bulunduğu klasörde PowerShell açın. Aşağıdaki komutları sırayla çalıştırın:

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
4. Görseli değiştirmek için aynı butondan başka bir dosya seçin.

## Dosyalar

- `app.py`: Arayüz, görsel seçimi ve önizleme işlemleri.
- `requirements.txt`: Çalışan geliştirme ortamındaki Python paketleri ve sürümleri.
- `.gitignore`: Yerel Python ortamı ve geçici dosyalar için Git hariç tutma kuralları.
- `README.md`: Projenin durumu, kurulumu ve kullanımı.

## Elle kontrol edilen durumlar

- İki farklı PNG görselin açılması ve bilgilerinin gösterilmesi
- Görsel değiştirildiğinde önizlemenin ve bilgilerin güncellenmesi
- Dosya seçiminin iptal edilmesiyle önceki görselin korunması
- `.txt` dosyası seçildiğinde uygulama kapanmadan hata mesajı gösterilmesi

## Geliştirme aşamaları

1. **Temel uygulama:** Görsel seçme, önizleme ve dosya bilgileri içeren arayüz; kurulum dosyaları ve başlangıç README'si.
2. **İlk çözümleme yöntemi:** İlk yöntemin ayrı Python dosyası ve bulunan mesajı gösteren sonuç alanı.
3. **Çoklu yöntem desteği:** En az üç farklı çıkarma yöntemi, yöntem seçimi ve arayüz bağlantıları.
4. **Kullanım örnekleri ve belgeler:** Örnek görseller, beklenen çıktılar, desteklenen yöntemler ve tamamlanmış kurulum/kullanım yönergeleri.
