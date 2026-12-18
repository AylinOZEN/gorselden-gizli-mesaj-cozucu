######## KÜTÜPHANELER ########

from itertools import islice
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image


######## JPEG ZİKZAK SIRASI VE MESAJ SINIRI ########

ZIKZAK = (
    0, 1, 8, 16, 9, 2, 3, 10,
    17, 24, 32, 25, 18, 11, 4, 5,
    12, 19, 26, 33, 40, 48, 41, 34,
    27, 20, 13, 6, 7, 14, 21, 28,
    35, 42, 49, 56, 57, 50, 43, 36,
    29, 22, 15, 23, 30, 37, 44, 51,
    58, 59, 52, 45, 38, 31, 39, 46,
    53, 60, 61, 54, 47, 55, 62, 63
)

EN_FAZLA_MESAJ_BAYTI = 2_000_000


######## JPEG KENAR BLOKLARINI KAYBETMEDEN OKUMA ########

def jpeg_katsayilarini_oku(dosya_yolu, jpeglib):
    jpeg = jpeglib.read_dct(str(dosya_yolu))

    if jpeg.num_components != 3:
        return jpeg

    dikey = max(int(faktor[0]) for faktor in jpeg.samp_factor)
    yatay = max(int(faktor[1]) for faktor in jpeg.samp_factor)

    yukseklik = (
        (jpeg.height + 8 * dikey - 1)
        // (8 * dikey) * (8 * dikey)
    )

    genislik = (
        (jpeg.width + 8 * yatay - 1)
        // (8 * yatay) * (8 * yatay)
    )

    if (yukseklik, genislik) == (jpeg.height, jpeg.width):
        return jpeg

    veri = bytearray(jpeg.content)
    konum = 2
    cerceve = None

    while konum + 3 < len(veri):
        if veri[konum] != 255:
            raise ValueError("JPEG başlığı okunamadı.")

        while konum < len(veri) and veri[konum] == 255:
            konum += 1

        if konum >= len(veri):
            raise ValueError("JPEG başlığı eksik.")

        isaret = veri[konum]
        konum += 1

        if isaret in (216, 217) or 208 <= isaret <= 215:
            return jpeg

        uzunluk = int.from_bytes(
            veri[konum:konum + 2],
            "big"
        )

        if uzunluk < 2 or konum + uzunluk > len(veri):
            raise ValueError("JPEG bölüm uzunluğu geçersiz.")

        if isaret in (192, 193):
            cerceve = konum

        elif isaret == 194:
            return jpeg

        elif isaret == 218:
            if (
                cerceve is None
                or uzunluk < 3
                or veri[konum + 2] != 3
            ):
                return jpeg

            break

        konum += uzunluk
    else:
        return jpeg

    if cerceve is None or max(yukseklik, genislik) > 65535:
        raise ValueError("Bu JPEG boyutunda kenar blokları okunamıyor.")

    veri[cerceve + 3:cerceve + 5] = yukseklik.to_bytes(2, "big")
    veri[cerceve + 5:cerceve + 7] = genislik.to_bytes(2, "big")

    with TemporaryDirectory(prefix="gorsel_jsteg_") as klasor:
        gecici_yol = Path(klasor) / "kenar_bloklari.jpg"
        gecici_yol.write_bytes(veri)

        tam_jpeg = jpeglib.read_dct(str(gecici_yol))
        tam_jpeg.load()

        return tam_jpeg


######## JPEG BLOKLARINI DOSYA SIRASIYLA OKUMA ########

def jpeg_bloklarini_oku(jpeg, tum_kanallar):
    diziler = [jpeg.Y]

    if jpeg.num_components == 3:
        diziler.extend([jpeg.Cb, jpeg.Cr])

    if jpeg.num_components == 1:
        for satir in range(diziler[0].shape[0]):
            for sutun in range(diziler[0].shape[1]):
                yield diziler[0][satir, sutun]

        return

    ornekleme = jpeg.samp_factor

    en_buyuk_dikey = max(
        int(faktor[0]) for faktor in ornekleme
    )

    en_buyuk_yatay = max(
        int(faktor[1]) for faktor in ornekleme
    )

    mcu_satirlari = (
        (jpeg.height + 8 * en_buyuk_dikey - 1)
        // (8 * en_buyuk_dikey)
    )

    mcu_sutunlari = (
        (jpeg.width + 8 * en_buyuk_yatay - 1)
        // (8 * en_buyuk_yatay)
    )

    for mcu_satiri in range(mcu_satirlari):
        for mcu_sutunu in range(mcu_sutunlari):
            for kanal, dizi in enumerate(diziler):
                if not tum_kanallar and kanal != 0:
                    continue

                dikey, yatay = map(int, ornekleme[kanal])

                for alt_satir in range(dikey):
                    for alt_sutun in range(yatay):
                        satir = mcu_satiri * dikey + alt_satir
                        sutun = mcu_sutunu * yatay + alt_sutun

                        if (
                            satir < dizi.shape[0]
                            and sutun < dizi.shape[1]
                        ):
                            yield dizi[satir, sutun]


######## JSTEG BİTLERİNİ ÇIKARMA ########

def jsteg_bitlerini_oku(jpeg, bicim):
    klasik = bicim == "Klasik JSteg"
    sira = ZIKZAK if klasik else ZIKZAK[1:]

    for blok in jpeg_bloklarini_oku(
        jpeg,
        tum_kanallar=klasik
    ):
        degerler = blok.reshape(64)

        for konum in sira:
            deger = int(degerler[konum])

            if klasik:
                if deger in (0, 1):
                    continue
            elif abs(deger) <= 1:
                continue

            yield deger & 1


######## BİTLERİ SAYIYA VE BAYTA DÖNÜŞTÜRME ########

def bit_sayisini_oku(bitler, adet):
    deger = 0

    for _ in range(adet):
        deger = deger * 2 + next(bitler)

    return deger


def jsteg_baytlarini_oku(bitler, kucuk_bit_once=False):
    while True:
        grup = list(islice(bitler, 8))

        if len(grup) != 8:
            return

        if kucuk_bit_once:
            yield sum(
                bit << sira
                for sira, bit in enumerate(grup)
            )
        else:
            deger = 0

            for bit in grup:
                deger = deger * 2 + bit

            yield deger


######## JSTEG BAŞLIĞINI VE MESAJINI OKUMA ########

def jsteg_verisini_oku(jpeg, bicim):
    bitler = iter(jsteg_bitlerini_oku(jpeg, bicim))

    kapasite = sum(
        dizi.size
        for dizi in [jpeg.Y, jpeg.Cb, jpeg.Cr]
        if dizi is not None
    ) // 8

    if bicim == "Klasik JSteg":
        try:
            uzunluk_bitleri = bit_sayisini_oku(bitler, 5)

            if not 1 <= uzunluk_bitleri <= 31:
                return None

            uzunluk = bit_sayisini_oku(
                bitler,
                uzunluk_bitleri
            )

        except StopIteration:
            return None

        if uzunluk.bit_length() != uzunluk_bitleri:
            return None

        baytlar = jsteg_baytlarini_oku(bitler)

    else:
        baytlar = jsteg_baytlarini_oku(
            bitler,
            kucuk_bit_once=True
        )

        baslik = bytes(islice(baytlar, 9))

        if len(baslik) != 9 or baslik[:5] != b"jsteg":
            return None

        uzunluk = int.from_bytes(
            baslik[5:9],
            "little"
        )

    if not 0 < uzunluk <= min(
        kapasite,
        EN_FAZLA_MESAJ_BAYTI
    ):
        return None

    veri = bytes(islice(baytlar, uzunluk))

    if len(veri) != uzunluk:
        return None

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


######## JSTEG İLE MESAJ ÇÖZÜMLEME ########

def jsteg_mesaj_coz(dosya_yolu, bicim="Otomatik"):
    if bicim not in (
        "Otomatik",
        "Klasik JSteg",
        "Go JSteg"
    ):
        raise ValueError("Geçerli bir JSteg biçimi seçin.")

    with Image.open(dosya_yolu) as goruntu:
        if goruntu.format != "JPEG":
            raise ValueError(
                "JSteg çözümleme için JPG veya JPEG görsel seçin."
            )

        if goruntu.mode not in ("RGB", "L"):
            raise ValueError(
                "JSteg için gri veya RGB JPEG görsel seçin."
            )

    try:
        import jpeglib

    except ImportError as hata:
        raise RuntimeError(
            "JSteg kütüphaneleri kurulu değil. "
            "requirements.txt dosyasındaki paketleri kurun."
        ) from hata

    try:
        jpeg = jpeg_katsayilarini_oku(
            dosya_yolu,
            jpeglib
        )

        if jpeg.num_components not in (1, 3):
            raise ValueError("Bu JPEG renk düzeni desteklenmiyor.")

        if bicim == "Otomatik":
            bicimler = ("Go JSteg", "Klasik JSteg")
        else:
            bicimler = (bicim,)

        for secim in bicimler:
            mesaj = jsteg_verisini_oku(jpeg, secim)

            if mesaj is not None:
                return mesaj

    except (OSError, ValueError):
        raise

    except Exception as hata:
        raise ValueError(
            "JPEG katsayıları okunamadı. Geçerli bir JPEG seçin."
        ) from hata

    return None