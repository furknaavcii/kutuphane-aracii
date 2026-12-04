"""Çekirdek saf fonksiyonların testleri: gecikme ve ceza."""

from datetime import date
from decimal import Decimal

import pytest

from kutuphane.cekirdek import ceza_hesapla, gecikme_gunu, toplam_ceza
from kutuphane.model import Odunc


@pytest.mark.parametrize(
    ("alis", "bugun", "beklenen"),
    [
        (date(2026, 11, 1), date(2026, 11, 1), 0),   # aynı gün
        (date(2026, 11, 1), date(2026, 11, 15), 0),  # tam 14 gün: sınır, gecikme yok
        (date(2026, 11, 1), date(2026, 11, 16), 1),  # 15. gün: 1 gün gecikme
        (date(2026, 10, 20), date(2026, 12, 4), 31),
        (date(2026, 2, 20), date(2026, 3, 10), 4),   # şubat ayı geçişi
    ],
)
def test_gecikme_gunu(alis: date, bugun: date, beklenen: int) -> None:
    assert gecikme_gunu(alis, bugun) == beklenen


@pytest.mark.parametrize(
    ("gecikme", "beklenen"),
    [
        (0, Decimal("0.00")),
        (1, Decimal("2.50")),
        (3, Decimal("7.50")),
        (31, Decimal("77.50")),
        (40, Decimal("100.00")),   # tam sınır: 40 * 2.50 = 100
        (41, Decimal("100.00")),   # tavanı aşmaz
        (365, Decimal("100.00")),
    ],
)
def test_ceza_hesapla(gecikme: int, beklenen: Decimal) -> None:
    sonuc = ceza_hesapla(gecikme)
    assert sonuc == beklenen
    assert isinstance(sonuc, Decimal)
    assert sonuc.as_tuple().exponent == -2  # 2 ondalık


def test_gecikme_bugun_alistan_once_hata_verir() -> None:
    with pytest.raises(ValueError):
        gecikme_gunu(date(2026, 12, 4), date(2026, 12, 1))


def test_negatif_gecikme_cezasi_hata_verir() -> None:
    with pytest.raises(ValueError):
        ceza_hesapla(-1)


def test_toplam_ceza_float_hatasi_yapmaz() -> None:
    # float ile 0.1 + 0.2 != 0.3 olurdu; Decimal ile tam sonuç beklenir.
    assert toplam_ceza([Decimal("0.10"), Decimal("0.20")]) == Decimal("0.30")


def test_hesap_tarihi_alistan_onceyse_gecikme_sifir() -> None:
    # --bugun ile geçmiş bir tarih verilirse program çökmemeli
    odunc = Odunc("U01", "K01", date(2026, 11, 1))
    assert odunc.gecikme(date(2026, 10, 1)) == 0
    assert odunc.ceza(date(2026, 10, 1)) == Decimal("0.00")


def test_iade_edilen_kitapta_iade_tarihi_kullanilir() -> None:
    odunc = Odunc("U01", "K01", date(2026, 11, 1), date(2026, 11, 20))
    # bugün çok ileri olsa da gecikme iade gününe göre hesaplanır: 19 - 14 = 5
    assert odunc.gecikme(date(2027, 1, 1)) == 5
    assert odunc.ceza(date(2027, 1, 1)) == Decimal("12.50")
