######## KÜTÜPHANELER ########

from itertools import islice
from PIL import Image
import re


######## PVD ARALIKLARI ########

ARALIKLAR = (
    (0, 7),
    (8, 15),
    (16, 31),
    (32, 63),
    (64, 127),
    (128, 255)
)

EN_FAZLA_MESAJ_BAYTI = 2_000_000


######## PİKSEL ÇİFTLERİNİ OKUMA ########

def piksel_ciftlerini_oku(goruntu, tarama):
    pikseller = goruntu.load()
    ilk_piksel = None

    for satir in range(goruntu.height):
        if tarama == "Zikzak" and satir % 2:
            sutunlar = range(goruntu.width - 1, -1, -1)
        else:
            sutunlar = range(goruntu.width)

        for sutun in sutunlar:
            piksel = pikseller[sutun, satir]

            if ilk_piksel is None:
                ilk_piksel = piksel
            else:
                yield ilk_piksel, piksel
                ilk_piksel = None


######## SINIR KONTROLÜ ########

def cift_kullanilabilir(ilk_deger, ikinci_deger, ust_sinir):
    fark = ikinci_deger - ilk_deger
    degisim = ust_sinir - fark
    alt_yari = degisim // 2
    ust_yari = (degisim + 1) // 2

    if fark % 2:
        yeni_ilk = ilk_deger - ust_yari
        yeni_ikinci = ikinci_deger + alt_yari
    else:
        yeni_ilk = ilk_deger - alt_yari
        yeni_ikinci = ikinci_deger + ust_yari

    return 0 <= yeni_ilk <= 255 and 0 <= yeni_ikinci <= 255


######## PVD BİTLERİNİ ÇIKARMA ########

def pvd_bitlerini_oku(goruntu, kanal_indisleri, tarama, sinir_kontrolu):
    for ilk_piksel, ikinci_piksel in piksel_ciftlerini_oku(goruntu, tarama):
        for indis in kanal_indisleri:
            if indis is None:
                ilk_deger, ikinci_deger = ilk_piksel, ikinci_piksel
            else:
                ilk_deger = ilk_piksel[indis]
                ikinci_deger = ikinci_piksel[indis]

            fark = abs(ikinci_deger - ilk_deger)

            for alt_sinir, ust_sinir in ARALIKLAR:
                if alt_sinir <= fark <= ust_sinir:
                    break

            if sinir_kontrolu and not cift_kullanilabilir(
                ilk_deger, ikinci_deger, ust_sinir
            ):
                continue

            bit_sayisi = (ust_sinir - alt_sinir + 1).bit_length() - 1
            deger = fark - alt_sinir

            for bit_sirasi in range(bit_sayisi - 1, -1, -1):
                yield (deger >> bit_sirasi) & 1


######## BİTLERİ BAYTLARA DÖNÜŞTÜRME ########

def bitleri_bayta_cevir(bitler):
    bayt = 0
    bit_sayisi = 0

    for bit in bitler:
        bayt = bayt * 2 + bit
        bit_sayisi += 1

        if bit_sayisi == 8:
            yield bayt
            bayt = 0
            bit_sayisi = 0


######## UTF-8 METNİ OKUMA ########

def utf8_metni_oku(veri):
    try:
        metin = bytes(veri).decode("utf-8-sig")
    except UnicodeDecodeError:
        return None

    if not metin.strip():
        return None

    if any(
        not karakter.isprintable() and karakter not in "\n\r\t"
        for karakter in metin
    ):
        return None

    return metin


######## MESAJ UZUNLUĞUNU BELİRLEME ########

def pvd_metin_adaylarini_oku(veri):
    metin = veri.decode("utf-8", errors="replace")
    metin = "".join(
        karakter if karakter != "\ufffd" and (
            karakter.isprintable() or karakter in "\n\r\t"
        ) else "\0"
        for karakter in metin
    )

    desen = r"\b[A-Za-z][A-Za-z0-9_-]{1,31}\{[^{}\r\n]{3,200}\}"
    adaylar = []

    for parca in metin.split("\0"):
        parca = parca.strip()
        bayrak_var = re.search(desen, parca) is not None

        yeterli_metin = (
            len(parca) >= 16
            and len(set(parca)) >= 5
            and sum(karakter.isalpha() for karakter in parca) >= 8
        )

        if (bayrak_var or yeterli_metin) and parca not in adaylar:
            adaylar.append(parca)

    if not adaylar:
        return None

    bayraklar = list(dict.fromkeys(
        bayrak
        for aday in adaylar
        for bayrak in re.findall(desen, aday)
    ))

    secilenler = sorted(
        adaylar,
        key=lambda aday: (bool(re.search(desen, aday)), len(aday)),
        reverse=True
    )[:3]

    sonuc = "Okunabilir metin adayları (mesaj uzunluğu doğrulanmadı):\n"
    sonuc += "\n\n".join(secilenler)

    if bayraklar:
        sonuc = (
            "Öne çıkan bayrak adayları:\n"
            + "\n".join(bayraklar)
            + "\n\n"
            + sonuc
        )
    else:
        sonuc = (
            "Tam bir mesaj doğrulanamadı. Aşağıdaki parçalar yanlış "
            "kanal veya tarama ayarında da çıkabilir.\n\n"
            + sonuc
        )

    return sonuc


def pvd_mesajini_oku(baytlar, kapasite, mesaj_bayt_sayisi):
    baytlar = iter(baytlar)

    if mesaj_bayt_sayisi is not None:
        veri = bytes(islice(baytlar, mesaj_bayt_sayisi))
        if len(veri) != mesaj_bayt_sayisi:
            return None
        return utf8_metni_oku(veri)

    baslangic = bytearray()

    for bayt in baytlar:
        if 48 <= bayt <= 57:
            baslangic.append(bayt)
            if len(baslangic) > len(str(kapasite)):
                break

        elif bayt == 58 and baslangic:
            uzunluk = int(baslangic.decode("ascii"))
            sinir = min(
                kapasite - len(baslangic) - 1,
                EN_FAZLA_MESAJ_BAYTI
            )

            if not 0 < uzunluk <= sinir:
                return None

            veri = bytes(islice(baytlar, uzunluk))
            if len(veri) != uzunluk:
                return None

            return utf8_metni_oku(veri)

        else:
            baslangic.append(bayt)
            break
    else:
        return None

    if baslangic[-1] == 0:
        metin = utf8_metni_oku(baslangic[:-1])
        if metin is not None:
            return metin

    else:
        for bayt in baytlar:
            baslangic.append(bayt)

            if bayt == 0:
                metin = utf8_metni_oku(baslangic[:-1])
                if metin is not None:
                    return metin
                break

            if len(baslangic) >= EN_FAZLA_MESAJ_BAYTI:
                break

    kalan = max(
        0,
        min(kapasite, EN_FAZLA_MESAJ_BAYTI) - len(baslangic)
    )
    veri = bytes(baslangic) + bytes(islice(baytlar, kalan))

    return pvd_metin_adaylarini_oku(veri)


######## OTOMATİK KANAL VE TARAMA DENEMESİ ########

def pvd_otomatik_coz(
    dosya_yolu,
    kanal,
    tarama,
    mesaj_bayt_sayisi,
    sinir_kontrolu
):
    with Image.open(dosya_yolu) as goruntu:
        if goruntu.format not in ("PNG", "BMP"):
            raise ValueError(
                "PVD çözümleme için PNG veya BMP görsel seçin."
            )

        if goruntu.mode not in ("L", "RGB", "RGBA"):
            raise ValueError(
                "PVD için 8-bit gri, RGB veya RGBA görsel seçin."
            )

        cift_sayisi = goruntu.width * goruntu.height // 2

        if kanal == "Otomatik":
            kanallar = ["Gri"] if goruntu.mode == "L" else [
                "Gri", "R", "G", "B", "RGB"
            ]
        else:
            kanallar = [kanal]

    taramalar = (
        ["Zikzak", "Düz"]
        if tarama == "Otomatik"
        else [tarama]
    )

    sonuc_gruplari = {}
    deneme_sayisi = 0
    desen = r"\b[A-Za-z][A-Za-z0-9_-]{1,31}\{[^{}\r\n]{3,200}\}"

    for denenen_kanal in kanallar:
        kanal_sayisi = 3 if denenen_kanal == "RGB" else 1
        kapasite = cift_sayisi * kanal_sayisi * 7 // 8

        if (
            mesaj_bayt_sayisi is not None
            and mesaj_bayt_sayisi > kapasite
        ):
            continue

        for denenen_tarama in taramalar:
            deneme_sayisi += 1

            metin = pvd_mesaj_coz(
                dosya_yolu,
                kanal=denenen_kanal,
                tarama=denenen_tarama,
                mesaj_bayt_sayisi=mesaj_bayt_sayisi,
                sinir_kontrolu=sinir_kontrolu
            )

            if metin is None:
                continue

            if re.search(desen, metin):
                puan = 3
            elif metin.startswith("Tam bir mesaj doğrulanamadı."):
                puan = 1
            else:
                puan = 2

            ayar = (
                f"Kanal: {denenen_kanal} | "
                f"Tarama: {denenen_tarama}"
            )

            if metin not in sonuc_gruplari:
                sonuc_gruplari[metin] = (puan, [])

            sonuc_gruplari[metin][1].append(ayar)

    if deneme_sayisi == 0:
        raise ValueError(
            "Mesaj bayt sayısı görselin kapasitesinden büyük."
        )

    if not sonuc_gruplari:
        return None

    en_yuksek_puan = max(
        puan for puan, ayarlar in sonuc_gruplari.values()
    )
    alt_puan = 2 if en_yuksek_puan >= 2 else 1

    secilenler = [
        (metin, ayarlar)
        for metin, (puan, ayarlar) in sorted(
            sonuc_gruplari.items(),
            key=lambda sonuc: sonuc[1][0],
            reverse=True
        )
        if puan >= alt_puan
    ]

    secilenler = [
        (metin, ayarlar)
        for metin, ayarlar in secilenler
        if not any(
            diger != metin and diger.startswith(metin)
            for diger, diger_ayarlar in secilenler
        )
    ]

    sonuc = (
        "Otomatik denemede öne çıkan sonuçlar "
        "(kesin doğrulama değildir):\n\n"
    )

    if len(secilenler) > 1:
        sonuc += (
            "Birden fazla farklı aday var; "
            "tek bir mesaj kesinleştirilemedi.\n\n"
        )

    return sonuc + "\n\n".join(
        "\n".join(ayarlar) + "\n\n" + metin
        for metin, ayarlar in secilenler
    )


######## KLASİK PVD İLE MESAJ ÇÖZÜMLEME ########

def pvd_mesaj_coz(
    dosya_yolu,
    kanal="Gri",
    tarama="Zikzak",
    mesaj_bayt_sayisi=None,
    sinir_kontrolu=True
):
    kanallar = {
        "Gri": (None,),
        "RGB": (0, 1, 2),
        "R": (0,),
        "G": (1,),
        "B": (2,)
    }

    if (
        not isinstance(kanal, str)
        or kanal not in (*kanallar, "Otomatik")
        or tarama not in ("Zikzak", "Düz", "Otomatik")
    ):
        raise ValueError(
            "Geçerli bir PVD kanalı ve tarama sırası seçin."
        )

    if mesaj_bayt_sayisi is not None and (
        type(mesaj_bayt_sayisi) is not int
        or not 0 < mesaj_bayt_sayisi <= EN_FAZLA_MESAJ_BAYTI
    ):
        raise ValueError(
            "Mesaj bayt sayısı 1 ile 2000000 arasında olmalıdır."
        )

    if kanal == "Otomatik" or tarama == "Otomatik":
        return pvd_otomatik_coz(
            dosya_yolu,
            kanal,
            tarama,
            mesaj_bayt_sayisi,
            sinir_kontrolu
        )

    with Image.open(dosya_yolu) as goruntu:
        if goruntu.format not in ("PNG", "BMP"):
            raise ValueError(
                "PVD çözümleme için PNG veya BMP görsel seçin."
            )

        if goruntu.mode not in ("L", "RGB", "RGBA"):
            raise ValueError(
                "PVD için 8-bit gri, RGB veya RGBA görsel seçin."
            )

        if kanal == "Gri":
            goruntu = goruntu.convert("L")
        elif goruntu.mode == "L":
            goruntu = goruntu.convert("RGB")

        kapasite = (
            goruntu.width * goruntu.height // 2
            * len(kanallar[kanal]) * 7 // 8
        )

        if (
            mesaj_bayt_sayisi is not None
            and mesaj_bayt_sayisi > kapasite
        ):
            raise ValueError(
                "Mesaj bayt sayısı görselin kapasitesinden büyük."
            )

        bitler = pvd_bitlerini_oku(
            goruntu,
            kanallar[kanal],
            tarama,
            sinir_kontrolu
        )

        baytlar = bitleri_bayta_cevir(bitler)

        return pvd_mesajini_oku(
            baytlar,
            kapasite,
            mesaj_bayt_sayisi
        )