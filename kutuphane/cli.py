"""Komut satırı arayüzü (argparse). Hiçbir seçenek verilmezse menülü mod açılır."""

import argparse
import sys
from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.menu import menu_calistir
from kutuphane.veri import VeriHatasi, tarih_coz, verileri_yukle


def _tarih_argumani(metin: str) -> date:
    """argparse için 'YYYY-AA-GG' metnini date'e çevirir."""
    try:
        return tarih_coz(metin)
    except ValueError as hata:
        raise argparse.ArgumentTypeError(f"Geçersiz tarih: {metin} (YYYY-AA-GG olmalı)") from hata


def parser_olustur() -> argparse.ArgumentParser:
    """Komut satırı seçeneklerini tanımlar."""
    parser = argparse.ArgumentParser(
        prog="python -m kutuphane",
        description="Kütüphane Yönetim Aracı - seçenek verilmezse menülü mod açılır.",
    )
    parser.add_argument("--veri", type=Path, default=Path("veri"), help="CSV klasörü (varsayılan: veri)")
    parser.add_argument("--bugun", type=_tarih_argumani, default=None, help="Hesap tarihi YYYY-AA-GG (varsayılan: bugün)")
    parser.add_argument("--gecikenler", action="store_true", help="Geciken kitapları listele")
    parser.add_argument("--ceza", metavar="UYE_ID", help="Üyenin toplam cezasını göster")
    parser.add_argument("--json", metavar="DOSYA", type=Path, help="Raporu JSON dosyasına yaz")
    parser.add_argument("--ara", metavar="KELIME", help="(Serbest ek) Kitap adına göre ara")
    return parser


def main(argv: list[str] | None = None) -> int:
    """Programı çalıştırır, çıkış kodunu döndürür (0 = başarılı, 1 = hata)."""
    args = parser_olustur().parse_args(argv)
    bugun: date = args.bugun or date.today()

    try:
        veri = verileri_yukle(args.veri)
        if veri.toplam_atlanan():
            ayrinti = ", ".join(f"{ad}: {sayi}" for ad, sayi in veri.atlanan.items() if sayi)
            print(f"Uyarı: {veri.toplam_atlanan()} bozuk satır atlandı ({ayrinti}).", file=sys.stderr)

        komut_verildi = False
        if args.gecikenler:
            komut_verildi = True
            print(rapor.gecikenler_metni(rapor.gecikenleri_bul(veri, bugun)))
        if args.ceza:
            komut_verildi = True
            print(rapor.ceza_metni(veri, args.ceza.strip().upper(), bugun))
        if args.ara:
            komut_verildi = True
            print(rapor.arama_metni(rapor.kitap_ara(veri, args.ara), args.ara))
        if args.json:
            komut_verildi = True
            rapor.json_yaz(veri, bugun, args.json)
            print(f"Rapor yazıldı: {args.json}")

        if not komut_verildi:
            menu_calistir(veri, bugun)
    except VeriHatasi as hata:
        print(f"Hata: {hata}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nÇıkılıyor.")
    return 0
