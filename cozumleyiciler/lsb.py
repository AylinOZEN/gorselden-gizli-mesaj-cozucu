######## KÜTÜPHANELER ########

from PIL import Image


######## LSB İLE MESAJ ÇÖZÜMLEME ########

def lsb_mesaj_coz(dosya_yolu, bit_sayisi=1, kanal="RGB"):
    if type(bit_sayisi) is not int or bit_sayisi not in (1, 2, 3, 4):
        raise ValueError("Bit sayısı 1, 2, 3 veya 4 olmalıdır.")

    kanal_siralari = {
        "RGB": (0, 1, 2),
        "R": (0,),
        "G": (1,),
        "B": (2,)
    }

    if not isinstance(kanal, str) or kanal not in kanal_siralari:
        raise ValueError("Kanal RGB, R, G veya B olmalıdır.")

    kanal_indisleri = kanal_siralari[kanal]

    with Image.open(dosya_yolu) as goruntu:
        if goruntu.format not in ("PNG", "BMP"):
            raise ValueError("LSB çözümleme için PNG veya BMP görsel seçin.")

        if goruntu.mode not in ("RGB", "RGBA"):
            return None

        kapasite = (
            goruntu.width * goruntu.height
            * len(kanal_indisleri) * bit_sayisi // 8
        )

        pikseller = goruntu.load()
        uzunluk_metni = ""
        mesaj_uzunlugu = None
        mesaj_baytlari = bytearray()
        bayt = 0
        okunan_bit_sayisi = 0

        for satir in range(goruntu.height):
            for sutun in range(goruntu.width):
                piksel = pikseller[sutun, satir]

                for kanal_indisi in kanal_indisleri:
                    renk_degeri = piksel[kanal_indisi]

                    for bit_sirasi in range(bit_sayisi - 1, -1, -1):
                        bit = (renk_degeri >> bit_sirasi) & 1
                        bayt = bayt * 2 + bit
                        okunan_bit_sayisi += 1

                        if okunan_bit_sayisi < 8:
                            continue

                        if mesaj_uzunlugu is None:
                            karakter = chr(bayt)

                            if karakter in "0123456789":
                                uzunluk_metni += karakter

                                if len(uzunluk_metni) > len(str(kapasite)):
                                    return None

                            elif karakter == ":" and uzunluk_metni:
                                mesaj_uzunlugu = int(uzunluk_metni)
                                kalan_kapasite = kapasite - len(uzunluk_metni) - 1

                                if mesaj_uzunlugu <= 0 or mesaj_uzunlugu > kalan_kapasite:
                                    return None

                            else:
                                return None

                        else:
                            mesaj_baytlari.append(bayt)

                            if len(mesaj_baytlari) == mesaj_uzunlugu:
                                try:
                                    return mesaj_baytlari.decode("utf-8")
                                except UnicodeDecodeError:
                                    return None

                        bayt = 0
                        okunan_bit_sayisi = 0

    return None