"""Rapor katmanı: verileri sorgular ve metin / JSON raporu üretir.

Buradaki fonksiyonlar metin DÖNDÜRÜR; ekrana basmak menu/cli katmanının işidir.
"""

import json
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from pathlib import Path

from kutuphane.cekirdek import toplam_ceza
from kutuphane.model import Kitap, Odunc
from kutuphane.veri import KutuphaneVerisi, VeriHatasi


@dataclass(frozen=True)
class GecikmeSatiri:
    """Raporlarda kullanılan tek bir geciken ödünç kaydı."""

    uye_id: str
    uye_adi: str
    kitap: str
    alis_tarihi: date
    iade_edildi: bool
    gecikme_gunu: int
    ceza: Decimal


def gecikenleri_bul(veri: KutuphaneVerisi, bugun: date) -> list[GecikmeSatiri]:
    """Gecikmesi olan tüm ödünç kayıtlarını, en çok gecikenden aza doğru döndürür."""
    satirlar = [
        GecikmeSatiri(
            uye_id=o.uye_id,
            uye_adi=veri.uyeler[o.uye_id].tam_ad(),
            kitap=veri.kitaplar[o.kitap_id].etiket(),
            alis_tarihi=o.alis_tarihi,
            iade_edildi=o.iade_edildi_mi(),
            gecikme_gunu=o.gecikme(bugun),
            ceza=o.ceza(bugun),
        )
        for o in veri.oduncler
        if o.gecikme(bugun) > 0
    ]
    return sorted(satirlar, key=lambda s: s.gecikme_gunu, reverse=True)


def uyenin_oduncleri(veri: KutuphaneVerisi, uye_id: str) -> list[Odunc]:
    """Bir üyeye ait tüm ödünç kayıtlarını döndürür.

    Raises:
        VeriHatasi: üye bulunamazsa.
    """
    if uye_id not in veri.uyeler:
        raise VeriHatasi(f"Üye bulunamadı: {uye_id}")
    return [o for o in veri.oduncler if o.uye_id == uye_id]


def uye_cezasi(veri: KutuphaneVerisi, uye_id: str, bugun: date) -> Decimal:
    """Bir üyenin tüm ödünç kayıtlarından doğan toplam TL cezasını döndürür."""
    return toplam_ceza([o.ceza(bugun) for o in uyenin_oduncleri(veri, uye_id)])


def kitap_ara(veri: KutuphaneVerisi, aranan: str) -> list[Kitap]:
    """(Serbest ek) Başlığında aranan metin geçen kitapları döndürür."""
    return [k for k in veri.kitaplar.values() if k.adinda_var_mi(aranan)]


def para(tutar: Decimal) -> str:
    """Decimal tutarı '12.50 TL' biçiminde yazıya çevirir."""
    return f"{tutar:.2f} TL"


def gecikenler_metni(satirlar: list[GecikmeSatiri]) -> str:
    """Geciken kayıtları okunabilir bir tablo metnine çevirir."""
    if not satirlar:
        return "Geciken kitap yok."
    basliklar = f"{'Üye':<6}{'Ad Soyad':<18}{'Kitap':<50}{'Gün':>5}{'Ceza':>12}  Durum"
    govde = [
        f"{s.uye_id:<6}{s.uye_adi:<18}{s.kitap[:48]:<50}{s.gecikme_gunu:>5}{para(s.ceza):>12}  "
        f"{'iade edildi' if s.iade_edildi else 'üyede'}"
        for s in satirlar
    ]
    toplam = toplam_ceza([s.ceza for s in satirlar])
    return "\n".join([basliklar, "-" * len(basliklar), *govde, "-" * len(basliklar), f"Toplam ceza: {para(toplam)}"])


def ceza_metni(veri: KutuphaneVerisi, uye_id: str, bugun: date) -> str:
    """Bir üyenin ceza dökümünü metin olarak döndürür."""
    oduncler = uyenin_oduncleri(veri, uye_id)  # üye yoksa burada VeriHatasi fırlar
    satirlar = [f"{uye_id} - {veri.uyeler[uye_id].tam_ad()}"]
    for o in oduncler:
        satirlar.append(
            f"  {veri.kitaplar[o.kitap_id].baslik:<35} gecikme: {o.gecikme(bugun):>3} gün  ceza: {para(o.ceza(bugun))}"
        )
    satirlar.append(f"Toplam ceza: {para(uye_cezasi(veri, uye_id, bugun))}")
    return "\n".join(satirlar)


def arama_metni(kitaplar: list[Kitap], aranan: str) -> str:
    """Kitap arama sonucunu metin olarak döndürür."""
    if not kitaplar:
        return f"'{aranan}' için kitap bulunamadı."
    return "\n".join([f"'{aranan}' için {len(kitaplar)} sonuç:", *(f"  {k.kitap_id}  {k.etiket()}" for k in kitaplar)])


def rapor_sozlugu(veri: KutuphaneVerisi, bugun: date) -> dict[str, object]:
    """JSON'a yazılacak rapor sözlüğünü üretir. Para değerleri hassasiyet kaybolmasın diye metin olarak tutulur."""
    gecikenler = gecikenleri_bul(veri, bugun)
    return {
        "tarih": bugun.isoformat(),
        "uye_sayisi": len(veri.uyeler),
        "kitap_sayisi": len(veri.kitaplar),
        "odunc_sayisi": len(veri.oduncler),
        "atlanan_satirlar": veri.atlanan,
        "gecikenler": [
            {
                "uye_id": s.uye_id,
                "uye_adi": s.uye_adi,
                "kitap": s.kitap,
                "alis_tarihi": s.alis_tarihi.isoformat(),
                "iade_edildi": s.iade_edildi,
                "gecikme_gunu": s.gecikme_gunu,
                "ceza_tl": str(s.ceza),
            }
            for s in gecikenler
        ],
        "uye_cezalari": {uid: str(uye_cezasi(veri, uid, bugun)) for uid in veri.uyeler},
        "toplam_ceza_tl": str(toplam_ceza([s.ceza for s in gecikenler])),
    }


def json_yaz(veri: KutuphaneVerisi, bugun: date, yol: Path) -> None:
    """Raporu JSON dosyasına yazar.

    Raises:
        VeriHatasi: dosya yazılamazsa.
    """
    try:
        yol.write_text(json.dumps(rapor_sozlugu(veri, bugun), ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as hata:
        raise VeriHatasi(f"JSON yazılamadı: {hata}") from hata
