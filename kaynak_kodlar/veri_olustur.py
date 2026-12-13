print("Guvenlik Gunlukleri Analizi")
print("Ornek kullanici giris kayitlari olusturuluyor...")
kullanici1 = "Mert"
saat1 = "09:15"
ip1 = "192.168.1.10"
durum1 = "Basarili"

kullanici2 = "Arzu"
saat2 = "10:30"
ip2 = "192.168.1.15"
durum2 = "Basarisiz"

kullanici3 = "Berke"
saat3 = "03:20"
ip3 = "192.168.1.20"
durum3 = "Basarili"

print(kullanici1, saat1, ip1, durum1)
print(kullanici2, saat2, ip2, durum2)
print(kullanici3, saat3, ip3, durum3)

import pandas as pd


# CSV dosyasini oku ve hata kontrolu yap
try:
    veriler = pd.read_csv("veriler/giris_kayitlari.csv")
except FileNotFoundError:
    print("HATA: Giris kayitlari dosyasi bulunamadi!")
    raise SystemExit(1)

# Gerekli sutunlari kontrol et
gerekli_sutunlar = [
    "kullanici",
    "saat",
    "ip_adresi",
    "durum"
]

eksik_sutunlar = [
    sutun for sutun in gerekli_sutunlar
    if sutun not in veriler.columns
]

if eksik_sutunlar:
    print("HATA: Eksik sutunlar:", eksik_sutunlar)
    raise SystemExit(1)

# Bos alanlari kontrol et
if veriler[gerekli_sutunlar].isnull().any().any():
    print("HATA: CSV dosyasinda bos alanlar bulunuyor!")
    raise SystemExit(1)

# Giris durumlarini kontrol et
gecersiz_durumlar = veriler[
    ~veriler["durum"].isin(["Basarili", "Basarisiz"])
]

if not gecersiz_durumlar.empty:
    print("HATA: Gecersiz giris durumlari bulundu!")
    raise SystemExit(1)
# Saat formatini kontrol et
saatler = pd.to_datetime(
    veriler["saat"].astype(str),
    format="%H:%M",
    errors="coerce"
)

if saatler.isna().any():
    print("HATA: Gecersiz saat formati bulundu!")
    raise SystemExit(1)


# IP adreslerinin gecerligini kontrol et
import ipaddress

def ip_adresi_gecerli_mi(adres):
    try:
        ipaddress.ip_address(str(adres))
        return True
    except ValueError:
        return False


gecersiz_ipler = veriler[
    ~veriler["ip_adresi"].apply(ip_adresi_gecerli_mi)
]

if not gecersiz_ipler.empty:
    print("HATA: Gecersiz IP adresleri bulundu!")
    print(gecersiz_ipler)
    raise SystemExit(1)
print("Veri kontrolleri basariyla tamamlandi!")

print(veriler)

print("Toplam kayit sayisi:", len(veriler))

print("Basarili girisler:")
print(veriler[veriler["durum"] == "Basarili"])

supheli_girisler = veriler[
    (veriler["saat"] < "06:00")
]

print("Gece saatlerinde yapilan girisler:")
print(supheli_girisler)

basarisiz_girisler = veriler[
    veriler["durum"] == "Basarisiz"
]

print("Basarisiz giris kayitlari:")
print(basarisiz_girisler)

print("Basarisiz giris sayisi:", len(basarisiz_girisler))

sonuclar = pd.concat(
    [supheli_girisler, basarisiz_girisler]
).drop_duplicates()

sonuclar.to_csv("sonuclar/supheli_girisler.csv", index=False)

print("Supheli girisler dosyaya kaydedildi.")
import matplotlib.pyplot as plt

# Giris durumlarinin sayisini hesapla
durum_sayilari = veriler["durum"].value_counts()

# Grafik olustur
plt.figure(figsize=(7, 5))
durum_sayilari.plot(kind="bar")

# Grafik basliklari
plt.title("Kullanici Giris Durumlari")
plt.xlabel("Giris Durumu")
plt.ylabel("Kayit Sayisi")

# Grafik duzenlemeleri
plt.xticks(rotation=0)
plt.tight_layout()

# Grafiği kaydet
plt.savefig("sonuclar/giris_durumlari.png")

# Grafiği ekranda goster
plt.show()
# Ayni IP adresinden yapilan basarisiz girisleri say
ip_basarisiz_sayilari = basarisiz_girisler["ip_adresi"].value_counts()

# Birden fazla basarisiz girisi olan IP adreslerini bul
tekrarlanan_ipler = ip_basarisiz_sayilari[
    ip_basarisiz_sayilari >= 2
]

print("Tekrarlanan basarisiz giris yapan IP adresleri:")
print(tekrarlanan_ipler)
print(tekrarlanan_ipler)
# Tekrarlanan IP adresleri icin rapor olustur
tekrarlanan_ip_ozeti = tekrarlanan_ipler.reset_index()

tekrarlanan_ip_ozeti.columns = [
    "ip_adresi",
    "basarisiz_giris_sayisi"
]

tekrarlanan_ip_ozeti.to_csv(
    "sonuclar/tekrarlanan_ipler.csv",
    index=False
)

print("Tekrarlanan IP raporu kaydedildi.")
# Kullanici bazli basarisiz giris analizi
kullanici_raporu = (
    basarisiz_girisler.groupby("kullanici")
    .size()
    .reset_index(name="basarisiz_giris_sayisi")
)

print("Kullanici bazli basarisiz giris raporu:")
print(kullanici_raporu)

# Raporu CSV dosyasina kaydet
kullanici_raporu.to_csv(
    "sonuclar/kullanici_basarisiz_giris_raporu.csv",
    index=False
)

print("Kullanici bazli rapor kaydedildi.")
# Kullanici bazli basarisiz giris grafigi
kullanici_giris_sayilari = basarisiz_girisler["kullanici"].value_counts()

plt.figure(figsize=(7, 5))
kullanici_giris_sayilari.plot(kind="bar")

plt.title("Kullanici Bazli Basarisiz Girisler")
plt.xlabel("Kullanici")
plt.ylabel("Basarisiz Giris Sayisi")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("sonuclar/kullanici_basarisiz_girisleri.png")
plt.show()
# Risk analizi olustur
risk_analizi = veriler.copy()

# Her IP adresinin basarisiz giris sayisini bul
ip_basarisiz_sayilari = basarisiz_girisler["ip_adresi"].value_counts()

risk_analizi["basarisiz_ip_giris_sayisi"] = (
    risk_analizi["ip_adresi"]
    .map(ip_basarisiz_sayilari)
    .fillna(0)
    .astype(int)
)

# Varsayilan risk durumunu belirle
risk_analizi["risk_durumu"] = "Normal"

# Gece saatlerindeki girisleri belirle
gece_kosulu = (
    (risk_analizi["saat"] < "06:00") |
    (risk_analizi["saat"] >= "22:00")
)

risk_analizi.loc[gece_kosulu, "risk_durumu"] = "Incelenmeli"

# Tekrarlanan basarisiz girisleri yuksek risk olarak isaretle
yuksek_risk_kosulu = (
    (risk_analizi["durum"] == "Basarisiz") &
    (risk_analizi["basarisiz_ip_giris_sayisi"] >= 2)
)

risk_analizi.loc[yuksek_risk_kosulu, "risk_durumu"] = "Yuksek"

# Risk analizini kaydet

# Risk nedenlerini belirle
def risk_nedeni_belirle(satir):
    nedenler = []

    saat = str(satir["saat"])

    if saat < "06:00" or saat >= "22:00":
        nedenler.append("Gece saatinde giris")

    if (
        satir["durum"] == "Basarisiz"
        and satir["basarisiz_ip_giris_sayisi"] >= 2
    ):
        nedenler.append("Tekrarlanan basarisiz giris")

    if not nedenler:
        return "Ek risk bulgusu yok"

    return "; ".join(nedenler)


risk_analizi["risk_nedeni"] = risk_analizi.apply(
    risk_nedeni_belirle,
    axis=1
)


# Sayisal risk puani hesaplama
def risk_puani_hesapla(satir):
    puan = 0

    # Basarisiz giris: 1 puan
    if satir["durum"] == "Basarisiz":
        puan += 1

    # Gece girisi: 1 puan
    saat = str(satir["saat"])

    if saat < "06:00" or saat >= "22:00":
        puan += 1

    # Tekrarlanan basarisiz IP: 3 puan
    if satir["basarisiz_ip_giris_sayisi"] >= 2:
        puan += 3

    return puan


# Her giris icin risk puanini hesapla
risk_analizi["risk_puani"] = risk_analizi.apply(
    risk_puani_hesapla,
    axis=1
)


# Puanlara gore risk seviyesi belirle
def risk_puani_seviyesi(puan):
    if puan >= 3:
        return "Yuksek"
    elif puan >= 1:
        return "Incelenmeli"
    else:
        return "Normal"


risk_analizi["risk_puan_seviyesi"] = (
    risk_analizi["risk_puani"].apply(risk_puani_seviyesi)
)


risk_analizi.to_csv(
    "sonuclar/risk_analizi.csv",
    index=False
)

print("Risk analizi tamamlandi.")
print(risk_analizi)
# Risk dagilimi grafigi
risk_sayilari = risk_analizi["risk_durumu"].value_counts()

plt.figure(figsize=(7, 5))
risk_sayilari.plot(kind="bar")

plt.title("Kullanici Girislerinin Risk Dagilimi")
plt.xlabel("Risk Durumu")
plt.ylabel("Kayit Sayisi")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("sonuclar/risk_dagilimi.png")
plt.show()

print("Risk dagilimi grafigi kaydedildi.")


# Kullanici bazli en yuksek risk puani grafigi
kullanici_risk_puanlari = (
    risk_analizi.groupby("kullanici")["risk_puani"]
    .max()
    .sort_values(ascending=False)
)

plt.figure(figsize=(8, 5))
kullanici_risk_puanlari.plot(kind="bar")

plt.title("Kullanici Bazli En Yuksek Risk Puani")
plt.xlabel("Kullanici")
plt.ylabel("Risk Puani")

plt.xticks(rotation=0)
plt.tight_layout()

plt.savefig("sonuclar/kullanici_risk_puanlari.png")
plt.show()

print("Kullanici risk puani grafigi kaydedildi.")
