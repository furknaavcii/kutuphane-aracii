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
ceza         = min(gecikme gunu * 2.50 TL, 100.00 TL)   (Decimal, 2 ondalık)
```

Bir ödünç kaydının cezası en fazla **100 TL** olur (40 gün ve üzeri gecikmede tavana ulaşır).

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

**Kitap adına göre arama (`--ara` / menüde 3):** Kitap başlığında geçen bir kelimeyi büyük/küçük harfe
bakmadan arar ve eşleşen kitapları listeler (ör. `python -m kutuphane --ara madonna`); `test_kitap_ara` ile test edilir.

---

## Tasarım Günlüğü / Savunma

**Neden katmanlara böldüm?** Her dosyanın tek bir işi var: `model` veriyi tanımlar, `cekirdek`
hesap yapar, `veri` dosya okur, `rapor` çıktı hazırlar, `menu` ve `cli` kullanıcıyla konuşur.
Böylece bir yerde hata olunca nereye bakacağımı biliyorum. Ceza kuralı değişirse sadece
`cekirdek.py` değişir; dosya biçimi değişirse sadece `veri.py`.

**Neden saf fonksiyonlar?** `gecikme_gunu` ve `ceza_hesapla` dosya okumuyor, ekrana yazmıyor.
Aynı girdiye hep aynı sonucu verdikleri için test etmek çok kolay oldu; CSV dosyası
hazırlamadan doğrudan tarih verip sonucu kontrol edebiliyorum.

**Neden `Decimal`?** `float` ondalık sayıları bilgisayarda tam tutamıyor; örneğin
`0.1 + 0.2` sonucu `0.30000000000000004` çıkıyor. Parada bu kabul edilemez, o yüzden
her yerde `Decimal` kullandım ve sonucu 2 ondalığa yuvarladım. JSON'a da para değerlerini
metin (`"77.50"`) olarak yazdım ki hassasiyet kaybolmasın.

**İade edilen kitapta neden iade tarihi?** Kitap geri geldiyse gecikme o gün durur. Bugüne
göre hesaplasaydım, kitabı çoktan getirmiş birinin cezası her gün artmaya devam ederdi.

**Bozuk satırlar:** Boş alan, hatalı tarih (`2026-13-40`), iade tarihinin alıştan önce olması
ve olmayan üye/kitaba ait ödünç kaydı bozuk sayılıyor. Tek bir hatalı satır yüzünden tüm
raporun çökmesini istemedim; program bu satırları atlıyor ve kaç tane atladığını yazıyor.
Ama dosya hiç yoksa ya da başlık yanlışsa veri güvenilmez olduğu için anlamlı bir hata
verip duruyor (çıkış kodu 1).

**Testler:** Sınır durumlarını özellikle denedim: tam 14. gün gecikme yok, 15. gün 1 gün
gecikme. Ayrıca `pytest.raises` ile hatalı tarih ve negatif gecikme durumlarını test ettim.

**En zorlandığım kısım:** Hatalı satırları programı durdurmadan ayıklamak ve bunu düzgün
raporlamak. Her satırı `try/except` içinde dönüştürüp hatalıları saymak çözüm oldu.

## Yapay Zekâ Kullanımı

- **Nerede yardım aldım:** Projenin büyük kısmında yapay zekâ asistanı kullandım. Proje
  föyünü verip katman yapısını, sınıfları, CSV okuma kodunu, testleri ve bu README'nin
  taslağını YZ ile oluşturdum. Sonra kodu çalıştırıp komutları ve `pytest` testlerini
  kendim denedim, GitHub reposunu açıp yükledim.
- **YZ'nin önerip değiştirdiğim / reddettiğim bir karar ve nedeni:** YZ'nin ilk
  yazdığı kodda ceza sınırsızdı; gecikme uzadıkça ceza sonsuza kadar artıyordu (ör. 1 yıl gecikmede
  900 TL'yi geçiyordu). Bunu değiştirip bir ödünç kaydı için **100 TL tavan** koydum. Nedeni:
  bir kitabın cezasının kitabın kendi fiyatından çok daha yüksek olması mantıklı ve adil değil.
  Tavanı `cekirdek.py` içinde `AZAMI_CEZA` sabiti olarak tanımladım, sınırı (40 ve 41 gün) test
  ettim.
