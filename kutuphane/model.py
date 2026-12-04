"""Veri modelleri: Uye, Kitap ve Odunc sınıfları."""

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from kutuphane.cekirdek import ceza_hesapla, gecikme_gunu


@dataclass(frozen=True)
class Uye:
    """Kütüphane üyesi."""

    uye_id: str
    ad: str
    soyad: str

    def tam_ad(self) -> str:
        """Üyenin 'Ad Soyad' biçimindeki adını döndürür."""
        return f"{self.ad} {self.soyad}"


@dataclass(frozen=True)
class Kitap:
    """Kütüphanedeki bir kitap."""

    kitap_id: str
    baslik: str
    yazar: str

    def etiket(self) -> str:
        """Kitabı 'Başlık (Yazar)' biçiminde döndürür."""
        return f"{self.baslik} ({self.yazar})"

    def adinda_var_mi(self, aranan: str) -> bool:
        """Aranan metin kitap başlığında geçiyorsa True döndürür (büyük/küçük harf duyarsız)."""
        return aranan.casefold() in self.baslik.casefold()


@dataclass(frozen=True)
class Odunc:
    """Bir üyenin bir kitabı ödünç alma kaydı."""

    uye_id: str
    kitap_id: str
    alis_tarihi: date
    iade_tarihi: date | None = None

    def iade_edildi_mi(self) -> bool:
        """Kitap iade edildiyse True döndürür."""
        return self.iade_tarihi is not None

    def bitis_tarihi(self, bugun: date) -> date:
        """Gecikme hesabında kullanılacak tarihi döndürür (iade edildiyse iade günü, değilse bugün)."""
        return self.iade_tarihi if self.iade_tarihi is not None else bugun

    def gecikme(self, bugun: date) -> int:
        """Bu ödünç kaydının geciken gün sayısını döndürür.

        Hesap tarihi alış tarihinden önceyse (kitap o tarihte henüz alınmamışsa) gecikme 0'dır.
        """
        bitis = self.bitis_tarihi(bugun)
        if bitis < self.alis_tarihi:
            return 0
        return gecikme_gunu(self.alis_tarihi, bitis)

    def ceza(self, bugun: date) -> Decimal:
        """Bu ödünç kaydının TL cezasını döndürür."""
        return ceza_hesapla(self.gecikme(bugun))
