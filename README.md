# Kütüphane Yönetim Aracı

Python 9. hafta lab projesi. Üye, kitap ve ödünç kayıtlarını CSV'den okuyan, gecikme ve
TL cezasını hesaplayan, menüden ya da komut satırından kullanılabilen ve metin + JSON
rapor üreten bir konsol uygulaması.

## Kurulum

```bash
python -m pip install -r requirements.txt
```

## Kullanım

```bash
python -m kutuphane --gecikenler              # geciken kitaplar
python -m kutuphane --ceza U01                # üyenin toplam cezası
python -m kutuphane --json rapor.json         # JSON raporu
python -m kutuphane --ara madonna             # (serbest ek) kitap adına göre arama
python -m kutuphane                           # menülü mod
python -m pytest -q                           # testler
```

Ek seçenekler: `--bugun 2026-12-04` (hesap tarihini sabitler), `--veri KLASOR` (CSV klasörü, varsayılan `veri`).

## Ceza kuralı

```
gecikme gunu = max(0, (bitis - alis gunu) - 14)
ceza         = gecikme gunu * 2.50 TL      (Decimal, 2 ondalık)
```

`bitis`: kitap iade edildiyse iade tarihi, edilmediyse bugün.

## Veri dosyaları (`veri/`)

| Dosya | Başlık |
|---|---|
| `uyeler.csv` | `uye_id,ad,soyad` |
| `kitaplar.csv` | `kitap_id,baslik,yazar` |
| `odunc.csv` | `uye_id,kitap_id,alis_tarihi,iade_tarihi` (iade boş olabilir) |

Örnek verilerde bilerek bozuk satırlar var (boş alan, `2026-13-40` gibi hatalı tarih, olmayan
üye/kitap). Program bunları atlar ve kaç satır atlandığını yazar.

## Proje yapısı

```
kutuphane/
  model.py     Uye, Kitap, Odunc sınıfları ve metotları
  cekirdek.py  saf fonksiyonlar: gecikme_gunu, ceza_hesapla, toplam_ceza
  veri.py      CSV okuma, başlık kontrolü, bozuk satır temizliği
  rapor.py     sorgular, metin raporları, JSON çıktısı
  menu.py      menülü döngü (seç → işlem → tekrar)
  cli.py       argparse komutları, hata yakalama
tests/         pytest testleri (parametrize + raises)
```

## Sekiz hafta nerede?

| Hafta | Konu | Projede |
|---|---|---|
| 1–2 | koşul, döngü, girdi | `menu.py` → `while True` menü döngüsü |
| 3 | sınıflar | `model.py` → `Uye`, `Kitap`, `Odunc` + metotlar |
| 4 | modüller | `kutuphane/` paketi, 6 ayrı modül |
| 5 | dosya / istisna / CLI | `veri.py` CSV okuma, `VeriHatasi`, `cli.py` argparse |
| 6 | kalite | tip ipuçları, docstring'ler, `tests/` altında 22 test |
| 7 | proje / Git | GitHub reposu, adım adım commit geçmişi |
| 8 | veri katmanı | bozuk satır atlama, `Decimal` ceza, `rapor.json` |

## Serbest ek özellik

<!-- TODO: Bunu kendi cümlenle yaz. -->
**Kitap adına göre arama (`--ara` / menüde 3):** ...

---

## Tasarım Günlüğü / Savunma

> ⚠️ Bu bölüm notun %25'i ve **kendi cümlelerinle** yazılmalı. Aşağıdaki soruları kendi
> kelimelerinle cevapla.

- Kodu neden bu katmanlara böldüm? (model / cekirdek / veri / rapor / menu / cli)
- Neden ceza hesabında `float` değil de `Decimal` kullandım?
- İade edilmiş kitapta gecikmeyi neden iade tarihine göre hesaplıyorum?
- Bozuk satırı nasıl tanımladım, neden programı durdurmak yerine atladım?
- En zorlandığım kısım neydi?

## Yapay Zekâ Kullanımı

> ⚠️ Bunu da kendin yaz. Föyde istenenler:

- **Nerede yardım aldım:** ...
- **YZ'nin önerip değiştirdiğim / reddettiğim bir karar ve nedeni:** ...
