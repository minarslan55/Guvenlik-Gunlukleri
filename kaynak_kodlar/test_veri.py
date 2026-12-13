
import unittest
import ipaddress
from pathlib import Path

import pandas as pd


# Proje klasorunu bul
PROJE_DIZINI = Path(__file__).resolve().parent.parent

CSV_DOSYASI = PROJE_DIZINI / "veriler" / "giris_kayitlari.csv"
RISK_DOSYASI = PROJE_DIZINI / "sonuclar" / "risk_analizi.csv"


class GuvenlikVeriTestleri(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.veriler = pd.read_csv(CSV_DOSYASI)
        cls.risk_raporu = pd.read_csv(RISK_DOSYASI)

    # 1. Test: Kayit dosyasi bos degil
    def test_kayit_dosyasi_bos_degil(self):
        self.assertGreater(len(self.veriler), 0)

    # 2. Test: Gerekli sutunlar mevcut
    def test_gerekli_sutunlar_mevcut(self):
        gerekli_sutunlar = [
            "kullanici",
            "saat",
            "ip_adresi",
            "durum"
        ]

        for sutun in gerekli_sutunlar:
            with self.subTest(sutun=sutun):
                self.assertIn(sutun, self.veriler.columns)

    # 3. Test: Bos alan bulunmuyor
    def test_bos_alan_bulunmuyor(self):
        self.assertFalse(
            self.veriler[
                ["kullanici", "saat", "ip_adresi", "durum"]
            ].isnull().any().any()
        )

    # 4. Test: Giris durumlari gecerli
    def test_giris_durumlari_gecerli(self):
        gecerli_durumlar = ["Basarili", "Basarisiz"]

        self.assertTrue(
            self.veriler["durum"].isin(gecerli_durumlar).all()
        )

    # 5. Test: Saat formatlari gecerli
    def test_saat_formatlari_gecerli(self):
        saatler = pd.to_datetime(
            self.veriler["saat"].astype(str),
            format="%H:%M",
            errors="coerce"
        )

        self.assertFalse(saatler.isna().any())

    # 6. Test: IP adresleri gecerli
    def test_ip_adresleri_gecerli(self):
        for ip in self.veriler["ip_adresi"]:
            with self.subTest(ip=ip):
                try:
                    ipaddress.ip_address(str(ip))
                except ValueError:
                    self.fail(f"Gecersiz IP adresi: {ip}")

    # 7. Test: Risk raporu sutunlari mevcut
    def test_risk_raporu_sutunlari(self):
        gerekli_sutunlar = [
            "risk_nedeni",
            "risk_puani",
            "risk_puan_seviyesi"
        ]

        for sutun in gerekli_sutunlar:
            with self.subTest(sutun=sutun):
                self.assertIn(
                    sutun,
                    self.risk_raporu.columns
                )

    # 8. Test: Risk puanlari sayisal
    def test_risk_puanlari_sayisal(self):
        puanlar = pd.to_numeric(
            self.risk_raporu["risk_puani"],
            errors="coerce"
        )

        self.assertFalse(puanlar.isna().any())

    # 9. Test: Risk puanlari negatif degil
    def test_risk_puanlari_negatif_degil(self):
        puanlar = pd.to_numeric(
            self.risk_raporu["risk_puani"],
            errors="coerce"
        )

        self.assertTrue((puanlar >= 0).all())

    # 10. Test: Risk seviyeleri gecerli
    def test_risk_seviyeleri_gecerli(self):
        gecerli_seviyeler = [
            "Normal",
            "Incelenmeli",
            "Yuksek"
        ]

        self.assertTrue(
            self.risk_raporu[
                "risk_puan_seviyesi"
            ].isin(gecerli_seviyeler).all()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
