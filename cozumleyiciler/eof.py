######## KÜTÜPHANELER ########

from pathlib import Path
from zlib import crc32


######## PNG İMZASI VE OKUMA SINIRLARI ########

PNG_IMZASI = b"\x89PNG\r\n\x1a\n"
EN_FAZLA_METIN_BAYTI = 2_000_000
EN_FAZLA_PARCA = 100_000


######## PNG SONUNDAKİ EK VERİYİ OKUMA ########

def png_ek_verisini_oku(dosya_yolu):
    with Path(dosya_yolu).open("rb") as dosya:
        if dosya.read(8) != PNG_IMZASI:
            raise ValueError("EOF çözümleme için PNG görsel seçin.")

        dosya.seek(0, 2)
        dosya_boyutu = dosya.tell()
        dosya.seek(8)
        veri_parcasi_var = False

        for sira in range(EN_FAZLA_PARCA):
            baslik = dosya.read(8)

            if len(baslik) != 8:
                raise ValueError(
                    "PNG dosyasının bitiş bölümü bulunamadı."
                )

            uzunluk = int.from_bytes(baslik[:4], "big")
            parca_turu = baslik[4:]

            if (
                uzunluk > 2_147_483_647
                or not parca_turu.isalpha()
                or dosya.tell() + uzunluk + 4 > dosya_boyutu
            ):
                raise ValueError(
                    "PNG bölüm yapısı eksik veya geçersiz."
                )

            if sira == 0 and (
                parca_turu != b"IHDR" or uzunluk != 13
            ):
                raise ValueError("PNG başlangıç bölümü geçersiz.")

            if parca_turu == b"IDAT":
                veri_parcasi_var = True

            if parca_turu == b"IEND":
                if uzunluk != 0 or not veri_parcasi_var:
                    raise ValueError("PNG bitiş bölümü geçersiz.")

                beklenen_crc = crc32(b"IEND").to_bytes(4, "big")

                if dosya.read(4) != beklenen_crc:
                    raise ValueError(
                        "PNG bitiş bölümünün kontrol değeri hatalı."
                    )

                ek_veri = dosya.read(EN_FAZLA_METIN_BAYTI + 1)

                if len(ek_veri) > EN_FAZLA_METIN_BAYTI:
                    raise ValueError(
                        "PNG sonundaki ek veri 2 MB sınırını aşıyor."
                    )

                return ek_veri

            dosya.seek(uzunluk + 4, 1)

        raise ValueError("PNG bölüm sayısı okuma sınırını aşıyor.")


######## EOF İLE METİN ÇÖZÜMLEME ########

def eof_mesaj_coz(dosya_yolu):
    veri = png_ek_verisini_oku(dosya_yolu)

    if not veri:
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