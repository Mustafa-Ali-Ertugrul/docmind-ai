# DocMind AI - Yapay Zeka Destekli Doküman Analizi

DocMind AI, dokümanlarınızı yükleyip yapay zeka ile analiz etmenizi sağlayan, Türkçe destekli bir RAG (Retrieval-Augmented Generation) platformudur.

## Özellikler

- **Doküman Yükleme**: PDF, DOCX ve TXT desteği
- **Vektör Embedding**: Ollama ile yerel embedding üretimi
- **RAG Sorgulama**: Dokümanlarınıza dayalı sorular sorun
- **Kaynak Gösterme**: Yanıtların hangi dokümandan geldiğini görün
- **Çoklu Doküman**: Birden fazla dokümanı aynı anda sorgulayın
- **Sohbet Geçmişi**: Önceki konuşmalara dönün
- **Türkçe Destek**: Tamamen Türkçe arayüz ve yanıtlar

## Uygulama Görselleri

### Sohbet

![DocMind AI sohbet ekranı](docs/screenshots/sohbet.svg)

### Doküman Yükleme

![DocMind AI doküman yükleme ekranı](docs/screenshots/yukleme.svg)

### Doküman Listesi

![DocMind AI doküman listesi ekranı](docs/screenshots/dokumanlar.svg)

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

### 1. Depoyu Klonlayın

```bash
git clone https://github.com/Mustafa-Ali-Ertugrul/docmind-ai.git
cd docmind-ai
```

### 2. Ollama Modellerini Yükleyin

**Not:** Bu adım Docker Compose başlatıldıktan sonra yapılmalıdır.

```bash
# Ollama servisinin koşmasını bekleyin (30-60 saniye)
docker compose up -d ollama

# Embedding modelini indirin
docker compose exec ollama ollama pull nomic-embed-text

# Chat modelini indirin
docker compose exec ollama ollama pull llama3.2
```

### 3. Tüm Servisleri Başlatın

```bash
# Tüm servisleri (db, ollama, api, frontend) başlatın
docker compose up -d --build
```

### 4. Servislere Erişim

- **Web Arayüzü**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API**: http://localhost:8000/api/v1

### Geliştirme Modu (Opsiyonel)

Frontend'i geliştirme modunda çalıştırmak isterseniz:

```bash
# Backend + DB + Ollama
docker compose up -d db ollama api

# Frontend'i ayrı bir terminalde başlatın
cd frontend && npm install && npm run dev
```

## Kullanım Akışı

1. **Doküman Yükleyin** — "Yükle" sekmesinden PDF/DOCX/TXT dosyalarınızı yükleyin
2. **İşlenmesini Bekleyin** — Dokümanlar otomatik parçalanır, vektörleştirilir ve veritabanına kaydedilir
3. **Sohbet Edin** — "Sohbet" sekmesine geçin, sağ panelden dokümanları seçin
4. **Soru Sorun** — RAG algoritması ile sorularınıza dokümanlarınızdan yanıtlar alın

## Proje Yapısı

```
DocMind-AI/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI uygulaması
│   │   ├── config.py            # Yapılandırma
│   │   ├── models/
│   │   │   └── document.py      # SQLAlchemy modelleri
│   │   ├── routers/
│   │   │   ├── documents.py     # Doküman API
│   │   │   ├── chat.py          # Sohbet API
│   │   │   └── health.py        # Sağlık kontrolü
│   │   └── services/
│   │       ├── document_parser.py  # PDF/DOCX/TXT okuma
│   │       ├── chunker.py          # Metin parçalama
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
│   │   │   ├── ChatMessage.tsx      # Mesaj balonu
│   │   │   ├── DocumentUploader.tsx
│   │   │   ├── DocumentList.tsx
│   │   │   ├── Layout.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── pages/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Documents.tsx
│   │   │   └── Settings.tsx
│   │   ├── stores/
│   │   │   └── chatStore.ts        # Zustand state
│   │   ├── api/
│   │   │   └── client.ts           # API client
│   │   └── index.css
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
└── docker-compose.yaml
```

## Ortam Değişkenleri

```bash
# .env dosyası örneği için .env.example'a bakın

# Uygulama
APP_NAME=DocMind AI
APP_VERSION=0.1.0
DEBUG=false

# Database
DATABASE_URL=postgresql://docmind:docmind@db:5432/docmind

# Ollama
OLLAMA_BASE_URL=http://ollama:11434
OLLAMA_EMBEDDING_MODEL=nomic-embed-text
OLLAMA_CHAT_MODEL=llama3.2

# Upload
UPLOAD_DIR=/app/uploads
MAX_UPLOAD_SIZE=52428800

# RAG
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RETRIEVAL=5

# CORS
CORS_ORIGINS=["http://localhost:3000","http://localhost"]
```

## API Belgesi

FastAPI otomatik olarak OpenAPI belgesi üretir:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## Mimari Diyagramı

```
Kullanıcı Tarayıcı
       |
       v
[ React Frontend :3000 ]  ←→  [ Nginx ]
       |
       | /api proxy
       v
[ FastAPI Backend :8000 ]
       |
       +---> [ SQLAlchemy ] ---> [ PostgreSQL + pgvector ]
       |
       +---> [ Ollama :11434 ] ---> [ nomic-embed-text | llama3.2 ]
```

## Katkıda Bulunma

1. Bu depoyu fork edin
2. Kendi dalınızı oluşturun (`git checkout -b ozellik/yeni-ozellik`)
3. Değişikliklerinizi commit edin (`git commit -am 'Yeni özellik ekle'`)
4. Dalınıza push edin (`git push origin ozellik/yeni-ozellik`)
5. Bir Pull Request açın

## Sorun Çözme

### Hata: "psycopg2.errors.UndefinedTable: relation 'documents' does not exist"

Tablolar uygulama başlatıldığında otomatik oluşturulur. Bu hatayı alırsanız API container'ını yeniden başlatın:

```bash
docker compose restart api
```

### Hata: "Ollama bağlantı hatası"

```bash
# Ollama container'ını kontrol edin
docker compose logs ollama

# Modellerin yüklendiğinden emin olun
docker compose exec ollama ollama list
```

### Hata: "context deadline exceeded" (Timeout)

Ollama modeliniz çalıştırılırken GPU hafızası yetersiz kalabilir veya model boyutu büyük olabilir. CPU tabanlı çalıştırmak için `docker-compose.yaml` içinde Ollama servisine `--cpu` ekleyebilirsiniz.

## Lisans

[MIT Lisansı](LICENSE)

---

**DocMind AI** - Dokümanlarınızı anlamlandırın.
