"""Veri katmanı ve CLI testleri: bozuk satır atlama, hatalı dosya, JSON çıktısı."""

import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from kutuphane import rapor
from kutuphane.cli import main
from kutuphane.veri import VeriHatasi, verileri_yukle

BUGUN = date(2026, 12, 4)


def _veri_klasoru(klasor: Path, odunc_satirlari: str) -> Path:
    """Test için geçici bir veri klasörü oluşturur."""
    (klasor / "uyeler.csv").write_text("uye_id,ad,soyad\nU01,Ayşe,Yılmaz\nU02,,Boş\n", encoding="utf-8")
    (klasor / "kitaplar.csv").write_text("kitap_id,baslik,yazar\nK01,Suç ve Ceza,Dostoyevski\n", encoding="utf-8")
    (klasor / "odunc.csv").write_text("uye_id,kitap_id,alis_tarihi,iade_tarihi\n" + odunc_satirlari, encoding="utf-8")
    return klasor


def test_bozuk_satirlar_atlanir_ve_sayilir(tmp_path: Path) -> None:
    satirlar = (
        "U01,K01,2026-10-20,\n"   # geçerli
        "U01,K01,2026-13-40,\n"   # hatalı tarih
        "U01,,2026-11-01,\n"      # boş alan
        "U09,K01,2026-11-01,\n"   # olmayan üye
    )
    veri = verileri_yukle(_veri_klasoru(tmp_path, satirlar))
    assert len(veri.oduncler) == 1
    assert veri.atlanan == {"uyeler.csv": 1, "kitaplar.csv": 0, "odunc.csv": 3}
    assert rapor.uye_cezasi(veri, "U01", BUGUN) == Decimal("77.50")


def test_dosya_yoksa_veri_hatasi(tmp_path: Path) -> None:
    with pytest.raises(VeriHatasi):
        verileri_yukle(tmp_path / "olmayan_klasor")


def test_baslik_yanlissa_veri_hatasi(tmp_path: Path) -> None:
    _veri_klasoru(tmp_path, "")
    (tmp_path / "uyeler.csv").write_text("id,isim\nU01,Ayşe\n", encoding="utf-8")
    with pytest.raises(VeriHatasi, match="başlık yanlış"):
        verileri_yukle(tmp_path)


def test_olmayan_uyenin_cezasi_hata_verir(tmp_path: Path) -> None:
    veri = verileri_yukle(_veri_klasoru(tmp_path, "U01,K01,2026-10-20,\n"))
    with pytest.raises(VeriHatasi):
        rapor.uye_cezasi(veri, "U99", BUGUN)


@pytest.mark.parametrize(("aranan", "adet"), [("suç", 1), ("CEZA", 1), ("python", 0)])
def test_kitap_ara(tmp_path: Path, aranan: str, adet: int) -> None:
    veri = verileri_yukle(_veri_klasoru(tmp_path, ""))
    assert len(rapor.kitap_ara(veri, aranan)) == adet


def test_cli_json_yazar(tmp_path: Path) -> None:
    klasor = _veri_klasoru(tmp_path, "U01,K01,2026-10-20,\n")
    cikti = tmp_path / "rapor.json"
    kod = main(["--veri", str(klasor), "--bugun", "2026-12-04", "--json", str(cikti)])
    assert kod == 0
    icerik = json.loads(cikti.read_text(encoding="utf-8"))
    assert icerik["toplam_ceza_tl"] == "77.50"
    assert icerik["gecikenler"][0]["gecikme_gunu"] == 31


def test_cli_dosya_yoksa_cokmez_hata_kodu_doner(tmp_path: Path) -> None:
    assert main(["--veri", str(tmp_path / "yok"), "--gecikenler"]) == 1
