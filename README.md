# DocMind AI - Yapay Zeka Destekli Dokuman Analizi

DocMind AI, dokumanlarinizi yukleyip yapay zeka ile analiz etmenizi saglayan, Turkce destekli bir RAG (Retrieval-Augmented Generation) platformudur.

## Ozellikler

- **Dokuman Yukleme**: PDF, DOCX, TXT destegi
- **Vektor Embedding**: Ollama ile yerel embedding uretimi
- **RAG Sorgulama**: Dokumanlariniza dayali sorular sorun
- **Kaynak Gosterme**: Yanitlarin hangi dokumandan geldigini gorun
- **Coklu Dokuman**: Birden fazla dokumani ayni anda sorgulayin
- **Sohbet Gecmisi**: Onceki konuusmalara donun
- **Turkce Destek**: Tamamen Turkce arayuz ve yanitlar

## Teknoloji Stack

| Katman | Teknoloji |
|--------|-----------|
| Backend | Python 3.11, FastAPI, SQLAlchemy |
| Vector DB | PostgreSQL + pgvector |
| Embeddings | Ollama (nomic-embed-text) |
| LLM | Ollama (llama3.2) |
| Frontend | React 18, TypeScript, Tailwind CSS |
| State | Zustand, TanStack Query |
| Container | Docker Compose |

## Kurulum

### Gereksinimler

- Docker Desktop veya Docker Engine + Compose
- Git

### 1. Depoyu Klonlayin

```bash
git clone https://github.com/Mustafa-Ali-Ertugrul/docmind-ai.git
cd docmind-ai
```

### 2. Ollama Modellerini Yukleyin

**Not:** Bu adim Docker Compose baslatildiktan sonra yapilmalidir.

```bash
# Ollama servisinin kosmasini bekleyin (30-60 saniye)
docker compose up -d ollama

# Embedding modelini indirin
docker compose exec ollama ollama pull nomic-embed-text

# Chat modelini indirin
docker compose exec ollama ollama pull llama3.2
```

### 3. Tum Servisleri Baslatin

```bash
# Backend + DB + Ollama
docker compose up -d

# Frontend'i ayri bir terminalde baslatin
cd frontend && npm install && npm run dev
```

### 4. Servislere Erisim

- **Web Arayuzu**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000/api/v1

## Kullanim Akisi

1. **Dokuman Yukleyin** — "Yukle" sekmesinden PDF/DOCX/TXT dosyalarinizi yukleyin
2. **Islenmesini Bekleyin** — Dokumanlar Otomatik parcalanir, vektorlestirilir ve veritabanina kaydedilir
3. **Sohbet Edin** — "Sohbet" sekmesine gecin, sag panelden dokumanlari secin
4. **Sorun Sorun** — RAG Algoritmasi ile sorulariniza dokumanlarinizdan yanitlar alin

## Proje Yapisi

```
DocMind-AI/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI uygulamasi
│   │   ├── config.py            # Yapilandirma
│   │   ├── models/
│   │   │   └── document.py      # SQLAlchemy modelleri
│   │   ├── routers/
│   │   │   ├── documents.py     # Dokuman API
│   │   │   ├── chat.py          # Sohbet API
│   │   │   └── health.py        # Saglik kontrolu
│   │   └── services/
│   │       ├── document_parser.py  # PDF/DOCX/TXT okuma
│   │       ├── chunker.py          # Metin parcalama
│   │       ├── embedding.py        # Ollama embedding
│   │       ├── vector_store.py     # pgvector arama
│   │       ├── llm_client.py       # Ollama LLM
│   │       └── rag_pipeline.py     # RAG pipeline
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── ChatInterface.tsx   # Ana sohbet paneli
│   │   │   ├── ChatMessage.tsx     # Mesaj balonu
│   │   │   ├── DocumentUploader.tsx
│   │   │   ├── DocumentList.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── stores/
│   │   │   └── chatStore.ts        # Zustand state
│   │   ├── api/
│   │   │   └── client.ts           # API client
│   │   └── index.css
│   ├── Dockerfile
│   └── package.json
└── docker-compose.yaml
```

## Ortam Degiskenleri

```bash
# .env dosyaasi ornegi icin .env.example'a bakin

# Otomatik Docker Compose ile olusturulanlar:
DATABASE_URL=postgresql://docmind:docmind@db:5432/docmind
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
OLLAMA_CHAT_MODEL=llama3.2
```

## API Belgesi

FastAPI otomatik olarak OpenAPI belgesi uretir:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Mimari Diyagrami

```
Kullanici Tarayici
       |
       v
[ React Frontend :3000 ]
       |
       | HTTP/REST
       v
[ FastAPI Backend :8000 ]
       |
       +---> [ SQLAlchemy ] ---> [ PostgreSQL + pgvector ]
       |
       +---> [ Ollama :11434 ] ---> [ nomic-embed-text | llama3.2 ]
```

## Katkida Bulunma

1. Bu depoyu fork edin
2. Kendi dalinizi olusturun (`git checkout -b ozellik/yeni-ozellik`)
3. Degisikliklerinizi commit edin (`git commit -am 'Yeni ozellik ekle'`)
4. Daliniza push edin (`git push origin ozellik/yeni-ozellik`)
5. Bir Pull Request acin

## Sorun Cozme

### Hata: "psycopg2.errors.UndefinedTable: relation 'documents' does not exist"

```bash
# Tablolarin otomatik olusturulmasini bekleyin veya
# Manuel migration calistirin
docker compose exec api alembic upgrade head
```

### Hata: "Ollama baglanti hatasi"

```bash
# Ollama Container'ini kontrol edin
docker compose logs ollama

# Modellerin yuklendiginden emin olun
docker compose exec ollama ollama list
```

### Hata: "context deadline exceeded" (Timeout)

Ollama modeliniz calistirilirken GPU hafiza yetersizligi veya model boyutu buyuk olabilir. CPU-based calistirmak icin `docker-compose.yaml` icinde Ollama servisine `--cpu` ekleyebilirsiniz.

## Lisans

MIT Lisansi

---

**DocMind AI** - Dokumanlarinizi anlamlandirin.