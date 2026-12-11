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

veriler = pd.read_csv("veriler/giris_kayitlari.csv")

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

sonuclar = pd.concat([supheli_girisler, basarisiz_girisler])

sonuclar.to_csv("sonuclar/supheli_girisler.csv", index=False)

print("Supheli girisler dosyaya kaydedildi.")
