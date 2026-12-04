# folder-tidy

Dağınık klasörleri kurallara veya tarihe göre düzenleyen, disk kullanımını özetleyen ve SHA-256 hash ile kopya dosyaları temizleyen Python CLI aracı.

## Özellikler

- Dosyaları uzantı kurallarına (`YAML` ile özelleştirilebilir) veya değiştirilme tarihine (`YIL/AY`) göre ayırır
- `--dry-run` ile hiçbir dosyayı taşımadan önce yapılacak işlemleri önizler
- Son düzenleme işlemini `undo` komutuyla eksiksiz geri alır
- Birebir aynı kopya dosyaları SHA-256 ile bulur, siler veya karantina klasörüne taşır
- Kategori bazlı dosya sayısı ve toplam boyut istatistiklerini gösterir

## Kurulum

```bash
pip install -r requirements.txt
```

## Kullanım

Taşımadan önce önizleme yap:

```bash
python -m folder_tidy sort ./Downloads --dry-run
```

Klasörü düzenle (varsayılan kurallar, tarih veya özel YAML kural dosyası ile):

```bash
python -m folder_tidy sort ./Downloads
python -m folder_tidy sort ./Downloads --by-date
python -m folder_tidy sort ./Downloads --rules rules.example.yaml
```

Son işlemi geri al:

```bash
python -m folder_tidy undo ./Downloads
```

Kopya dosyaları bul ve temizle:

```bash
python -m folder_tidy dedupe ./Downloads
python -m folder_tidy dedupe ./Downloads --quarantine ./Downloads/_duplicates
python -m folder_tidy dedupe ./Downloads --delete
```

Klasör istatistiklerini görüntüle:

```bash
python -m folder_tidy stats ./Downloads
```

## Testler

```bash
python -m unittest discover -s tests -v
```
