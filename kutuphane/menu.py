"""Menü katmanı: kullanıcıyla etkileşimli döngü (seç → işlem → tekrar)."""

from datetime import date
from pathlib import Path

from kutuphane import rapor
from kutuphane.veri import KutuphaneVerisi, VeriHatasi

MENU_METNI = """
=== KÜTÜPHANE YÖNETİM ARACI ===
1) Gecikenleri listele
2) Üye cezası sorgula
3) Kitap ara (adına göre)
4) JSON raporu yaz
0) Çıkış"""


def menu_calistir(veri: KutuphaneVerisi, bugun: date) -> None:
    """Kullanıcı '0' seçene kadar menüyü gösterir ve seçilen işlemi yapar."""
    while True:
        print(MENU_METNI)
        secim = input("Seçiminiz: ").strip()
        if secim == "0":
            print("Güle güle!")
            break
        try:
            if secim == "1":
                print(rapor.gecikenler_metni(rapor.gecikenleri_bul(veri, bugun)))
            elif secim == "2":
                uye_id = input("Üye ID (ör. U01): ").strip().upper()
                print(rapor.ceza_metni(veri, uye_id, bugun))
            elif secim == "3":
                aranan = input("Aranacak kelime: ").strip()
                print(rapor.arama_metni(rapor.kitap_ara(veri, aranan), aranan))
            elif secim == "4":
                yol = Path(input("Dosya adı [rapor.json]: ").strip() or "rapor.json")
                rapor.json_yaz(veri, bugun, yol)
                print(f"Rapor yazıldı: {yol}")
            else:
                print("Geçersiz seçim, lütfen 0-4 arası bir sayı girin.")
        except VeriHatasi as hata:
            print(f"Hata: {hata}")
