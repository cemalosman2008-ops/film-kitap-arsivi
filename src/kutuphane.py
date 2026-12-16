import csv
import os
from pathlib import Path

# Telefonda (Android) Flet'in izinli uygulama depolama klasörünü,
# Bilgisayarda ise doğrudan proje klasörünün içindeki 'data' klasörünü kullanır.
_flet_veri_klasoru = os.getenv("FLET_APP_STORAGE_DATA")
if _flet_veri_klasoru:
    VERI_KLASORU = Path(_flet_veri_klasoru)
else:
    VERI_KLASORU = Path(__file__).resolve().parent.parent / "data"

VERI_DOSYASI = str(VERI_KLASORU / "arsiv.csv")
BASLIKLAR = ["Tür", "Ad", "Puan"]


class Eser:
    def __init__(self, tur: str, ad: str, puan: float):
        self.tur = tur
        self.ad = ad
        self.puan = puan

    def ozet_satiri(self) -> list:
        return [self.tur, self.ad, self.puan]


def eserleri_yukle() -> list[Eser]:
    if not os.path.exists(VERI_DOSYASI):
        return []

    kayitlar: list[Eser] = []
    with open(VERI_DOSYASI, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)
        for satir in reader:
            if len(satir) >= 3:
                try:
                    kayitlar.append(Eser(satir[0], satir[1], float(satir[2])))
                except ValueError:
                    continue
    return kayitlar


def eser_kaydet(eser: Eser) -> None:
    os.makedirs(os.path.dirname(VERI_DOSYASI), exist_ok=True)
    dosya_var_mi = os.path.exists(VERI_DOSYASI) and os.path.getsize(VERI_DOSYASI) > 0

    with open(VERI_DOSYASI, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not dosya_var_mi:
            writer.writerow(BASLIKLAR)
        writer.writerow(eser.ozet_satiri())