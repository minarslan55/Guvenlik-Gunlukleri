
import unittest
import ipaddress
from pathlib import Path

import pandas as pd


# Proje klasorunun konumunu bul
PROJE_DIZINI = Path(__file__).resolve().parent.parent
CSV_DOSYASI = PROJE_DIZINI / "veriler" / "giris_kayitlari.csv"


class GuvenlikVeriTestleri(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.veriler = pd.read_csv(CSV_DOSYASI)

    def test_kayit_dosyasi_bos_degil(self):
        self.assertGreater(len(self.veriler), 0)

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

    def test_bos_alan_bulunmuyor(self):
        self.assertFalse(
            self.veriler[
                ["kullanici", "saat", "ip_adresi", "durum"]
            ].isnull().any().any()
        )

    def test_giris_durumlari_gecerli(self):
        gecerli_durumlar = ["Basarili", "Basarisiz"]

        self.assertTrue(
            self.veriler["durum"].isin(gecerli_durumlar).all()
        )

    def test_saat_formatlari_gecerli(self):
        saatler = pd.to_datetime(
            self.veriler["saat"].astype(str),
            format="%H:%M",
            errors="coerce"
        )

        self.assertFalse(saatler.isna().any())

    def test_ip_adresleri_gecerli(self):
        for ip in self.veriler["ip_adresi"]:
            with self.subTest(ip=ip):
                try:
                    ipaddress.ip_address(str(ip))
                except ValueError:
                    self.fail(f"Gecersiz IP adresi: {ip}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
