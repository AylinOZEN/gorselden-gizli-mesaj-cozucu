# Görselden Gizli Mesaj Çözücü

Dijital Görüntü Çözümleme dersi için Python ve CustomTkinter ile geliştirilen masaüstü uygulamasıdır. LSB, klasik PVD ve DCT tabanlı JSteg düzenlerine uygun görsellerden metin çıkarır. Ayrıca EOF sekmesinde PNG dosyasının görüntü akışından sonraki ek metni okuyabilir.

Uygulama yalnızca çözümleme yapar.

## Mevcut durum: Son aşama

Uygulamada LSB, klasik PVD, JSteg ve EOF sekmeleri bulunur. Görsel seçimi, önizleme, dosya bilgileri ve sonuç alanı ortaktır.

Projede 17 deneme görseli, beklenen çıktılar, görsel kaynakları, Windows kurulumu ve masaüstünden çalıştırma yönergeleri yer alır.

## Son aşamada yapılanlar

- PNG bölüm yapısını izleyerek gerçek `IEND` bitişinden sonraki ek veriyi okuyan `cozumleyiciler/eof.py` eklendi.
- Okunabilir UTF-8 metni gösteren EOF sekmesi ve çözümleme butonu arayüze bağlandı.
- Uygulama logosundan EOF deneme görseli oluşturma komutu ve mesajlı/mesajsız kontrol adımları README'ye eklendi.
- EOF için proje deneme görseli ve bağımsız bir internet örneği eklendi. Toplam örnek görsel sayısı 17 oldu.
- PVD kanal ve tarama alanlarına varsayılan **Otomatik** seçeneği eklendi. Desteklenen ayarlar karşılaştırılır ve sonuçla birlikte kullanılan kanal ve tarama gösterilir.
- PVD'de bayrak biçiminde olmayan normal mesajların okunması korunmuştur. Bulunan bayrak adayları sonuçta öne çıkarılabilir.
- Tam mesaj olarak doğrulanamayan metin parçalarına uyarı eklendi. Birden fazla farklı aday bulunduğunda belirsizlik belirtilir.
- PVD denemeleri sırasında arayüzün yanıt vermesi için işlem arka plana alındı. Görsel veya ayar değişirse eski işlem yeni seçimin sonucunu değiştirmez.
- Kullanım notları, görsel kaynakları, kurulum ve masaüstü kısayolu yönergeleri güncellendi.
- Sarı LSB örneğinin dosya adı ve bağlantısı `lsb_chall-file.png` olarak düzeltildi.
- LSB bit sayısı ve kanal alanlarına varsayılan Otomatik seçeneği eklendi. Desteklenen 16 bit/kanal kombinasyonu denenir ve kullanılan ayarlar sonuçta gösterilir. LSB işlemi arayüzün yanıt vermesi için arka planda çalıştırılır.

## Desteklenen yöntemler

| **Yöntem** | **Görsel biçimi** | **Ayarlar** |
| --- | --- | --- |
| LSB | RGB/RGBA PNG veya BMP | Otomatik veya 1/2/3/4 bit; Otomatik veya RGB/R/G/B kanalı |
| Klasik PVD | 8 bit gri, RGB veya RGBA PNG/BMP | Otomatik veya Gri/RGB/R/G/B kanalı; otomatik veya düz/zikzak tarama; mesaj bayt sayısı; sınır kontrolü |
| DCT tabanlı JSteg | Gri veya üç bileşenli JPG/JPEG | Otomatik, Klasik JSteg veya Go JSteg |
| Dosya sonu ek veri okuma — EOF | PNG | Görüntü akışının sonuna eklenmiş okunabilir UTF-8 metni okur |

R, G ve B sırasıyla kırmızı, yeşil ve mavi kanallardır. RGB seçeneği üç kanalı birlikte okur.

Özgün Wu–Tsai PVD yöntemi gri tonlu görüntüde zikzak gezinme kullanır. Düz ve renk kanalı seçenekleri, aynı piksel farkı kuralını farklı okuma düzenlerinde kullanan örneklerle uyumluluk için sunulur.

Klasik JSteg ve Go JSteg, JSteg yönteminin iki dosya düzenidir. Üç temel yöntem LSB, PVD ve JSteg'dir; EOF ek veri okuma seçeneğidir.

## Kurulum ve çalıştırma — Windows

Geliştirme ortamında Python 3.14.3 kullanılmıştır. Bilgisayarda Python 3.14 ve Tkinter desteği bulunmalıdır. İlk kurulumda paketlerin indirilmesi için internet bağlantısı gerekir.

Python indirme sayfası: [https://www.python.org/downloads/windows/](https://www.python.org/downloads/windows/)

1. GitHub sayfasında **Code → Download ZIP** ile projeyi indirin.
2. ZIP dosyasını çıkarın.
3. `app.py`, `requirements.txt`, `cozumleyiciler` ve `varliklar` öğelerinin birlikte bulunduğu proje klasörünü açın.
4. Dosya Gezgini'nin adres çubuğuna `powershell` yazıp Enter'a basın.
5. Aşağıdaki komutları sırayla çalıştırın.

```
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Komutlar sanal ortamın Python dosyasını doğrudan kullandığı için ortamı ayrıca etkinleştirmek gerekmez.

Önceki aşamadan `.venv` ortamınız varsa paketleri kurup uygulamayı açmak için:

```
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

`.venv` her bilgisayarda yeniden oluşturulur. `py` komutu bulunamıyorsa Python kurulumunu kontrol edin.

## Masaüstü kısayolu ile açma

İlk kurulumu tamamladıktan sonra, `app.py` dosyasının bulunduğu proje klasöründe PowerShell açın ve aşağıdaki bloğu çalıştırın:

```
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

Masaüstündeki **Görselden Gizli Mesaj Çözücü** kısayoluna çift tıklayarak arayüzü açabilirsiniz. VS Code'u açmanız gerekmez.

Kısayol proje klasöründeki Python ortamını kullanır. Proje klasörü taşınırsa veya adı değiştirilirse kısayolu yeni konumda yeniden oluşturun.

Kısayoldan arayüz açılmazsa hata mesajını görmek için proje klasöründeki PowerShell'de şu komutu çalıştırın:

```
.\.venv\Scripts\python.exe app.py
```

## Kullanım

1. **Görsel Seç** butonuyla orijinal görsel dosyasını açın.
2. Önizlemeyi ve dosya bilgilerini inceleyin.
3. **LSB**, **PVD**, **JSteg** veya **EOF** sekmesini seçin.
4. Ayarları belirleyip sekmedeki **Çözümle** butonuna basın.
5. Sonucu okuyun. Uzun sonuçlarda sonuç alanını aşağı kaydırın.

### LSB

Bit sayısını ve kanalı bilmiyorsanız iki alanı da **Otomatik** bırakın. Program 1/2/3/4 bit ve RGB/R/G/B seçeneklerini dener. Sonuçla birlikte kullanılan bit sayısı ve kanal gösterilir. Bilinen ayarlar manuel olarak da seçilebilir; yalnızca bir alanı otomatik bırakmak da mümkündür.

Aynı metin birden fazla ayarda bulunduğunda tek sonuç altında listelenir. Farklı güçlü adaylar kalırsa belirsizlik belirtilir. Normal mesajların okunması için bayrak biçimi şart değildir.

Çözümleyici farklı mesaj uzunluğu başlıklarını, başlıksız okunabilir metni ve bayt içindeki ters bit sırasını da kontrol eder. Otomatik mod, desteklenen düzenlerin denenmesine dayanır; kesin mesaj doğrulaması değildir.

### PVD

Kanalı ve taramayı bilmiyorsanız iki alanı da **Otomatik** bırakın.

Gri görüntüde gri kanal; renkli görüntüde gri, R, G, B ve RGB seçenekleri seçilen tarama düzenleriyle denenir. Aynı sonuçlar birleştirilir. Bayrak adayları öne alınırken normal mesajlar da gösterilir. Sonuçla birlikte kullanılan kanal ve tarama yazılır.

**Mesaj baytı** boş bırakıldığında otomatik okuma kullanılır. Bilinen bir uzunluk girildiğinde çıkarılan veri akışının başından o kadar bayt okunur.

**Klasik sınır kontrolü**, görseli hazırlayan aracın piksel çiftlerini kullanma düzenine göre açılır veya kapatılır. Otomatik kanal/tarama denemesi bu kutuyu değiştirmez.

Yalnızca okunabilir parçalardan oluşan zayıf adaylar, daha güçlü bir sonuç varsa gösterilmez. Birden fazla farklı aday kaldığında belirsizlik belirtilir.

### JSteg

Başlangıçta **Otomatik** biçimini kullanabilirsiniz. Desteklenen düzenler Klasik JSteg ve Go JSteg'dir. JPEG dosyasındaki DCT katsayıları okunur.

### EOF

PNG dosyasındaki bölüm uzunlukları izlenerek gerçek görüntü bitişi bulunur ve sonrasındaki veri okunur.

Yalnızca okunabilir UTF-8 metin gösterilir. Ek ayar gerekmez; ikili dosya veya arşiv çıkarma yapılmaz.

Yeni görsel, yöntem veya ayar seçildiğinde önceki sonuç temizlenir. Dosya seçimi iptal edilirse mevcut görsel ve sonuç korunur. Önizleme ve çözümleme kaynak görsel dosyasını değiştirmez.

## Deneme görselleri

Her görselin ayrıntılı ayarları, beklenen mesajları ve kaynakları [Görsel kullanım notları](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/gorsel_kullanim_notlari.txt) dosyasında bulunur.

| **Görsel** | **Sekme** | **Kullanılacak ayarlar** |
| --- | --- | --- |
| [lsb_rgb.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_rgb.png) | LSB | 1 bit, RGB |
| [lsb_3bit_g.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_3bit_g.png) | LSB | 3 bit, G; beklenen tek karakter `ö` |
| [lsb_flower_rgb1.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_flower_rgb1.png) | LSB | 1 bit, RGB |
| [lsb_flower_rgb2.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_flower_rgb2.png) | LSB | 2 bit, RGB |
| [lsb_flower_rgb3.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_flower_rgb3.png) | LSB | 3 bit, RGB |
| [lsb_flower_rgb4.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_flower_rgb4.png) | LSB | 4 bit, RGB |
| [lsb_chall-file.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_chall-file.png) | LSB | 1 bit, B |
| [lsb_skyline_b.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_skyline_b.png) | LSB | 1 bit, B |
| [lsb_stg300.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/lsb_stg300.png) | LSB | 1 bit; R, G veya B ayrı ayrı |
| [pvd_gri.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/pvd_gri.png) | PVD | Otomatik kanal ve tarama; mesaj baytı boş; sınır kontrolü açık |
| [klasik_pvd.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/klasik_pvd.png) | PVD | Otomatik kanal ve tarama; mesaj baytı boş; sınır kontrolü açık |
| [jsteg_klasik.jpg](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/jsteg_klasik.jpg) | JSteg | Otomatik veya Klasik JSteg |
| [jsteg_go.jpg](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/jsteg_go.jpg) | JSteg | Otomatik veya Go JSteg |
| [jsteg_chall.jpg](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/jsteg_chall.jpg) | JSteg | Otomatik veya Go JSteg |
| [jsteg_luke.jpg](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/jsteg_luke.jpg) | JSteg | Otomatik veya Go JSteg |
| [eof_metin.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/eof_metin.png) | EOF | Ek ayar gerekmez |
| [eof_extradata.png](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/eof_extradata.png) | EOF | Ek ayar gerekmez; beklenen metin `foobar3` |

Altı görsel proje için hazırlanmıştır: `lsb_rgb.png`, `lsb_3bit_g.png`, `pvd_gri.png`, `jsteg_klasik.jpg`, `jsteg_go.jpg` ve `eof_metin.png`.

Diğer on bir görsel internet kaynaklarından alınmıştır. Önceki adları ve kaynak bağlantıları kullanım notlarında verilmiştir.

### EOF deneme görselini oluşturma

Örnek dosya projede hazır bulunur. Yeniden oluşturmak için `app.py` dosyasının bulunduğu proje klasöründe PowerShell açıp aşağıdaki bloğu çalıştırın:

```
$kapakYolu = Join-Path (Get-Location).Path "varliklar\uygulama.png"
$hedefYolu = Join-Path (Get-Location).Path "ornekler\eof_metin.png"

$kapak = [System.IO.File]::ReadAllBytes($kapakYolu)
$mesaj = [System.Text.Encoding]::UTF8.GetBytes("Merhaba! Bu mesaj dosyanın sonuna eklendi. Türkçe: çğıöşü.")

[System.IO.File]::WriteAllBytes($hedefYolu, [byte[]]($kapak + $mesaj))
```

Bu blok, uygulama logosunun bir kopyasının sonuna test metni ekleyerek `ornekler/eof_metin.png` dosyasını oluşturur.

Uygulamayı masaüstü kısayolundan açın. **Görsel Seç** ile bu dosyayı seçip **EOF → EOF ile Çözümle** butonuna basın.

Beklenen sonuç:

```
Merhaba! Bu mesaj dosyanın sonuna eklendi. Türkçe: çğıöşü.

```

Mesajsız kontrol için `varliklar/uygulama.png` dosyasını aynı sekmede deneyin. Okunabilir UTF-8 metin bulunamadığı belirtilmelidir.

Bağımsız internet örneği `ornekler/eof_extradata.png` dosyasını EOF sekmesinde denediğinizde beklenen metin `foobar3` olur.

## Kapsam ve sonuçların yorumlanması

- Dosyayı hazırlayan aracın gizleme düzeni ile çözümleyicinin desteklediği düzen eşleşmelidir. Program internetteki her görseli çözme garantisi vermez.
- Farklı PVD çeşitleri, diğer JPEG gizleme yöntemleri, sıkıştırılmış veya şifrelenmiş içerikler ek destek gerektirebilir.
- Uyumlu metin bulunamaması, görselde kesinlikle gizli veri olmadığı anlamına gelmez.
- **Okunabilir metin adayı** ifadesi, mesajın tam uzunluğunun doğrulanmadığını belirtir. Yanlış ayarlarda da okunabilir parçalar çıkabilir.
- Otomatik PVD, desteklenen ayarların sonuçlarını karşılaştırır; kesin mesaj doğrulaması değildir.
- Görselin yalnızca adını değiştirmek içindeki veriyi değiştirmez. Yeniden boyutlandırmak, başka biçimde kaydetmek veya ekran görüntüsü almak gizli veriyi değiştirebilir.
- Mesaj/ham veri okuma sınırı en fazla 2.000.000 bayttır.

## Kontrol edilen durumlar

Örnek görsellerle LSB bit/kanal seçenekleri, ters bayt bit sırası, PVD metin araması, otomatik kanal/tarama ve iki JSteg düzeni kontrol edilmiştir.

EOF'de proje mesajı, internet örneğindeki `foobar3` metni, ek metin bulunmaması ve yanlış dosya biçimi denenmiştir.

Görsel seçilmemesi, hatalı dosya, geçersiz PVD mesaj uzunluğu, sonuçların temizlenmesi ve dosya seçiminin iptali kontrol edilmiştir. PVD işlemi sırasında arayüzün yanıt vermesi ve eski işlemin yeni görselin sonucunu değiştirmemesi de denenmiştir.

Windows'ta masaüstü kısayoluyla açılış, EOF örnekleri ve `klasik_pvd.png` dosyasının Otomatik/Otomatik ile Gri/Zikzak sonucunu göstermesi kontrol edilmiştir.

## Dosyalar

- `app.py`: Arayüz, görsel seçimi, önizleme, yöntem ayarları ve sonuç alanı.
- `cozumleyiciler/__init__.py`: Çözümleyici paketinin başlangıç dosyası.
- `cozumleyiciler/lsb.py`: LSB çözümleyicisi.
- `cozumleyiciler/pvd.py`: Klasik PVD, otomatik kanal/tarama denemesi ve okunabilir metin araması.
- `cozumleyiciler/jsteg.py`: JPEG DCT katsayılarından Klasik JSteg ve Go JSteg çözümleme.
- `cozumleyiciler/eof.py`: PNG sonundaki ek UTF-8 metni okuma.
- `ornekler/`: 17 deneme görseli ve `gorsel_kullanim_notlari.txt`.
- `varliklar/uygulama.png`: Arayüz logosu.
- `varliklar/uygulama.ico`: Windows pencere ve kısayol simgesi.
- `requirements.txt`: Python paketleri ve sürümleri.
- `.gitignore`: Yerel ortam ve geçici dosyalar için Git hariç tutma kuralları.
- `README.md`: Proje, kurulum ve kullanım açıklamaları.

## Geliştirme aşamaları

1. **Temel arayüz ve tek bit LSB:** Görsel seçme, önizleme, dosya bilgileri, temel 1 bit RGB LSB çözümleyicisi, mesaj sonuç alanı, logo, pencere simgesi ve kurulum dosyaları.
2. **LSB geliştirmeleri ve sekmeli arayüz:** 1/2/3/4 bit ve RGB/R/G/B seçenekleri; yöntem sekmeleri. PVD ve JSteg sekmelerinin sonraki geliştirme için hazırlanması.
3. **PVD ve JSteg desteği:** Çözümleyicilerin arayüze bağlanması, LSB mesaj düzeni uyumluluğunun genişletilmesi, PVD metin araması, örnek görseller, kullanım notları ve masaüstü kısayolu yönergesi.
4. **Son aşama — EOF, otomatik LSB ve PVD:** PNG sonuna eklenmiş metni okuma, EOF sekmesi ve iki EOF örneği eklendi. LSB için otomatik bit/kanal, PVD için otomatik kanal/tarama denemesi geliştirildi. Kullanılan ayarların sonuçta gösterilmesi ve aday uyarıları eklendi. LSB ve PVD işlemleri arka plana alındı. EOF örneği oluşturma komutu, kurulum, kullanım notları, kaynaklar ve README güncellendi.

## Kaynaklar

- [Örnek görsellerin kaynakları ve önceki adları](https://github.com/AylinOZEN/gorselden-gizli-mesaj-cozucu/blob/cfbfef1bfdfc2a6be7f2793ee457e939f9e3a9ee/ornekler/gorsel_kullanim_notlari.txt)
- [Wu ve Tsai: A steganographic method for images by pixel-value differencing](https://www2.nkust.edu.tw/~dcwu/A%20steganographic%20method%20for%20images%20by%20pixel-value%20differencing.pdf)
- [Derek Upham JSteg kaynak arşivi](https://zooid.org/~paul/crypto/jsteg/)
- [Luke Champine Go JSteg](https://github.com/lukechampine/jsteg)
- [jpeglib](https://pypi.org/project/jpeglib/)
- [Stegano: LSB referans aracı](https://github.com/cedricbonhomme/Stegano)
- [Python: Sanal ortamlar](https://docs.python.org/3.14/library/venv.html)
- [Microsoft: Windows Script Host ile masaüstü kısayolu oluşturma](https://learn.microsoft.com/en-us/troubleshoot/windows-client/admin-development/create-desktop-shortcut-with-wsh)
- [W3C PNG belirtimi: IEND görüntü bitişi](https://www.w3.org/TR/png/#11IEND)
