######## KÜTÜPHANELER ########

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image, ImageTk
from cozumleyiciler.lsb import lsb_mesaj_coz
from cozumleyiciler.pvd import pvd_mesaj_coz
from cozumleyiciler.jsteg import jsteg_mesaj_coz
from cozumleyiciler.eof import eof_mesaj_coz
from queue import Queue, Empty
from threading import Thread

######## SEÇİLEN GÖRSELİN BİLGİLERİ ########

secili_dosya_yolu = None
onizleme_resmi = None


######## GÖRSEL SEÇME VE ÖNİZLEME FONKSİYONU ########

def gorsel_sec():
    global secili_dosya_yolu, onizleme_resmi

    dosya_yolu = filedialog.askopenfilename(
        parent=pencere,
        title="Bir görsel seçin",
        filetypes=[
            ("Görseller", "*.png *.bmp *.jpg *.jpeg"),
            ("Tüm dosyalar", "*.*")
        ]
    )

    if not dosya_yolu:
        return

    try:
        with Image.open(dosya_yolu) as goruntu:
            genislik, yukseklik = goruntu.size
            dosya_bicimi = goruntu.format
            onizleme = goruntu.convert("RGBA")

        onizleme.thumbnail((700, 200), Image.Resampling.LANCZOS)

        yeni_onizleme = ctk.CTkImage(
            light_image=onizleme,
            dark_image=onizleme,
            size=onizleme.size
        )

    except (OSError, ValueError, Image.DecompressionBombError):
        messagebox.showerror(
            "Görsel açılamadı",
            "Dosya okunamadı. Geçerli bir görsel seçin.",
            parent=pencere
        )
        return

    secili_dosya_yolu = dosya_yolu
    onizleme_resmi = yeni_onizleme

    onizleme_alani.configure(
        image=onizleme_resmi,
        text=""
    )

    bilgi_etiketi.configure(
        text=(
            f"{Path(dosya_yolu).name}\n"
            f"{genislik} × {yukseklik} piksel | {dosya_bicimi}"
        )
    )
    sonucu_goster("")

######## SONUÇ ALANINI GÜNCELLEME FONKSİYONU ########

def sonucu_goster(metin):
    sonuc_alani.configure(state="normal")
    sonuc_alani.delete("1.0", "end")
    sonuc_alani.insert("1.0", metin)
    sonuc_alani.configure(state="disabled")


######## ÇÖZÜMLEME AYARLARINI GÜNCELLEME FONKSİYONU ########

def ayar_degisti(secim=None):
    sonucu_goster("")

######## YÖNTEM DEĞİŞTİRME FONKSİYONU ########

def yontem_degisti():
    sonucu_goster("")

######## LSB ÇÖZÜMLEME FONKSİYONU ########

def lsb_cozumle():
    if secili_dosya_yolu is None:
        messagebox.showwarning(
            "Görsel seçilmedi",
            "Önce bir görsel seçin.",
            parent=pencere
        )
        return

    dosya_yolu = secili_dosya_yolu
    bit_secimi_metni = bit_secimi.get()
    secilen_kanal = kanal_secimi.get()
    sonuclar = Queue()

    lsb_cozumle_butonu.configure(
        state="disabled",
        text="Çözümleniyor…"
    )
    sonucu_goster("LSB çözümlemesi sürüyor; lütfen bekleyin.")

    def arka_planda_coz():
        try:
            bit = (
                "Otomatik"
                if bit_secimi_metni == "Otomatik"
                else int(bit_secimi_metni)
            )

            mesaj = lsb_mesaj_coz(
                dosya_yolu,
                bit_sayisi=bit,
                kanal=secilen_kanal
            )
            sonuclar.put((mesaj, None))

        except Exception as hata:
            sonuclar.put((None, str(hata)))

    def sonucu_kontrol_et():
        try:
            mesaj, hata = sonuclar.get_nowait()
        except Empty:
            pencere.after(100, sonucu_kontrol_et)
            return

        lsb_cozumle_butonu.configure(
            state="normal",
            text="LSB ile Çözümle"
        )

        if (
            secili_dosya_yolu != dosya_yolu
            or yontem_sekmeleri.get() != "LSB"
            or bit_secimi.get() != bit_secimi_metni
            or kanal_secimi.get() != secilen_kanal
        ):
            return

        if hata is not None:
            sonucu_goster("Çözümleme tamamlanamadı.")
            messagebox.showerror(
                "Çözümleme hatası",
                hata,
                parent=pencere
            )

        elif mesaj is None:
            sonucu_goster(
                "Denenen bit ve kanal ayarlarıyla "
                "uyumlu bir mesaj bulunamadı."
            )

        else:
            sonucu_goster(mesaj)

    Thread(target=arka_planda_coz, daemon=True).start()
    pencere.after(100, sonucu_kontrol_et)

######## PVD ÇÖZÜMLEME FONKSİYONU ########

def pvd_cozumle():
    if secili_dosya_yolu is None:
        messagebox.showwarning(
            "Görsel seçilmedi",
            "Önce bir görsel seçin.",
            parent=pencere
        )
        return

    try:
        uzunluk = pvd_uzunluk_girisi.get().strip()

        if uzunluk and (
            not uzunluk.isascii()
            or not uzunluk.isdigit()
        ):
            raise ValueError(
                "Mesaj bayt sayısını pozitif tam sayı yazın "
                "veya boş bırakın."
            )

        ayarlar = {
            "kanal": pvd_kanal_secimi.get(),
            "tarama": pvd_tarama_secimi.get(),
            "mesaj_bayt_sayisi": int(uzunluk) if uzunluk else None,
            "sinir_kontrolu": bool(pvd_sinir_kontrolu.get())
        }

    except ValueError as hata:
        messagebox.showerror(
            "Çözümleme hatası",
            str(hata),
            parent=pencere
        )
        return

    dosya_yolu = secili_dosya_yolu
    sonuclar = Queue()

    pvd_cozumle_butonu.configure(
        state="disabled",
        text="Çözümleniyor…"
    )
    sonucu_goster("PVD çözümlemesi sürüyor; lütfen bekleyin.")

    def arka_planda_coz():
        try:
            mesaj = pvd_mesaj_coz(dosya_yolu, **ayarlar)
            sonuclar.put((mesaj, None))
        except Exception as hata:
            sonuclar.put((None, str(hata)))

    def sonucu_kontrol_et():
        try:
            mesaj, hata = sonuclar.get_nowait()
        except Empty:
            pencere.after(100, sonucu_kontrol_et)
            return

        pvd_cozumle_butonu.configure(
            state="normal",
            text="PVD ile Çözümle"
        )

        if (
            secili_dosya_yolu != dosya_yolu
            or yontem_sekmeleri.get() != "PVD"
            or pvd_kanal_secimi.get() != ayarlar["kanal"]
            or pvd_tarama_secimi.get() != ayarlar["tarama"]
            or pvd_uzunluk_girisi.get().strip() != uzunluk
            or bool(pvd_sinir_kontrolu.get()) != ayarlar["sinir_kontrolu"]
        ):
            return

        if hata is not None:
            sonucu_goster("Çözümleme tamamlanamadı.")
            messagebox.showerror(
                "Çözümleme hatası",
                hata,
                parent=pencere
            )

        elif mesaj is None:
            sonucu_goster(
                "Denenen PVD ayarlarıyla uyumlu bir "
                "UTF-8 mesaj bulunamadı."
            )

        else:
            sonucu_goster(mesaj)

    Thread(target=arka_planda_coz, daemon=True).start()
    pencere.after(100, sonucu_kontrol_et)


######## JSTEG ÇÖZÜMLEME FONKSİYONU ########

def jsteg_cozumle():
    if secili_dosya_yolu is None:
        messagebox.showwarning(
            "Görsel seçilmedi",
            "Önce bir görsel seçin.",
            parent=pencere
        )
        return

    try:
        mesaj = jsteg_mesaj_coz(
            secili_dosya_yolu,
            bicim=jsteg_bicim_secimi.get()
        )

    except (
        OSError,
        ValueError,
        RuntimeError,
        Image.DecompressionBombError
    ) as hata:
        sonucu_goster("Çözümleme tamamlanamadı.")

        messagebox.showerror(
            "Çözümleme hatası",
            str(hata),
            parent=pencere
        )
        return

    if mesaj is None:
        sonucu_goster(
            "Desteklenen JSteg biçimleriyle uyumlu "
            "bir UTF-8 mesaj bulunamadı."
        )
    else:
        sonucu_goster(mesaj)

######## EOF ÇÖZÜMLEME FONKSİYONU ########

def eof_cozumle():
    if secili_dosya_yolu is None:
        messagebox.showwarning(
            "Görsel seçilmedi",
            "Önce bir görsel seçin.",
            parent=pencere
        )
        return

    try:
        mesaj = eof_mesaj_coz(secili_dosya_yolu)

    except (OSError, ValueError) as hata:
        sonucu_goster("Çözümleme tamamlanamadı.")

        messagebox.showerror(
            "Çözümleme hatası",
            str(hata),
            parent=pencere
        )
        return

    if mesaj is None:
        sonucu_goster(
            "PNG sonunda okunabilir UTF-8 metin bulunamadı."
        )
    else:
        sonucu_goster(mesaj)


######## ANA PENCERE ########

ctk.set_appearance_mode("light")

pencere = ctk.CTk(fg_color="#F2F6F8")
pencere.title("Görselden Gizli Mesaj Çözücü")
pencere.geometry("960x720")
pencere.minsize(900, 700)

######## UYGULAMA SİMGESİ ########

varlik_klasoru = Path(__file__).resolve().parent / "varliklar"
pencere.iconbitmap(str(varlik_klasoru / "uygulama.ico"))

with Image.open(varlik_klasoru / "uygulama.png") as simge:
    logo_resmi = ctk.CTkImage(
        light_image=simge.copy(),
        size=(52, 52)
    )

######## EKRAN BAŞLIĞI ########

ust_alan = ctk.CTkFrame(
    pencere,
    fg_color="transparent"
)
ust_alan.pack(fill="x", padx=20, pady=(18, 12))

logo_etiketi = ctk.CTkLabel(
    ust_alan,
    image=logo_resmi,
    text="",
    width=52,
    height=52
)
logo_etiketi.pack(side="left", padx=(0, 14))

baslik_alani = ctk.CTkFrame(
    ust_alan,
    fg_color="transparent"
)
baslik_alani.pack(side="left")

baslik = ctk.CTkLabel(
    baslik_alani,
    text="Görselden Gizli Mesaj Çözücü",
    font=("Segoe UI", 22, "bold"),
    text_color="#183D44",
    height=28
)
baslik.pack(anchor="w")

alt_baslik = ctk.CTkLabel(
    baslik_alani,
    text="Görseli seçin, çözümleyin ve mesajı görüntüleyin.",
    font=("Segoe UI", 12),
    text_color="#64748B",
    height=20
)
alt_baslik.pack(anchor="w", pady=(2, 0))


######## BUTON ALANI ########

buton_alani = ctk.CTkFrame(
    pencere,
    fg_color="transparent"
)
buton_alani.pack(fill="x", padx=20, pady=(0, 12))


######## GÖRSEL SEÇME BUTONU ########

gorsel_sec_butonu = ctk.CTkButton(
    buton_alani,
    text="Görsel Seç",
    command=gorsel_sec,
    width=160,
    height=40,
    corner_radius=12,
    border_width=1,
    border_color="#B8D6D2",
    fg_color="#FFFFFF",
    hover_color="#E6F3EF",
    text_color="#0F766E",
    font=("Segoe UI", 13)
)
gorsel_sec_butonu.pack(side="left", padx=(0, 14))


######## YÖNTEM SEKMELERİ ########

yontem_sekmeleri = ctk.CTkTabview(
    buton_alani,
    height=150,
    corner_radius=14,
    border_width=1,
    fg_color="#FFFFFF",
    border_color="#D6E5E3",
    segmented_button_fg_color="#E6F3EF",
    segmented_button_selected_color="#B8D6D2",
    segmented_button_selected_hover_color="#A5C8C2",
    segmented_button_unselected_color="#E6F3EF",
    segmented_button_unselected_hover_color="#D6E5E3",
    segmented_button_font=("Segoe UI", 13, "bold"),
    text_color="#183D44",
    anchor="nw",
    command=yontem_degisti
)
yontem_sekmeleri.pack(side="left", fill="x", expand=True)

lsb_sekmesi = yontem_sekmeleri.add("LSB")
pvd_sekmesi = yontem_sekmeleri.add("PVD")
jsteg_sekmesi = yontem_sekmeleri.add("JSteg")
eof_sekmesi = yontem_sekmeleri.add("EOF")
yontem_sekmeleri.set("LSB")


######## LSB ÇÖZÜMLEME BUTONU ########

lsb_cozumle_butonu = ctk.CTkButton(
    lsb_sekmesi,
    text="LSB ile Çözümle",
    command=lsb_cozumle,
    width=160,
    height=40,
    corner_radius=12,
    fg_color="#0F766E",
    hover_color="#115E59",
    text_color="#FFFFFF",
    font=("Segoe UI", 13, "bold")
)
lsb_cozumle_butonu.pack(side="left", padx=12, pady=12)


######## LSB AYARLARI ########

bit_etiketi = ctk.CTkLabel(
    lsb_sekmesi,
    text="Bit sayısı:",
    text_color="#183D44",
    font=("Segoe UI", 13)
)
bit_etiketi.pack(side="left", padx=(0, 6))

bit_secimi = ctk.CTkOptionMenu(
    lsb_sekmesi,
    values=["Otomatik", "1", "2", "3", "4"],
    command=ayar_degisti,
    width=110,
    height=40,
    corner_radius=12,
    fg_color="#E6F3EF",
    button_color="#B8D6D2",
    button_hover_color="#A5C8C2",
    text_color="#183D44",
    dropdown_fg_color="#FFFFFF",
    dropdown_hover_color="#E6F3EF",
    dropdown_text_color="#183D44",
    font=("Segoe UI", 13),
    dropdown_font=("Segoe UI", 13)
)
bit_secimi.set("Otomatik")
bit_secimi.pack(side="left")

kanal_etiketi = ctk.CTkLabel(
    lsb_sekmesi,
    text="Kanal:",
    text_color="#183D44",
    font=("Segoe UI", 13)
)
kanal_etiketi.pack(side="left", padx=(16, 6))

kanal_secimi = ctk.CTkOptionMenu(
    lsb_sekmesi,
    values=["Otomatik","RGB", "R", "G", "B"],
    command=ayar_degisti,
    width=90,
    height=40,
    corner_radius=12,
    fg_color="#E6F3EF",
    button_color="#B8D6D2",
    button_hover_color="#A5C8C2",
    text_color="#183D44",
    dropdown_fg_color="#FFFFFF",
    dropdown_hover_color="#E6F3EF",
    dropdown_text_color="#183D44",
    font=("Segoe UI", 13),
    dropdown_font=("Segoe UI", 13)
)
kanal_secimi.set("Otomatik")
kanal_secimi.pack(side="left", padx=(0, 12))


######## PVD SEKMESİ ########

pvd_ust_satir = ctk.CTkFrame(
    pvd_sekmesi,
    fg_color="transparent"
)
pvd_ust_satir.pack(
    fill="x",
    padx=12,
    pady=(8, 6)
)

pvd_cozumle_butonu = ctk.CTkButton(
    pvd_ust_satir,
    text="PVD ile Çözümle",
    command=pvd_cozumle,
    width=160,
    height=36,
    corner_radius=12,
    fg_color="#0F766E",
    hover_color="#115E59",
    text_color="#FFFFFF",
    font=("Segoe UI", 13, "bold")
)
pvd_cozumle_butonu.pack(
    side="left",
    padx=(0, 12)
)

pvd_kanal_etiketi = ctk.CTkLabel(
    pvd_ust_satir,
    text="Kanal:",
    text_color="#183D44",
    font=("Segoe UI", 13)
)
pvd_kanal_etiketi.pack(
    side="left",
    padx=(0, 6)
)

pvd_kanal_secimi = ctk.CTkOptionMenu(
    pvd_ust_satir,
    values=["Otomatik", "Gri", "RGB", "R", "G", "B"],
    command=ayar_degisti,
    width=110,
    height=36,
    corner_radius=12,
    fg_color="#E6F3EF",
    button_color="#B8D6D2",
    button_hover_color="#A5C8C2",
    text_color="#183D44",
    dropdown_fg_color="#FFFFFF",
    dropdown_hover_color="#E6F3EF",
    dropdown_text_color="#183D44",
    font=("Segoe UI", 13),
    dropdown_font=("Segoe UI", 13)
)
pvd_kanal_secimi.set("Otomatik")
pvd_kanal_secimi.pack(side="left")

pvd_tarama_etiketi = ctk.CTkLabel(
    pvd_ust_satir,
    text="Tarama:",
    text_color="#183D44",
    font=("Segoe UI", 13)
)
pvd_tarama_etiketi.pack(
    side="left",
    padx=(12, 6)
)

pvd_tarama_secimi = ctk.CTkOptionMenu(
    pvd_ust_satir,
    values=["Otomatik", "Zikzak", "Düz"],
    command=ayar_degisti,
    width=100,
    height=36,
    corner_radius=12,
    fg_color="#E6F3EF",
    button_color="#B8D6D2",
    button_hover_color="#A5C8C2",
    text_color="#183D44",
    dropdown_fg_color="#FFFFFF",
    dropdown_hover_color="#E6F3EF",
    dropdown_text_color="#183D44",
    font=("Segoe UI", 13),
    dropdown_font=("Segoe UI", 13)
)
pvd_tarama_secimi.set("Otomatik")
pvd_tarama_secimi.pack(side="left")


######## PVD MESAJ UZUNLUĞU VE SINIR AYARI ########

pvd_alt_satir = ctk.CTkFrame(
    pvd_sekmesi,
    fg_color="transparent"
)
pvd_alt_satir.pack(
    fill="x",
    padx=12,
    pady=(0, 8)
)

pvd_uzunluk_etiketi = ctk.CTkLabel(
    pvd_alt_satir,
    text="Mesaj baytı:",
    text_color="#183D44",
    font=("Segoe UI", 13)
)
pvd_uzunluk_etiketi.pack(
    side="left",
    padx=(0, 6)
)

pvd_uzunluk_girisi = ctk.CTkEntry(
    pvd_alt_satir,
    placeholder_text="Boş: otomatik",
    width=130,
    height=30,
    corner_radius=10,
    fg_color="#F2F6F8",
    border_color="#B8D6D2",
    text_color="#183D44",
    placeholder_text_color="#64748B",
    font=("Segoe UI", 12)
)
pvd_uzunluk_girisi.pack(
    side="left",
    padx=(0, 16)
)
pvd_uzunluk_girisi.bind(
    "<KeyRelease>",
    ayar_degisti
)

pvd_sinir_kontrolu = ctk.CTkCheckBox(
    pvd_alt_satir,
    text="Klasik sınır kontrolü",
    command=ayar_degisti,
    checkbox_width=20,
    checkbox_height=20,
    corner_radius=5,
    fg_color="#0F766E",
    hover_color="#115E59",
    border_color="#B8D6D2",
    text_color="#183D44",
    font=("Segoe UI", 12)
)
pvd_sinir_kontrolu.select()
pvd_sinir_kontrolu.pack(side="left")


######## JSTEG SEKMESİ ########

jsteg_ust_satir = ctk.CTkFrame(
    jsteg_sekmesi,
    fg_color="transparent"
)
jsteg_ust_satir.pack(
    fill="x",
    padx=12,
    pady=(8, 6)
)

jsteg_cozumle_butonu = ctk.CTkButton(
    jsteg_ust_satir,
    text="JSteg ile Çözümle",
    command=jsteg_cozumle,
    width=160,
    height=36,
    corner_radius=12,
    fg_color="#0F766E",
    hover_color="#115E59",
    text_color="#FFFFFF",
    font=("Segoe UI", 13, "bold")
)
jsteg_cozumle_butonu.pack(
    side="left",
    padx=(0, 12)
)

jsteg_bicim_etiketi = ctk.CTkLabel(
    jsteg_ust_satir,
    text="Biçim:",
    text_color="#183D44",
    font=("Segoe UI", 13)
)
jsteg_bicim_etiketi.pack(
    side="left",
    padx=(0, 6)
)

jsteg_bicim_secimi = ctk.CTkOptionMenu(
    jsteg_ust_satir,
    values=["Otomatik", "Klasik JSteg", "Go JSteg"],
    command=ayar_degisti,
    width=160,
    height=36,
    corner_radius=12,
    fg_color="#E6F3EF",
    button_color="#B8D6D2",
    button_hover_color="#A5C8C2",
    text_color="#183D44",
    dropdown_fg_color="#FFFFFF",
    dropdown_hover_color="#E6F3EF",
    dropdown_text_color="#183D44",
    font=("Segoe UI", 13),
    dropdown_font=("Segoe UI", 13)
)
jsteg_bicim_secimi.set("Otomatik")
jsteg_bicim_secimi.pack(side="left")

jsteg_bilgi_etiketi = ctk.CTkLabel(
    jsteg_sekmesi,
    text="JPG/JPEG dosyalarındaki DCT katsayıları okunur.",
    text_color="#64748B",
    font=("Segoe UI", 12)
)
jsteg_bilgi_etiketi.pack(
    anchor="w",
    padx=12,
    pady=(0, 8)
)

######## EOF SEKMESİ ########

eof_cozumle_butonu = ctk.CTkButton(
    eof_sekmesi,
    text="EOF ile Çözümle",
    command=eof_cozumle,
    width=160,
    height=36,
    corner_radius=12,
    fg_color="#0F766E",
    hover_color="#115E59",
    text_color="#FFFFFF",
    font=("Segoe UI", 13, "bold")
)
eof_cozumle_butonu.pack(
    anchor="w",
    padx=12,
    pady=(12, 8)
)

eof_bilgi_etiketi = ctk.CTkLabel(
    eof_sekmesi,
    text="PNG dosyasının sonuna eklenen metni okur.",
    text_color="#64748B",
    font=("Segoe UI", 12)
)
eof_bilgi_etiketi.pack(
    anchor="w",
    padx=12,
    pady=(0, 8)
)

######## GÖRSEL ÖNİZLEME ALANI ########

onizleme_cercevesi = ctk.CTkFrame(
    pencere,
    corner_radius=15,
    fg_color="#FFFFFF",
    border_width=1,
    border_color="#D6E5E3"
)
onizleme_cercevesi.pack(
    padx=20,
    pady=(0, 10),
    fill="both",
    expand=True
)

onizleme_alani = ctk.CTkLabel(
    onizleme_cercevesi,
    text="Henüz görsel seçilmedi.",
    text_color="#64748B"
)
onizleme_alani.pack(
    padx=15,
    pady=15,
    fill="both",
    expand=True
)

######## GÖRSEL BİLGİLERİ ########

bilgi_etiketi = ctk.CTkLabel(
    pencere,
    text="LSB/PVD: PNG/BMP | JSteg: JPG/JPEG | EOF: PNG",
    wraplength=800,
    text_color="#475569"
)
bilgi_etiketi.pack(padx=20, pady=(0, 20))

######## ÇÖZÜMLEME SONUÇ ALANI ########

sonuc_basligi = ctk.CTkLabel(
    pencere,
    text="Çözümleme Sonucu",
    font=("Segoe UI", 14, "bold"),
    text_color="#183D44"
)
sonuc_basligi.pack(anchor="w", padx=20, pady=(0, 5))

sonuc_alani = ctk.CTkTextbox(
    pencere,
    height=100,
    corner_radius=14,
    border_width=1,
    border_spacing=10,
    border_color="#D6E5E3",
    fg_color="#FFFFFF",
    text_color="#183D44",
    scrollbar_button_color="#B5D1CC",
    scrollbar_button_hover_color="#0F766E",
    font=("Segoe UI", 14),
    wrap="word",
    state="disabled"
)
sonuc_alani.pack(fill="x", padx=20, pady=(0, 15))

######## UYGULAMAYI ÇALIŞTIRMA ########

pencere.mainloop()