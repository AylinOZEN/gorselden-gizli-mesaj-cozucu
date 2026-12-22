######## KÜTÜPHANELER ########

import re
import numpy as np
from PIL import Image


######## OKUMA SINIRI VE TERS BAYT TABLOSU ########

EN_FAZLA_BAYT = 2_000_000

TERS_BAYTLAR = bytes(
    int(f"{deger:08b}"[::-1], 2)
    for deger in range(256)
)

BAYRAK_DESENI = re.compile(
    r"\b[A-Za-z][A-Za-z0-9_-]{1,31}\{[^{}\r\n]{3,200}\}"
)

ETIKETLI_BAYRAK_DESENI = re.compile(
    r"\b(?:flag|bayrak)\s*(?:is|:|=)\s*([^\s]{3,200})",
    re.IGNORECASE
)


######## SEÇİLEN KANALLARDAN LSB BAYTLARINI OKUMA ########

def lsb_baytlarini_oku(goruntu, bit_sayisi, indisler):
    renk_sayisi = (
        EN_FAZLA_BAYT * 8 + bit_sayisi - 1
    ) // bit_sayisi

    piksel_sayisi = (
        renk_sayisi + len(indisler) - 1
    ) // len(indisler)

    satir_sayisi = min(
        goruntu.height,
        (piksel_sayisi + goruntu.width - 1) // goruntu.width
    )

    kesit = goruntu.crop(
        (0, 0, goruntu.width, satir_sayisi)
    ).convert("RGB")

    pikseller = np.asarray(
        kesit,
        dtype=np.uint8
    ).reshape(-1, 3)

    degerler = pikseller[
        :, list(indisler)
    ].reshape(-1)[:renk_sayisi]

    siralar = np.arange(
        bit_sayisi - 1,
        -1,
        -1,
        dtype=np.uint8
    )

    bitler = (
        (degerler[:, None] >> siralar) & 1
    ).reshape(-1)

    tam_bit_sayisi = len(bitler) // 8 * 8

    return np.packbits(
        bitler[:tam_bit_sayisi]
    ).tobytes()[:EN_FAZLA_BAYT]


######## TAM UTF-8 MESAJINI OKUMA ########

def utf8_mesajini_oku(veri):
    try:
        metin = veri.decode("utf-8-sig")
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


######## BAŞLIKSIZ VERİNİN OKUNABİLİR BÖLÜMÜNÜ ALMA ########

def okunabilir_on_eki_oku(veri):
    veri = veri.split(b"\x00", 1)[0]

    try:
        metin = veri.decode("utf-8-sig")
    except UnicodeDecodeError as hata:
        metin = veri[:hata.start].decode("utf-8-sig")

    for sira, karakter in enumerate(metin):
        if (
            not karakter.isprintable()
            and karakter not in "\n\r\t"
        ):
            metin = metin[:sira]
            break

    if len(metin.strip()) < 8 or len(set(metin)) < 3:
        return None

    if sum(karakter.isalpha() for karakter in metin) < 3:
        return None

    return metin


######## MESAJ BAŞLIKLARINI VE HAM METNİ KONTROL ETME ########

def mesaj_adaylarini_oku(veri):
    baslik = re.match(
        rb"([0-9]{1,10}):",
        veri[:11]
    )

    if baslik:
        uzunluk = int(baslik.group(1))
        baslangic = baslik.end()

        if not 0 < uzunluk <= len(veri) - baslangic:
            return []

        metin = utf8_mesajini_oku(
            veri[baslangic:baslangic + uzunluk]
        )

        if metin is not None:
            return [(100, metin, True)]

        return []

    adaylar = []

    for bayt_sirasi in ("big", "little"):
        if len(veri) < 5:
            continue

        uzunluk = int.from_bytes(
            veri[:4],
            bayt_sirasi
        )

        if not 0 < uzunluk <= len(veri) - 4:
            continue

        govde = veri[4:4 + uzunluk]
        metin = utf8_mesajini_oku(govde)

        if metin is not None:
            adaylar.append((80, metin, True))

    metin = okunabilir_on_eki_oku(veri)

    if metin is not None:
        puan = 40 if BAYRAK_DESENI.search(metin) else 20
        adaylar.append((puan, metin, False))

    return adaylar


######## ÇIKARILAN METNİ SONUÇ ALANINA HAZIRLAMA ########

def sonucu_hazirla(metin, uzunluk_dogrulandi):
    bayraklar = list(dict.fromkeys(
        BAYRAK_DESENI.findall(metin)
        + ETIKETLI_BAYRAK_DESENI.findall(metin)
    ))

    if uzunluk_dogrulandi:
        return metin

    if bayraklar:
        return (
            "Öne çıkan bayrak adayları:\n"
            + "\n".join(bayraklar)
            + "\n\nOkunabilir metin adayı "
            "(mesaj uzunluğu doğrulanmadı):\n"
            + metin
        )

    return (
        "Okunabilir metin adayı "
        "(mesaj uzunluğu doğrulanmadı):\n"
        + metin
    )


######## LSB İLE MESAJ ÇÖZÜMLEME ########

def lsb_mesaj_coz(dosya_yolu, bit_sayisi=1, kanal="RGB"):
    bit_otomatik = (
        isinstance(bit_sayisi, str)
        and bit_sayisi == "Otomatik"
    )

    if not bit_otomatik and (
        type(bit_sayisi) is not int
        or bit_sayisi not in (1, 2, 3, 4)
    ):
        raise ValueError(
            "Bit sayısı Otomatik, 1, 2, 3 veya 4 olmalıdır."
        )

    kanallar = {
        "RGB": (0, 1, 2),
        "R": (0,),
        "G": (1,),
        "B": (2,)
    }

    if (
        not isinstance(kanal, str)
        or kanal not in (*kanallar, "Otomatik")
    ):
        raise ValueError(
            "Kanal Otomatik, RGB, R, G veya B olmalıdır."
        )

    otomatik = bit_otomatik or kanal == "Otomatik"
    bitler = (1, 2, 3, 4) if bit_otomatik else (bit_sayisi,)
    kanal_adlari = (
        tuple(kanallar)
        if kanal == "Otomatik"
        else (kanal,)
    )
    adaylar = []

    with Image.open(dosya_yolu) as goruntu:
        if goruntu.format not in ("PNG", "BMP"):
            raise ValueError(
                "LSB çözümleme için PNG veya BMP görsel seçin."
            )

        if goruntu.mode not in ("RGB", "RGBA"):
            return None

        for denenen_bit in bitler:
            for denenen_kanal in kanal_adlari:
                veri = lsb_baytlarini_oku(
                    goruntu,
                    denenen_bit,
                    kanallar[denenen_kanal]
                )

                for sira, baytlar in enumerate(
                    (veri, veri.translate(TERS_BAYTLAR))
                ):
                    for puan, metin, dogrulandi in mesaj_adaylarini_oku(baytlar):
                        adaylar.append((
                            puan,
                            -sira,
                            len(metin),
                            metin,
                            dogrulandi,
                            denenen_bit,
                            denenen_kanal
                        ))

    if not adaylar:
        return None

    if not otomatik:
        _, _, _, metin, dogrulandi, _, _ = max(adaylar)
        return sonucu_hazirla(metin, dogrulandi)

    en_yuksek_puan = max(aday[0] for aday in adaylar)
    alt_puan = 80 if en_yuksek_puan >= 80 else en_yuksek_puan
    sonuc_gruplari = {}

    for puan, sira, uzunluk, metin, dogrulandi, bit, kanal_adi in sorted(
        adaylar,
        key=lambda aday: aday[:3],
        reverse=True
    ):
        if puan < alt_puan:
            continue

        ayar = f"Bit sayısı: {bit} | Kanal: {kanal_adi}"

        if sira < 0:
            ayar += " | Bayt içi bit sırası: ters"

        if metin not in sonuc_gruplari:
            sonuc_gruplari[metin] = (dogrulandi, [])

        if ayar not in sonuc_gruplari[metin][1]:
            sonuc_gruplari[metin][1].append(ayar)

    sonuc = "Otomatik LSB denemesinde öne çıkan sonuçlar:\n\n"

    if len(sonuc_gruplari) > 1:
        sonuc += (
            "Birden fazla farklı aday var; "
            "tek bir mesaj kesinleştirilemedi.\n\n"
        )

    return sonuc + "\n\n".join(
        "\n".join(ayarlar)
        + "\n\n"
        + sonucu_hazirla(metin, dogrulandi)
        for metin, (dogrulandi, ayarlar) in sonuc_gruplari.items()
    )