# Linux Sistemlerinde Şüpheli Giriş Denemelerinin Tespiti ve Log Analizi

Bitirme projesi kapsamında Python ve CustomTkinter ile geliştirilen bir masaüstü uygulamasıdır. Kali Linux ortamından elde edilen SSH log kayıtlarındaki başarılı ve başarısız girişleri inceler. Aynı IP adresinden belirli bir süre içerisinde gerçekleştirilen başarısız giriş denemelerini sayar ve belirlenen deneme eşiğine ulaşan IP adreslerini şüpheli olarak işaretler.

Uygulama Windows işletim sistemi üzerinde geliştirilmektedir. Kali Linux, SSH log kayıtlarının oluşturulması ve incelenmesi amacıyla kullanılmaktadır.

## Mevcut durum: 1. aşama — SSH log okuyucu, şüpheli giriş analizi ve temel arayüz

SSH log okuyucu ve analiz modülü terminal üzerinden çalışmaktadır. Masaüstü arayüzünün temel bileşenleri oluşturulmuştur. Bu aşamada log okuyucu ve arayüz birbirinden bağımsız olarak çalıştırılmaktadır.

| Bileşen | Bu sürümde ne yapılabilir? |
| --- | --- |
| [`log_okuyucu.py`](log_okuyucu.py) | SSH kayıtlarını okur, girişleri listeler, başarılı ve başarısız girişleri sayar. IP adresi, zaman aralığı ve deneme eşiğine göre şüpheli girişleri belirler. |
| [`arayuz.py`](arayuz.py) | Masaüstü penceresini açar. Zaman aralığı ve deneme eşiği değiştirilebilir. Dört özet kartı görüntülenir. |

Analizi denemek için proje klasöründe `python log_okuyucu.py` komutunu çalıştırın. Okuyucu, bu sürümle birlikte gelen [`ornek_ssh.log`](ornek_ssh.log) dosyasını kullanır.

Arayüzdeki **Dosya Seç** ve **Analiz Et** düğmeleri henüz log okuyucuya bağlı değildir. Arayüzde değiştirilen değerler terminaldeki analizi etkilemez. Kartlardaki `0` değerleri başlangıç değerleridir.

## İlk aşamada yapılanlar

### SSH log okuyucu ve giriş kayıtları

- SSH log dosyasının satır satır okunması sağlandı.
- `Accepted password` ve `Failed password` içeren kayıtlar ayrıştırıldı.
- Her girişten tarih, saat, kullanıcı adı, kaynak IP adresi ve giriş sonucu elde edildi.
- Zaman bilgileri `datetime.fromisoformat()` kullanılarak tarih ve saat nesnelerine dönüştürüldü.
- Kayıtlar **Başarılı** veya **Başarısız** olarak sınıflandırıldı.
- Başarılı ve başarısız girişler için ayrı sayaçlar oluşturuldu.
- Dosyanın bulunamaması ve geçersiz parametreler için hata kontrolleri eklendi.
- Tarih bilgisi okunamayan veya `from` alanı eksik olan kayıtların atlanarak analize devam edilmesi sağlandı.

### IP adresi ve zaman aralığına göre şüpheli giriş tespiti

`log_analiz_et(dosya_yolu, zaman_siniri_dk, deneme_esigi)` fonksiyonu oluşturuldu. Log okuma ve analiz işlemleri, masaüstü arayüzünden bağımsız olarak kullanılabilecek şekilde düzenlendi.

Analiz fonksiyonu her kaynak IP adresini ayrı olarak değerlendirir.

1. Başarısız girişlerin zaman bilgilerini IP adreslerine göre bir sözlük içerisinde gruplandırır.
2. Her IP adresine ait zaman bilgilerini kronolojik olarak sıralar.
3. Her başarısız girişten başlayarak `timedelta` ile inceleme aralığının bitiş zamanını hesaplar.
4. Belirlenen zaman aralığında gerçekleştirilen başarısız girişleri sayar.
5. Deneme sayısı eşiğin altında kalırsa başlangıcı bir sonraki başarısız giriş zamanına kaydırır.
6. Belirlenen eşiğe ulaşan ilk zaman aralığını kaydeder ve sonraki IP adresine geçer.

Başlangıç ve bitiş zamanları sayıma dahildir. Her IP adresi sonuçlara en fazla bir kez eklenir.

Başarılı girişler genel kayıt listesinde yer alır ancak deneme eşiğinin hesaplanmasına dahil edilmez. Aynı IP adresinden farklı kullanıcı adlarıyla gerçekleştirilen başarısız girişler birlikte değerlendirilir.

### Masaüstü arayüzü

- CustomTkinter ile **Linux Log Analizi** penceresi oluşturuldu.
- Başlık alanına Pillow kullanılarak kalkan görseli eklendi.
- Dosya yolu alanı, **Dosya Seç** ve **Analiz Et** düğmeleri oluşturuldu.
- Zaman aralığı ve deneme eşiği için bağımsız artırma ve azaltma düğmeleri hazırlandı.
- Düğmelere basıldığında renk değişimi ve bırakıldığında eski rengine dönmesi sağlandı.
- Zaman aralığı ve deneme eşiği değerlerinin 1'in altına düşmesi engellendi.
- **Toplam kayıt**, **Başarılı**, **Başarısız** ve **İşaretlenen IP** özet kartları oluşturuldu.
- Artırma ve azaltma okları ile özet kartlarında kullanılan simgeler Tkinter Canvas kullanılarak çizildi.

## Analiz ayarları ve sonuçlar

| Parametre | Varsayılan değer | Açıklama |
| --- | --- | --- |
| `dosya_yolu` | `ornek_ssh.log` | Log okuyucu doğrudan çalıştırıldığında açılan dosya |
| `zaman_siniri_dk` | 5 | Aynı IP adresinden gelen başarısız girişlerin inceleneceği süre, dakika cinsinden |
| `deneme_esigi` | 5 | Bir IP adresinin işaretlenmesi için belirlenen süre içerisinde gereken en az başarısız giriş sayısı |

Zaman aralığı ve deneme eşiği pozitif tam sayı olmalıdır.

Analiz fonksiyonu terminale yazdırdığı sonuçların yanında dört değer döndürür.

| Dönüş değeri | İçeriği | Arayüzde kullanılacağı yer |
| --- | --- | --- |
| `giris_kayitlari` | Zaman, kullanıcı adı, kaynak IP adresi ve giriş sonucu | Giriş kayıtları tablosu ve toplam kayıt sayısı |
| `supheli_kayitlar` | IP adresi, deneme sayısı, aralık başlangıcı ve aralık bitişi | Şüpheli giriş denemeleri ve işaretlenen farklı IP sayısı |
| `basarili_sayaci` | Başarılı giriş sayısı | Başarılı kartı |
| `basarisiz_sayaci` | Başarısız giriş sayısı | Başarısız kartı |

**Zaman aralığının bitişi**, başlangıç zamanına seçilen sürenin eklenmesiyle hesaplanır. Örneğin saat 14:00'te başlayan 6 dakikalık bir inceleme aralığı 14:06'da sona erer. Son başarısız giriş 14:05'te gerçekleşmiş olsa bile fonksiyon aralığın bitiş zamanı olarak 14:06'yı döndürür.

## Geliştirme ve test ortamı

### Örnek kayıtlarla dosya okuma

İlk Python çalışmalarında tarih, saat, kullanıcı adı, IP adresi ve giriş sonucu olmak üzere beş alan içeren `ornek_girisler.log` dosyası kullanıldı.

Başlangıçta `read()` ve `splitlines()` ile kayıtlar satırlara ayrıldı. Ardından `with open()` ve `for` döngüsü kullanılarak dosya satır satır işlendi. `strip()` ve `split()` ile alanlar ayrıştırılarak `FAILED` kayıtları listelendi ve sayıldı.

Bu ilk çalışmalar [Python alıştırmaları deposunda](https://github.com/AylinOZEN/python-alistirmalar) yer almaktadır.

Bitirme projesinde geliştirilen log okuyucu ise SSH günlük mesajlarını işler. Kullanıcı adını `from` ifadesinden önceki alandan, IP adresini ise sonraki alandan alır.

### Kali Linux ortamında SSH kayıtlarının elde edilmesi

VirtualBox üzerinde çalışan Kali Linux sanal makinesinde SSH servisi başlatıldı. Aynı makineye `localhost` üzerinden başarılı ve başarısız parola girişleri gerçekleştirildi.

Oluşturulan SSH kayıtları `journalctl` ile incelendi ve `short-iso` biçiminde bir dosyaya aktarıldı. VirtualBox ortak klasör özelliği kullanılarak kayıtların Windows üzerindeki geliştirme ortamından okunması sağlandı.

Bu yerel denemede **1 başarılı ve 3 başarısız giriş** ayrıştırıldı. Üç başarısız girişin zaman bilgileri aynı kaynak IP adresi altında gruplandırıldı.

### Veri gizliliği ve örnek kayıtlar

Gerçek SSH log kayıtları kullanıcı adları, IP adresleri, makine adları ve bağlantı zamanları gibi bilgiler içerebildiği için yalnızca yerel test ortamında tutulmaktadır.

**Gerçek SSH kayıtları GitHub deposunda paylaşılmamaktadır.**

Uygulamayı kişisel bilgiler paylaşılmadan deneyebilmek amacıyla SSH günlük biçimini örnek alan 12 satırlık kurgusal bir test dosyası hazırlanmıştır.

[`ornek_ssh.log`](ornek_ssh.log) içerisindeki kullanıcı ve makine adları kurgusaldır. IP adresleri, [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.html) ile dokümantasyon amacıyla ayrılan `192.0.2.0/24` (TEST-NET-1) adres aralığından seçilmiştir.

## Kurulum ve çalıştırma — Windows

Bilgisayarda Python 3 ve Tkinter desteği bulunmalıdır. Python 3.11 veya üzeri önerilir. İlk kurulumda harici kütüphanelerin indirilmesi için internet bağlantısı gerekir.

Python indirme sayfası: [Python for Windows](https://www.python.org/downloads/windows/)

1. GitHub sayfasında **Code → Download ZIP** ile projeyi indirin.
2. ZIP dosyasını çıkarın.
3. `log_okuyucu.py`, `arayuz.py`, `ornek_ssh.log`, `kalkan.png` ve `requirements.txt` dosyalarının bulunduğu proje klasörünü açın.
4. Dosya Gezgini'nin adres çubuğuna `powershell` yazıp Enter'a basın.
5. Aşağıdaki çalıştırma adımlarını uygulayın.

Örnek log dosyasını analiz etmek için bilgisayarda Kali Linux veya VirtualBox kurulu olması ya da SSH servisinin çalıştırılması gerekmez.

### 1. Log okuyucuyu çalıştırma

Log okuyucu Python'un standart kütüphanesini kullanır. Terminal üzerinden analiz yapmak için ek paket kurulmasına gerek yoktur.

```powershell
python log_okuyucu.py
```

Program, çalıştırıldığı klasörde `ornek_ssh.log` dosyasını arar. Önce ayrıştırılan giriş kayıtlarını, ardından belirlenen eşiğe ulaşan IP adreslerini ve giriş sayılarını terminale yazdırır.

### 2. Masaüstü arayüzünü çalıştırma

İlk kurulumda proje klasöründe aşağıdaki komutu çalıştırın:

```powershell
python -m pip install -r requirements.txt
```

Arayüzü açmak için:

```powershell
python arayuz.py
```

Sonraki açılışlarda yalnızca son komut yeterlidir. `kalkan.png` dosyası `arayuz.py` ile aynı klasörde bulunmalıdır.

`python` komutu bulunamıyorsa Python kurulumunuzu kontrol edin veya sisteminizde Windows Python Başlatıcısı bulunuyorsa `python` yerine `py -3` kullanın.

## Kullanım ve deneme sonuçları

### Örnek SSH kaydı

`ornek_ssh.log` dosyasındaki ilk kurgusal kayıt:

```text
2026-11-19T14:00:00+0300 ornek-kali sshd[4101]: Failed password for demo01 from 192.0.2.10 port 51001 ssh2
```

Bu kayıttan elde edilen bilgiler:

| Alan | Değer |
| --- | --- |
| Tarih | 19.11.2026 |
| Saat | 14:00:00 |
| Kullanıcı adı | demo01 |
| IP adresi | 192.0.2.10 |
| Giriş sonucu | Başarısız |

### Kurgusal SSH örneği — 5 dakika içinde 5 başarısız deneme

Örnek dosyada 5 başarılı ve 7 başarısız giriş bulunmaktadır.

Aşağıdaki tablo aynı IP adresinden gerçekleştirilen beş başarısız giriş denemesini göstermektedir.

| Saat | Kullanıcı | IP adresi | İlk denemeden sonra geçen süre |
| --- | --- | --- | --- |
| 14:00:00 | demo01 | 192.0.2.10 | 0 saniye |
| 14:02:00 | demo01 | 192.0.2.10 | 2 dakika |
| 14:04:20 | demo01 | 192.0.2.10 | 4 dakika 20 saniye |
| 14:04:40 | demo05 | 192.0.2.10 | 4 dakika 40 saniye |
| 14:05:00 | demo06 | 192.0.2.10 | 5 dakika |

Son iki denemede kullanıcı adı değişmektedir. Kaynak IP adresi aynı olduğundan beş kayıt birlikte değerlendirilir.

Beşinci deneme tam olarak 5. dakikada gerçekleşmektedir. Log okuyucu bu denemeyi de sayıma dahil eder.

### Terminal çıktısı

Varsayılan ayarlarla yapılan çalıştırmanın özet bölümü:

```text
!!! EŞİĞE ULAŞILDI !!! | IP Adresi: 192.0.2.10 | Deneme Sayısı: 5

Başarılı Giriş Sayısı:  5
Başarısız Giriş Sayısı:  7
```

Aynı örnek dosya farklı süre ve deneme eşiği değerleriyle `log_analiz_et` fonksiyonuna verildiğinde elde edilen sonuçlar:

| Süre | Deneme eşiği | Toplam kayıt | Başarılı | Başarısız | İşaretlenen IP |
| --- | --- | --- | --- | --- | --- |
| 5 dakika | 5 | 12 | 5 | 7 | 1 (`192.0.2.10`) |
| 5 dakika | 6 | 12 | 5 | 7 | 0 |
| 4 dakika | 5 | 12 | 5 | 7 | 0 |
| 6 dakika | 5 | 12 | 5 | 7 | 1 (`192.0.2.10`) |
| 4 dakika | 4 | 12 | 5 | 7 | 1 (`192.0.2.10`) |

Kalan iki başarısız giriş farklı IP adreslerine aittir. Bu nedenle toplam yedi başarısız giriş bulunmasına rağmen varsayılan ayarlarla yalnızca bir IP adresi işaretlenmektedir.

### Arayüz kontrolleri

1. `arayuz.py` dosyasını çalıştırın.
2. **Zaman aralığı (dk)** ve **Deneme eşiği** alanlarında 5 yazdığını kontrol edin.
3. Zaman aralığının yukarı okuna basın. Süre 6 dakikaya çıkar, deneme eşiği 5 olarak kalır.
4. Süreyi tekrar 5'e indirin. Deneme eşiğinin aşağı okuna basın. Eşik 4'e düşer, süre 5 dakika olarak kalır.
5. Aşağı okla değerleri 1'e kadar azaltın. Tekrar basıldığında değerlerin 1'de kaldığını kontrol edin.

Bu aşamada özet kartları başlangıç değerlerini göstermektedir. Analiz sonuçlarının kartlara aktarılması, log okuyucu ve arayüz birbirine bağlandıktan sonra gerçekleştirilecektir.

## Kapsam ve sonuçların yorumlanması

- Log okuyucu, ISO biçiminde zaman damgasıyla başlayan ve `Accepted password` veya `Failed password` içeren SSH parola kayıtlarına göre geliştirilmiştir.
- Farklı günlük biçimleri ve diğer kimlik doğrulama yöntemleri ek destek gerektirebilir.
- Başarısız girişler kaynak IP adresine göre değerlendirilmektedir.
- Bir IP adresinin işaretlenmesi, belirlenen süre içerisinde deneme eşiğine ulaşıldığını gösterir. Tek başına kesin bir saldırı kanıtı değildir.
- Analiz, dosyada bulunan kayıtlarla sınırlıdır.
- Uygulama canlı ağ trafiğini izlemez ve IP adreslerini otomatik olarak engellemez.
- Log dosyaları yalnızca okunur. Kaynak dosyanın içeriği değiştirilmez.

## Kontrol edilen durumlar

Kurgusal SSH kayıtlarıyla yapılan analizlerde farklı zaman aralıkları ve deneme eşikleri kontrol edilmiştir. Ek kontroller için örnek verinin geçici kopyaları kullanılmıştır.

| Kontrol | Gözlenen sonuç |
| --- | --- |
| Kayıtların ters sırada verilmesi | Zaman bilgileri IP adresine göre sıralandı ve aynı adres işaretlendi. |
| İki farklı IP adresinin eşiğe ulaşması | Her iki adres ayrı ayrı sonuçlara eklendi. |
| Aynı IP adresinden farklı kullanıcı adlarıyla giriş yapılması | Başarısız girişler aynı IP adresi altında değerlendirildi. |
| Denemenin tam olarak zaman aralığının bitişinde gerçekleşmesi | İlgili kayıt sayıma dahil edildi. |
| Geçersiz tarih veya eksik `from` alanı | Hatalı satırlar atlandı ve geçerli kayıtların analizi sürdürüldü. |
| Dosyanın bulunamaması | Dosya yolu uyarısı verildi. Boş listeler ve sıfır sayaçlar döndürüldü. |
| Sürenin 0 veya eşiğin metin olarak verilmesi | İlgili uyarı verildi ve analiz başlatılmadı. |

Masaüstü arayüzünde pencerenin açılması, kalkan görseli, dört simgeli özet kartı, süre ve deneme eşiği oklarının birbirinden bağımsız çalışması ve tıklama sırasında renk değişimi kontrol edilmiştir.

Terminal sonuçlarının arayüzde doğru şekilde gösterilmesi, iki bileşen birbirine bağlandıktan sonra kontrol edilecektir.

## Dosyalar

- [`log_okuyucu.py`](log_okuyucu.py): SSH kayıtlarının ayrıştırılması, giriş sayaçlarının hesaplanması ve şüpheli IP adreslerinin belirlenmesi.
- [`arayuz.py`](arayuz.py): Masaüstü penceresi, analiz ayarları ve özet kartları.
- [`ornek_ssh.log`](ornek_ssh.log): Log okuyucunun varsayılan olarak kullandığı 12 kurgusal SSH kaydı.
- [`kalkan.png`](kalkan.png): Uygulamanın başlık alanında kullanılan kalkan görseli.
- [`requirements.txt`](requirements.txt): Arayüz için gerekli CustomTkinter ve Pillow paketleri.
- [`README.md`](README.md): Proje kapsamı, geliştirme süreci, kurulum, kullanım ve test sonuçları.

## Geliştirme aşamaları

| Aşama | Kapsam | Durum |
| --- | --- | --- |
| 1. Log okuyucu, analiz ve temel arayüz | SSH kayıtlarının ayrıştırılması, sayaçlar, IP ve zaman analizi, kurgusal örnek dosya, pencere, ayarlar ve özet kartları | Tamamlandı. Okuyucu ve arayüz ayrı çalışıyor. |
| 2. Arayüzün tamamlanması | Giriş kayıtları tablosu, filtreler, şüpheli giriş denemeleri, tespit nedeni ve durum alanı | Planlandı |
| 3. Okuyucunun arayüze bağlanması | Dosya seçimi, süre ve eşik bilgilerinin analiz fonksiyonuna iletilmesi, kartların ve sonuç alanlarının güncellenmesi, ilgili kayıtların ve tespit nedenlerinin gösterilmesi | Planlandı |
| 4. Son kontroller ve raporlama | Terminal ve arayüz sonuçlarının karşılaştırılması, hatalı girdiler ve yeniden analiz, farklı test senaryoları, Kali Linux ortamından elde edilen SSH kayıtlarıyla doğrulama, CSV çıktısı ve belge güncellemesi | Planlandı |

## Kaynaklar

- [NIST SP 800-92 — Guide to Computer Security Log Management](https://csrc.nist.gov/pubs/sp/800/92/final)
- [Fail2Ban — Zaman aralığı ve deneme eşiği yapılandırmaları](https://github.com/fail2ban/fail2ban/blob/master/config/jail.conf)
- [OpenSSH — SSH dokümantasyonu](https://www.openssh.com/manual.html)
- [systemd — journalctl ile sistem günlüklerini inceleme](https://www.freedesktop.org/software/systemd/man/latest/journalctl.html)
- [RFC 5737 — Dokümantasyon için ayrılmış IPv4 adresleri](https://www.rfc-editor.org/rfc/rfc5737.html)
- [Python — Dosya okuma ve yazma işlemleri](https://docs.python.org/3/tutorial/inputoutput.html)
- [Python — Tarih, saat ve süre işlemleri](https://docs.python.org/3/library/datetime.html)
- [Python — Tkinter](https://docs.python.org/3/library/tkinter.html)
- [CustomTkinter — Arayüz bileşenleri](https://customtkinter.tomschimansky.com/documentation/)
- [Pillow — Image modülü](https://pillow.readthedocs.io/en/stable/reference/Image.html)
