
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
import pandas as pd


# Proje klasorunu bul
PROJE_DIZINI = Path(__file__).resolve().parent.parent

RAPOR_DOSYASI = (
    PROJE_DIZINI / "sonuclar" / "risk_analizi.csv"
)


# Ana pencere
pencere = tk.Tk()
pencere.title("Guvenlik Gunlukleri Analiz Sistemi")
pencere.geometry("1150x650")
pencere.minsize(800, 450)

# Baslik
baslik = tk.Label(
    pencere,
    text="GUVENLIK GUNLUKLERI ANALIZ SISTEMI",
    font=("Arial", 18, "bold"),
    pady=15
)
baslik.pack()

aciklama = tk.Label(
    pencere,
    text="Kullanici girisleri ve risk analizi raporu",
    font=("Arial", 10)
)
aciklama.pack()


# Ozet bilgileri
ozet = tk.Label(
    pencere,
    text="Risk raporu henuz yuklenmedi.",
    font=("Arial", 11, "bold"),
    pady=12
)
ozet.pack()


# Tablo alani
cerceve = ttk.Frame(pencere)
cerceve.pack(fill="both", expand=True, padx=15, pady=10)

tablo = ttk.Treeview(
    cerceve,
    show="headings"
)

dikey_cubuk = ttk.Scrollbar(
    cerceve,
    orient="vertical",
    command=tablo.yview
)

yatay_cubuk = ttk.Scrollbar(
    cerceve,
    orient="horizontal",
    command=tablo.xview
)

tablo.configure(
    yscrollcommand=dikey_cubuk.set,
    xscrollcommand=yatay_cubuk.set
)

tablo.grid(row=0, column=0, sticky="nsew")
dikey_cubuk.grid(row=0, column=1, sticky="ns")
yatay_cubuk.grid(row=1, column=0, sticky="ew")

cerceve.rowconfigure(0, weight=1)
cerceve.columnconfigure(0, weight=1)


# Raporu yukle
def raporu_yukle():

    if not RAPOR_DOSYASI.exists():
        messagebox.showerror(
            "Dosya bulunamadi",
            "Risk raporu bulunamadi. Once analiz programini calistirin."
        )
        return

    try:
        veriler = pd.read_csv(RAPOR_DOSYASI)

        if veriler.empty:
            messagebox.showwarning(
                "Bos rapor",
                "Risk raporunda herhangi bir kayit bulunamadi."
            )
            return

        # Eski tabloyu temizle
        for oge in tablo.get_children():
            tablo.delete(oge)

        # Sutunlari olustur
        tablo["columns"] = list(veriler.columns)

        for sutun in veriler.columns:
            tablo.heading(sutun, text=sutun)
            tablo.column(
                sutun,
                width=160,
                anchor="center"
            )

        # Verileri tabloya ekle
        for _, satir in veriler.iterrows():
            degerler = [
                "" if pd.isna(deger) else str(deger)
                for deger in satir
            ]

            tablo.insert(
                "",
                "end",
                values=degerler
            )

        # Ozet bilgileri hesapla
        toplam = len(veriler)

        basarisiz = 0
        yuksek_risk = 0

        if "durum" in veriler.columns:
            basarisiz = (
                veriler["durum"] == "Basarisiz"
            ).sum()

        if "risk_puan_seviyesi" in veriler.columns:
            yuksek_risk = (
                veriler["risk_puan_seviyesi"] == "Yuksek"
            ).sum()

        ozet.config(
            text=(
                f"Toplam kayit: {toplam}   |   "
                f"Basarisiz giris: {basarisiz}   |   "
                f"Yuksek riskli: {yuksek_risk}"
            )
        )

    except Exception as hata:
        messagebox.showerror(
            "Okuma hatasi",
            f"Rapor okunamadi:\n{hata}"
        )


# Buton
buton = ttk.Button(
    pencere,
    text="Risk Raporunu Goruntule",
    command=raporu_yukle
)
buton.pack(pady=15)


# Alt bilgi
alt_bilgi = tk.Label(
    pencere,
    text="Guvenlik Gunlukleri Analiz Projesi",
    font=("Arial", 9),
    pady=8
)
alt_bilgi.pack()


# Uygulamayi baslat
pencere.mainloop()
