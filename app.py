######## KÜTÜPHANELER ########

import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from PIL import Image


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

        onizleme.thumbnail((700, 360), Image.Resampling.LANCZOS)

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


######## ANA PENCERE ########

ctk.set_appearance_mode("light")

pencere = ctk.CTk(fg_color="#F2F6F8")
pencere.title("Görselden Gizli Mesaj Çözücü")
pencere.geometry("900x650")
pencere.minsize(850, 650)


######## EKRAN BAŞLIĞI ########

baslik = ctk.CTkLabel(
    pencere,
    text="Görselden Gizli Mesaj Çözücü",
    font=("Segoe UI", 24, "bold"),
    text_color="#183D44"
)
baslik.pack(pady=20)


######## GÖRSEL SEÇME BUTONU ########

gorsel_sec_butonu = ctk.CTkButton(
    pencere,
    text="Görsel Seç",
    command=gorsel_sec,
    width=160,
    height=40,
    corner_radius=12,
    fg_color="#0F766E",
    hover_color="#115E59",
    text_color="#FFFFFF"
)
gorsel_sec_butonu.pack(pady=(0, 15))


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
    text="PNG, BMP veya JPEG görsel seçebilirsiniz.",
    wraplength=800,
    text_color="#475569"
)
bilgi_etiketi.pack(padx=20, pady=(0, 20))


######## UYGULAMAYI ÇALIŞTIRMA ########

pencere.mainloop()