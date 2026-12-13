
import tkinter as tk
import os
from tkinter import ttk, messagebox, filedialog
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

# Risk seviyesi filtreleme
risk_filtresi = tk.StringVar(value="Tum Kayitlar")

filtre_kutusu = ttk.Combobox(
    pencere,
    textvariable=risk_filtresi,
    values=[
        "Tum Kayitlar",
        "Normal",
        "Incelenmeli",
        "Yuksek"
    ],
    state="readonly",
    width=25
)

filtre_kutusu.pack(pady=5)

# Kullanici arama kutusu
arama_degeri = tk.StringVar()

arama_etiketi = ttk.Label(
    pencere,
    text="Kullanici adina gore ara:"
)
arama_etiketi.pack()

arama_girisi = ttk.Entry(
    pencere,
    textvariable=arama_degeri,
    width=30
)
arama_girisi.pack(pady=5)

# Tablo alani

# Renkleri destekleyen tablo temasi
stil = ttk.Style(pencere)
stil.theme_use("clam")

stil.configure(
    "Treeview",
    background="white",
    foreground="black",
    fieldbackground="white",
    rowheight=30
)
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

        # Secilen risk seviyesine gore filtrele
        secim = risk_filtresi.get()

        if secim != "Tum Kayitlar":
            if "risk_puan_seviyesi" in veriler.columns:
                veriler = veriler[
                    veriler["risk_puan_seviyesi"] == secim
                ]

        # Kullanici adina gore arama
        aranan_kullanici = arama_degeri.get().strip()

        if aranan_kullanici:
            veriler = veriler[
                veriler["kullanici"].astype(str).str.contains(
                    aranan_kullanici,
                    case=False,
                    na=False
                )
            ]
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
       

        # Risk seviyelerine gore satir renklerini belirle
        tablo.tag_configure(
            "normal",
            background="#DFF2E1",
            foreground="#176B2C"
        )

        tablo.tag_configure(
            "incelemeli",
            background="#FFF1CC",
            foreground="#805900"
        )

        tablo.tag_configure(
            "yuksek",
            background="#FFDCDC",
            foreground="#A00000"
        )

        # Verileri tabloya ekle
        for _, satir in veriler.iterrows():

            degerler = [
                "" if pd.isna(deger) else str(deger)
                for deger in satir
            ]

            risk = str(satir.get("risk_puan_seviyesi", ""))

            if risk == "Yuksek":
                renk = "yuksek"
            elif risk == "Incelenmeli":
                renk = "incelemeli"
            else:
                renk = "normal"

            tablo.insert(
                "",
                "end",
                values=degerler,
                tags=(renk,)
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

# Filtre secildiginde tabloyu yenile
arama_girisi.bind(
    "<KeyRelease>",
    lambda event: raporu_yukle()
)

# Filtreleri temizleme fonksiyonu
def filtreleri_temizle():
    risk_filtresi.set("Tum Kayitlar")
    arama_degeri.set("")
    raporu_yukle()


# Filtreleri temizle butonu
temizle_butonu = ttk.Button(
    pencere,
    text="Filtreleri Temizle",
    command=filtreleri_temizle
)

temizle_butonu.pack(pady=5)

# Arama yapildiginda tabloyu yenile
arama_girisi.bind(
    "<KeyRelease>",
    lambda event: raporu_yukle()
)

filtre_kutusu.bind(
    "<<ComboboxSelected>>",
    lambda event: raporu_yukle()
)

# Buton
buton = ttk.Button(
    pencere,
    text="Risk Raporunu Goruntule",
    command=raporu_yukle
)
buton.pack(pady=15)


# Grafik dosyalarini tanimla
GRAFIKLER = {
    "Giris Durumlari": "giris_durumlari.png",
    "Kullanici Basarisiz Girisleri": "kullanici_basarisiz_girisleri.png",
    "Risk Dagilimi": "risk_dagilimi.png",
    "Kullanici Risk Puanlari": "kullanici_risk_puanlari.png"
}


# Secilen grafigi goruntule
def grafigi_goster():

    secim = grafik_secimi.get()
    dosya = PROJE_DIZINI / "sonuclar" / GRAFIKLER[secim]

    if not dosya.exists():
        messagebox.showerror(
            "Dosya bulunamadi",
            "Secilen grafik henuz olusturulmamis!"
        )
        return

    try:
        grafik_penceresi = tk.Toplevel(pencere)
        grafik_penceresi.title(secim)

        foto = tk.PhotoImage(file=str(dosya))

        etiket = ttk.Label(
            grafik_penceresi,
            image=foto
        )

        etiket.image = foto
        etiket.pack(padx=10, pady=10)

    except tk.TclError as hata:
        messagebox.showerror(
            "Grafik hatasi",
            str(hata)
        )


# Grafik secim kutusu
grafik_secimi = tk.StringVar(value="Risk Dagilimi")

grafik_kutusu = ttk.Combobox(
    pencere,
    textvariable=grafik_secimi,
    values=list(GRAFIKLER.keys()),
    state="readonly",
    width=35
)

grafik_kutusu.pack(pady=5)

# Grafik goruntuleme butonu
grafik_buton = ttk.Button(
    pencere,
    text="Secilen Grafigi Goruntule",
    command=grafigi_goster
)

grafik_buton.pack(pady=10)


# Risk raporunu CSV olarak disa aktar
def raporu_disa_aktar():

    if not RAPOR_DOSYASI.exists():
        messagebox.showerror(
            "Dosya bulunamadi",
            "Once risk analizini olusturmalisiniz."
        )
        return

    try:
        veriler = pd.read_csv(RAPOR_DOSYASI)

        hedef = filedialog.asksaveasfilename(
            parent=pencere,
            title="Risk raporunu kaydet",
            defaultextension=".csv",
            initialfile="risk_analizi.csv",
            filetypes=[("CSV Dosyalari", "*.csv")]
        )

        if not hedef:
            return

        veriler.to_csv(
            hedef,
            index=False,
            encoding="utf-8-sig"
        )

        messagebox.showinfo(
            "Basarili",
            "Risk raporu basariyla kaydedildi!"
        )

    except Exception as hata:
        messagebox.showerror(
            "Kaydetme hatasi",
            str(hata)
        )


# CSV disa aktarma butonu
disa_aktar_butonu = ttk.Button(
    pencere,
    text="Risk Raporunu CSV Olarak Kaydet",
    command=raporu_disa_aktar
)

disa_aktar_butonu.pack(pady=10)


# Sonuc klasorunu ac
def sonuc_klasorunu_ac():

    sonuc_dizini = PROJE_DIZINI / "sonuclar"

    if not sonuc_dizini.exists():
        messagebox.showerror(
            "Klasor bulunamadi",
            "Sonuc klasoru bulunamadi!"
        )
        return

    try:
        os.startfile(str(sonuc_dizini))

    except OSError as hata:
        messagebox.showerror(
            "Acma hatasi",
            str(hata)
        )


# Sonuc klasorunu acma butonu
klasor_butonu = ttk.Button(
    pencere,
    text="Analiz Sonuc Klasorunu Ac",
    command=sonuc_klasorunu_ac
)

klasor_butonu.pack(pady=8)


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
