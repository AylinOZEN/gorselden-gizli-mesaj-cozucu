# Görselden Gizli Mesaj Çözücü

Dijital Görüntü Çözümleme dersi için Python ve CustomTkinter ile geliştirilen masaüstü uygulamasıdır. LSB, klasik PVD ve DCT tabanlı JSteg düzenlerine uygun görsellerden metin çıkarmayı amaçlar. Uygulama yalnızca çözümleme yapar.

## Mevcut durum: 3. aşama

Önceki aşamalarda hazırlanan arayüz ve LSB çözümleyicisine, çalışan klasik PVD ve JSteg çözümleyicileri eklenmiştir. Üç yöntem kendi sekmesinden kullanılabilir. Görsel seçimi, önizleme, dosya bilgileri ve sonuç alanı ortaktır.

## Üçüncü aşamada yapılanlar

- `cozumleyiciler/pvd.py` içinde klasik PVD çözümleyicisi geliştirildi ve PVD sekmesine bağlandı. Kanal, düz/zikzak tarama, mesaj bayt sayısı ve sınır kontrolü ayarları eklendi.
- `cozumleyiciler/jsteg.py` içinde JPEG dosyasının DCT katsayılarını okuyan JSteg çözümleyicisi geliştirildi. Klasik JSteg, Go JSteg ve otomatik biçim seçimi JSteg sekmesine bağlandı.
- LSB çözümleyicisi, farklı mesaj uzunluğu başlıklarını, başlıksız okunabilir metin başlangıcını ve bayt içindeki ters bit sırasını okuyacak şekilde genişletildi.
- PVD verisinin başlangıcında okunamayan baytlar bulunduğunda ilerleyen kısımlardaki okunabilir metinleri arama eklendi. Başlıksız sonuçlarda bayrak adaylarının öne çıkarılması sağlandı.
- `numpy` ve `jpeglib` bağımlılıkları kurulum listesine eklendi.
- Proje için hazırlanan ve internetten alınan toplam 15 deneme görseli toplandı. Her görselin ayarları, beklenen çıktısı ve kaynakları kullanım notlarında açıklandı.
- Uygulamanın masaüstü kısayolundan açılması denendi ve kısayol oluşturma yönergesi eklendi.

## Desteklenen yöntemler

| Yöntem | Görsel biçimi | Ayarlar |
| --- | --- | --- |
| LSB | RGB/RGBA PNG veya BMP | 1/2/3/4 bit; RGB, R, G veya B kanalı |
| Klasik PVD | 8 bit gri, RGB veya RGBA PNG/BMP | Gri/RGB/R/G/B kanalı; düz/zikzak tarama; mesaj bayt sayısı; sınır kontrolü |
| DCT tabanlı JSteg | Gri veya üç bileşenli JPG/JPEG | Otomatik, Klasik JSteg veya Go JSteg |

R, G ve B sırasıyla kırmızı, yeşil ve mavi kanallardır. RGB seçeneği üç kanalı birlikte okur. Klasik JSteg ve Go JSteg, JSteg yönteminin iki dosya düzenidir; projedeki üç yöntem LSB, PVD ve JSteg'dir.

Dosyayı hazırlayan aracın gizleme düzeni ile seçilen ayarlar eşleşmelidir. Farklı PVD çeşitleri, şifrelenmiş veya sıkıştırılmış içerikler ve diğer JPEG gizleme yöntemleri ek destek gerektirebilir. Uyumlu metin bulunamaması görselde kesinlikle gizli veri olmadığı anlamına gelmez.

## Kurulum ve çalıştırma — Windows

Geliştirme ortamında Python 3.14.3 kullanılmıştır. Python 3.14, Tkinter desteği ve `requirements.txt` içindeki paketler bulunmalıdır.

Projeyi indirin. ZIP olarak indirdiyseniz arşivden çıkarın. `app.py`, `requirements.txt`, `cozumleyiciler` ve `varliklar` öğelerinin birlikte bulunduğu proje klasöründe PowerShell açın.

İlk kurulum için komutları ayrı satırlarda sırayla çalıştırın:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Önceki aşamadan `.venv` ortamınız varsa yeni bağımlılıkları yükleyip uygulamayı açın:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

`py` komutu bulunamıyorsa Python kurulumunu ve Windows komut ayarlarını kontrol edin. `.venv` her bilgisayarda yeniden oluşturulur.

## Masaüstü kısayolu ile açma

İlk kurulumu tamamladıktan sonra, `app.py` dosyasının bulunduğu proje klasöründe PowerShell açın ve aşağıdaki bloğu çalıştırın:

```powershell
$projeKlasoru = (Get-Location).Path
$pythonYolu = Join-Path $projeKlasoru ".venv\Scripts\pythonw.exe"
$uygulamaYolu = Join-Path $projeKlasoru "app.py"

if (!(Test-Path $pythonYolu) -or !(Test-Path $uygulamaYolu)) {
    throw "Proje klasöründe olduğunuzu ve ilk kurulumu tamamladığınızı kontrol edin."
}

$kabuk = New-Object -ComObject WScript.Shell
$masaustu = [Environment]::GetFolderPath("Desktop")
$kisayolYolu = Join-Path $masaustu "Görselden Gizli Mesaj Çözücü.lnk"
$kisayol = $kabuk.CreateShortcut($kisayolYolu)
$kisayol.TargetPath = $pythonYolu
$kisayol.Arguments = '"{0}"' -f $uygulamaYolu
$kisayol.WorkingDirectory = $projeKlasoru
$kisayol.IconLocation = Join-Path $projeKlasoru "varliklar\uygulama.ico"
$kisayol.Save()
```

Masaüstündeki **Görselden Gizli Mesaj Çözücü** kısayoluna çift tıklayarak arayüzü açabilirsiniz. Bu kısayol proje klasöründeki Python ortamını kullanır. Proje klasörü taşınırsa veya adı değiştirilirse kısayolu yeni konumda yeniden oluşturun.

## Kullanım

1. **Görsel Seç** butonuyla orijinal görsel dosyasını açın.
2. Önizlemeyi ve dosya bilgilerini inceleyin.
3. **LSB**, **PVD** veya **JSteg** sekmesini seçin.
4. Görsele uygun ayarları belirleyip sekmedeki **Çözümle** butonuna basın.
5. Çıkarılan metni **Çözümleme Sonucu** alanında okuyun.

PVD'deki **Mesaj baytı** alanı boş bırakıldığında otomatik okuma kullanılır. Bilinen bir uzunluk girildiğinde çıkarılan veri akışının başından o kadar bayt okunur. **Klasik sınır kontrolü**, görseli hazırlayan aracın piksel çiftlerini kullanma düzenine göre açılır veya kapatılır.

Yeni görsel, yöntem veya ayar seçildiğinde önceki sonuç temizlenir. Dosya seçimi iptal edilirse mevcut görsel ve sonuç korunur. Görsel seçilmediğinde veya dosya okunamadığında uyarı gösterilir. Önizleme ve çözümleme kaynak görsel dosyasını değiştirmez.

## Deneme görselleri

Her görselin ayrıntılı ayarları, beklenen mesajları ve kaynakları [Görsel kullanım notları](ornekler/gorsel_kullanim_notlari.txt) dosyasında bulunur.

| Görsel | Sekme | Kullanılacak ayarlar |
| --- | --- | --- |
| [lsb_rgb.png](ornekler/lsb_rgb.png) | LSB | 1 bit, RGB |
| [lsb_3bit_g.png](ornekler/lsb_3bit_g.png) | LSB | 3 bit, G; beklenen tek karakter `ö` |
| [lsb_flower_rgb1.png](ornekler/lsb_flower_rgb1.png) | LSB | 1 bit, RGB |
| [lsb_flower_rgb2.png](ornekler/lsb_flower_rgb2.png) | LSB | 2 bit, RGB |
| [lsb_flower_rgb3.png](ornekler/lsb_flower_rgb3.png) | LSB | 3 bit, RGB |
| [lsb_flower_rgb4.png](ornekler/lsb_flower_rgb4.png) | LSB | 4 bit, RGB |
| [lsb_chall-file.png](ornekler/lsb-chall-file.png) | LSB | 1 bit, B |
| [lsb_skyline_b.png](ornekler/lsb_skyline_b.png) | LSB | 1 bit, B |
| [lsb_stg300.png](ornekler/lsb_stg300.png) | LSB | 1 bit; R, G veya B ayrı ayrı |
| [pvd_gri.png](ornekler/pvd_gri.png) | PVD | Gri, Zikzak; mesaj baytı boş; sınır kontrolü açık |
| [klasik_pvd.png](ornekler/klasik_pvd.png) | PVD | Gri, Zikzak; mesaj baytı boş; sınır kontrolü kapalı |
| [jsteg_klasik.jpg](ornekler/jsteg_klasik.jpg) | JSteg | Otomatik veya Klasik JSteg |
| [jsteg_go.jpg](ornekler/jsteg_go.jpg) | JSteg | Otomatik veya Go JSteg |
| [jsteg_chall.jpg](ornekler/jsteg_chall.jpg) | JSteg | Otomatik veya Go JSteg |
| [jsteg_luke.jpg](ornekler/jsteg_luke.jpg) | JSteg | Otomatik veya Go JSteg |

`lsb_rgb.png`, `lsb_3bit_g.png`, `pvd_gri.png`, `jsteg_klasik.jpg` ve `jsteg_go.jpg` proje için hazırlanan deneme görselleridir. Diğer on görsel internet kaynaklarından alınmıştır; önceki dosya adları ve bağlantıları kullanım notlarında verilmiştir.

Orijinal dosyaları kullanın. Yeniden boyutlandırmak, başka biçimde kaydetmek veya ekran görüntüsünü kullanmak gizli veriyi değiştirebilir. Dosyanın yalnızca adını değiştirmek içindeki veriyi değiştirmez.

Bazı örnekler uzun veya tekrar eden metinler içerir. Program, bulduğu bayrak adaylarını sonucun üst kısmında gösterebilir. Mesaj uzunluğu doğrulanamayan çıktılar **okunabilir metin adayı** olarak belirtilir; beklenen içerikle karşılaştırılmalıdır. Çözümleyicilerde mesaj/ham veri okuma sınırı en fazla 2.000.000 bayttır.

## Kontrol edilen durumlar

Windows arayüzünde LSB, PVD ve JSteg örneklerinden mesaj alınması ve masaüstü kısayoluyla arayüzün açılması denenmiştir. LSB bit/kanal seçenekleri, ters bayt bit sıralı internet örneği, PVD verisindeki okunabilir metin araması ve iki JSteg biçimi örnek dosyalarla kontrol edilmiştir.

Görsel seçilmemesi, hatalı dosya, yanlış biçim ve geçersiz PVD mesaj uzunluğu durumlarında uyarı verilmesi; yeni görsel veya ayar seçildiğinde sonucun temizlenmesi ve dosya seçimi iptal edildiğinde korunması kontrol edilmiştir.

## Dosyalar

- `app.py`: Arayüz, görsel seçimi, önizleme, yöntem ayarları ve sonuç alanı.
- `cozumleyiciler/__init__.py`: Çözümleyici paketinin başlangıç dosyası.
- `cozumleyiciler/lsb.py`: LSB çözümleyicisi.
- `cozumleyiciler/pvd.py`: Klasik PVD çözümleyicisi ve okunabilir metin araması.
- `cozumleyiciler/jsteg.py`: JPEG DCT katsayılarından klasik JSteg ve Go JSteg çözümleme.
- `ornekler/`: 15 deneme görseli ve `gorsel_kullanim_notlari.txt`.
- `varliklar/uygulama.png`: Arayüz logosu.
- `varliklar/uygulama.ico`: Windows pencere ve kısayol simgesi.
- `requirements.txt`: Python paketleri ve sürümleri.
- `.gitignore`: Yerel ortam ve geçici dosyalar için Git hariç tutma kuralları.
- `README.md`: Projenin durumu, kurulumu ve kullanımı.

## Geliştirme aşamaları

1. **Temel arayüz ve tek bit LSB:** Görsel seçme, önizleme, dosya bilgileri, temel 1 bit RGB LSB çözümleyicisi, mesaj sonuç alanı, logo, pencere simgesi ve kurulum dosyaları.
2. **LSB geliştirmeleri ve sekmeli arayüz:** 1/2/3/4 bit ve RGB/R/G/B seçenekleri; yöntem sekmeleri. PVD ve JSteg sekmelerinin sonraki geliştirme için hazırlanması.
3. **PVD ve JSteg desteği:** Çözümleyicilerin arayüze bağlanması, LSB mesaj düzeni uyumluluğunun genişletilmesi, PVD metin araması, örnek görseller, kullanım notları ve masaüstü kısayolu yönergesi.
4. **Son kontroller ve sunum hazırlığı — planlanan:** Temiz proje kopyasından kurulum ve örneklerin kontrolü, belgelerin son gözden geçirilmesi ve sunumun hazırlanması.

## Kaynaklar

- [Örnek görsellerin kaynakları ve önceki adları](ornekler/gorsel_kullanim_notlari.txt)
- [Wu ve Tsai: A steganographic method for images by pixel-value differencing](https://www2.nkust.edu.tw/~dcwu/A%20steganographic%20method%20for%20images%20by%20pixel-value%20differencing.pdf)
- [Derek Upham JSteg kaynak arşivi](https://zooid.org/~paul/crypto/jsteg/)
- [Luke Champine Go JSteg](https://github.com/lukechampine/jsteg)
- [jpeglib](https://pypi.org/project/jpeglib/)
- [Stegano: LSB referans aracı](https://github.com/cedricbonhomme/Stegano)
- [Microsoft: Windows Script Host ile masaüstü kısayolu oluşturma](https://learn.microsoft.com/en-us/troubleshoot/windows-client/admin-development/create-desktop-shortcut-with-wsh)
