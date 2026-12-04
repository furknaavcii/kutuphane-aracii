"""Veri katmanı: CSV dosyalarını okur, bozuk satırları temizler, model nesnelerine çevirir."""

import csv
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import TypeVar

from kutuphane.model import Kitap, Odunc, Uye

T = TypeVar("T")

UYE_BASLIKLARI: list[str] = ["uye_id", "ad", "soyad"]
KITAP_BASLIKLARI: list[str] = ["kitap_id", "baslik", "yazar"]
ODUNC_BASLIKLARI: list[str] = ["uye_id", "kitap_id", "alis_tarihi", "iade_tarihi"]


class VeriHatasi(Exception):
    """Dosya yok, okunamıyor ya da başlığı yanlış olduğunda fırlatılır."""


@dataclass
class KutuphaneVerisi:
    """Okunan ve temizlenen tüm kütüphane verisi."""

    uyeler: dict[str, Uye]
    kitaplar: dict[str, Kitap]
    oduncler: list[Odunc]
    atlanan: dict[str, int] = field(default_factory=dict)

    def toplam_atlanan(self) -> int:
        """Tüm dosyalarda atlanan bozuk satır sayısını döndürür."""
        return sum(self.atlanan.values())


def _zorunlu(satir: dict[str, str], alan: str) -> str:
    """Alanın boş olmadığını kontrol eder, boşsa ValueError fırlatır."""
    deger = (satir.get(alan) or "").strip()
    if not deger:
        raise ValueError(f"'{alan}' alanı boş")
    return deger


def tarih_coz(metin: str) -> date:
    """'YYYY-AA-GG' biçimindeki metni date nesnesine çevirir; hatalıysa ValueError fırlatır."""
    return date.fromisoformat(metin.strip())


def satirlari_oku(yol: Path, basliklar: list[str]) -> list[dict[str, str]]:
    """CSV dosyasını okuyup satırları sözlük listesi olarak döndürür.

    Raises:
        VeriHatasi: dosya yoksa, okunamıyorsa ya da başlık beklenenden farklıysa.
    """
    try:
        with yol.open(encoding="utf-8-sig", newline="") as dosya:
            okuyucu = csv.DictReader(dosya)
            gelen = [b.strip() for b in (okuyucu.fieldnames or [])]
            if gelen != basliklar:
                raise VeriHatasi(
                    f"{yol.name}: başlık yanlış. Beklenen: {','.join(basliklar)} | Gelen: {','.join(gelen)}"
                )
            okuyucu.fieldnames = gelen
            return list(okuyucu)
    except FileNotFoundError as hata:
        raise VeriHatasi(f"Dosya bulunamadı: {yol}") from hata
    except (OSError, UnicodeDecodeError, csv.Error) as hata:
        raise VeriHatasi(f"{yol.name} okunamadı: {hata}") from hata


def _temizle(satirlar: list[dict[str, str]], cevir: Callable[[dict[str, str]], T]) -> tuple[list[T], int]:
    """Her satırı `cevir` ile nesneye çevirir; hata veren satırları atlar ve sayar."""
    sonuc: list[T] = []
    atlanan = 0
    for satir in satirlar:
        try:
            sonuc.append(cevir(satir))
        except (ValueError, KeyError, TypeError):
            atlanan += 1
    return sonuc, atlanan


def uye_cevir(satir: dict[str, str]) -> Uye:
    """CSV satırını Uye nesnesine çevirir."""
    return Uye(_zorunlu(satir, "uye_id"), _zorunlu(satir, "ad"), _zorunlu(satir, "soyad"))


def kitap_cevir(satir: dict[str, str]) -> Kitap:
    """CSV satırını Kitap nesnesine çevirir."""
    return Kitap(_zorunlu(satir, "kitap_id"), _zorunlu(satir, "baslik"), _zorunlu(satir, "yazar"))


def odunc_cevir(satir: dict[str, str]) -> Odunc:
    """CSV satırını Odunc nesnesine çevirir. İade tarihi boş olabilir."""
    alis = tarih_coz(_zorunlu(satir, "alis_tarihi"))
    iade_metni = (satir.get("iade_tarihi") or "").strip()
    iade = tarih_coz(iade_metni) if iade_metni else None
    if iade is not None and iade < alis:
        raise ValueError("iade tarihi alış tarihinden önce")
    return Odunc(_zorunlu(satir, "uye_id"), _zorunlu(satir, "kitap_id"), alis, iade)


def verileri_yukle(klasor: Path) -> KutuphaneVerisi:
    """Klasördeki uyeler.csv, kitaplar.csv ve odunc.csv dosyalarını okuyup temizler.

    Var olmayan üye ya da kitaba ait ödünç kayıtları da bozuk sayılıp atlanır.
    """
    uye_listesi, uye_atlanan = _temizle(satirlari_oku(klasor / "uyeler.csv", UYE_BASLIKLARI), uye_cevir)
    kitap_listesi, kitap_atlanan = _temizle(
        satirlari_oku(klasor / "kitaplar.csv", KITAP_BASLIKLARI), kitap_cevir
    )
    odunc_listesi, odunc_atlanan = _temizle(
        satirlari_oku(klasor / "odunc.csv", ODUNC_BASLIKLARI), odunc_cevir
    )

    uyeler = {u.uye_id: u for u in uye_listesi}
    kitaplar = {k.kitap_id: k for k in kitap_listesi}
    gecerli = [o for o in odunc_listesi if o.uye_id in uyeler and o.kitap_id in kitaplar]
    odunc_atlanan += len(odunc_listesi) - len(gecerli)

    return KutuphaneVerisi(
        uyeler=uyeler,
        kitaplar=kitaplar,
        oduncler=gecerli,
        atlanan={"uyeler.csv": uye_atlanan, "kitaplar.csv": kitap_atlanan, "odunc.csv": odunc_atlanan},
    )
