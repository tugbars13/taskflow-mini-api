# TaskFlow Mini API

FastAPI, Pydantic ve SQLite ile yazılmış küçük bir görev yönetimi REST API'si.

## Özellikler

- Görev oluşturma, listeleme, ID ile getirme, güncelleme (kısmi) ve silme
- Tamamlanma durumuna (`completed`) ve önceliğe (`priority`) göre filtreleme
- Sayfalama (`page`, `size`)
- Pydantic ile girdi doğrulama, uygun HTTP durum kodları

## Proje yapısı

```
taskflow-mini-api/
├── app/
│   ├── __init__.py      # Paket ve sürüm bilgisi
│   ├── main.py          # FastAPI uygulaması, route'lar, hata eşleme
│   ├── models.py        # Domain modeli (Task) ve Priority enum'u
│   ├── schemas.py       # İstek/yanıt şemaları (Pydantic)
│   ├── services.py      # İş mantığı ve SQL sorguları
│   └── database.py      # SQLite bağlantısı ve şema
├── tests/
│   ├── conftest.py      # İzole geçici veritabanı ile test istemcisi
│   └── test_tasks.py    # API testleri
├── requirements.txt
├── pytest.ini
└── README.md
```

## Kurulum

Gereksinim: Python 3.12+

```bash
cd taskflow-mini-api
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Çalıştırma

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Etkileşimli dokümantasyon (Swagger UI): http://127.0.0.1:8000/docs

Veritabanı varsayılan olarak çalışma dizininde `taskflow.db` dosyasıdır. Farklı bir
konum için `TASKFLOW_DB_PATH` ortam değişkenini kullanın:

```bash
TASKFLOW_DB_PATH=/tmp/taskflow.db uvicorn app.main:app
```

## Testler

```bash
pytest -v
```

Testler her çalıştırmada geçici, izole bir SQLite veritabanı kullanır.

## API uç noktaları

| Metot  | Yol              | Açıklama                         | Başarılı yanıt |
|--------|------------------|----------------------------------|----------------|
| GET    | `/health`        | Sağlık kontrolü                  | 200            |
| POST   | `/tasks`         | Görev oluşturur                  | 201            |
| GET    | `/tasks`         | Görevleri listeler (filtreli)    | 200            |
| GET    | `/tasks/{id}`    | Tek görevi getirir               | 200            |
| PATCH  | `/tasks/{id}`    | Görevi kısmen günceller          | 200            |
| DELETE | `/tasks/{id}`    | Görevi siler                     | 204            |

Hata durumları: geçersiz girdi için `422`, bulunamayan görev için `404`.

### Görev alanları

| Alan          | Tür                          | Not                                  |
|---------------|------------------------------|--------------------------------------|
| `title`       | string (1–200)               | Zorunlu                              |
| `description` | string (≤1000) / null        | İsteğe bağlı                         |
| `priority`    | `low` / `medium` / `high`    | Varsayılan `medium`                  |
| `due_date`    | `YYYY-MM-DD` / null          | İsteğe bağlı                         |
| `completed`   | boolean                      | Oluşturmada `false`, PATCH ile değişir |

### Liste sorgu parametreleri

| Parametre   | Örnek            | Açıklama                    |
|-------------|------------------|-----------------------------|
| `completed` | `true` / `false` | Tamamlanma durumuna göre    |
| `priority`  | `high`           | Önceliğe göre               |
| `page`      | `1`              | Sayfa numarası (≥1)         |
| `size`      | `20`             | Sayfa boyutu (1–100)        |

### Örnek istekler

```bash
# Oluştur
curl -X POST http://127.0.0.1:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"title": "Sunumu hazırla", "priority": "high", "due_date": "2026-12-31"}'

# Listele (yüksek öncelikli olanlar)
curl "http://127.0.0.1:8000/tasks?priority=high"

# Tamamlandı olarak işaretle
curl -X PATCH http://127.0.0.1:8000/tasks/1 \
  -H "Content-Type: application/json" -d '{"completed": true}'

# Sil
curl -X DELETE http://127.0.0.1:8000/tasks/1
```
