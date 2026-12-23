# Document Analysis & Question Answering

## Proje Hakkında

Bu proje, AI/ML case study kapsamında geliştirilen Retrieval-Augmented
Generation (RAG) tabanlı bir doküman analiz ve soru-cevap uygulamasıdır.

Kullanıcıların PDF ve görüntü formatlarında doküman yüklemesine,
yüklenen dokümanlar üzerinden Türkçe ve İngilizce sorular sormasına
ve kaynak referansları içeren cevaplar almasına olanak sağlar.

Proje, harici bir RAG framework'ü kullanılmadan, modüler Python
mimarisi ile geliştirilmiştir.

[YouTube – Proje Demo](https://youtu.be/MOQVR1uaNP8)

## Uygulama Arayüzü

![Document Analysis & QA Interface](docs/images/app_demo.png)

## Özellikler

- Streamlit tabanlı web arayüzü.
- Birden fazla doküman yükleme desteği.
- PDF, PNG, JPG ve JPEG formatlarının desteklenmesi.
- Native PDF text extraction.
- Scanned PDF'ler için otomatik OCR fallback.
- Türkçe ve İngilizce OCR ve semantic retrieval.
- Cross-encoder tabanlı opsiyonel reranking.
- Kullanıcı tarafından değiştirilebilir retrieval parametreleri.
- Dosya adı ve sayfa numarası içeren kaynak referansları.
- Lokal ve kalıcı doküman index'i.
- Doküman koleksiyonunun temizlenmesi.



## Sistem Mimarisi

### Document Ingestion Pipeline

```mermaid
flowchart LR
    A["Document Upload"] --> B["Document Storage"]
    B --> C{"File Type"}
    C -->|PDF| D["PDF Parser"]
    C -->|Image| E["Image Parser"]
    D --> F{"Native Text Available?"}
    F -->|Yes| G["Extracted Text"]
    F -->|No| H["OCR"]
    E --> H
    H --> G
    G --> I["Chunking"]
    I --> J["Embedding Generation"]
    J --> K["Local Index"]
```

### Question Answering Pipeline

```mermaid
flowchart LR
    A[User Question] --> B[Query Embedding]
    B --> C[Similarity Search]
    I[Local Index] --> C
    C --> D{Reranking Enabled?}
    D -->|Yes| E[Cross-Encoder Reranking]
    D -->|No| F[Context Construction]
    E --> F
    F --> G[Groq LLM API]
    G --> H[Answer and Citations]
```

## Kullanılan Teknolojiler

| Teknoloji | Kullanım Amacı |
|---|---|
| Python 3.12 | Ana geliştirme dili |
| Streamlit | Web arayüzü |
| PyMuPDF | PDF parsing |
| Pillow | Görüntü işleme |
| EasyOCR | Optical Character Recognition |
| Sentence Transformers | Embedding ve reranking |
| multilingual-e5-small | Multilingual embedding |
| mMARCO MiniLM | Cross-encoder reranking |
| NumPy | Lokal embedding storage ve similarity search |
| Groq API | LLM inference |
| GPT-OSS-20B | Cevap üretimi |
| Pytest | Otomatik yazılım testleri |

## Proje Yapısı

```text
AIML_HW/
├── main.py
├── requirements.txt
├── .env.example
├── README.md
├── DEVLOG.md
├── TESTING.md
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── document_manager.py
│   ├── pdf_parser.py
│   ├── image_parser.py
│   ├── ocr.py
│   ├── chunker.py
│   ├── embedding.py
│   ├── retriever.py
│   ├── reranker.py
│   ├── ingestion.py
│   ├── llm.py
│   └── rag_pipeline.py
├── data/
│   ├── uploaded/
│   ├── extracted/
│   ├── extracted_chunks/
│   └── embeddings/
├── evaluation/
│   ├── evaluate.py
│   ├── evaluate_llm.py
│   ├── results/
│   └── llm_results/
└── tests/
    ├── fixtures/
    └── test_unit.py
```

`data/` altındaki runtime klasörleri uygulama tarafından ihtiyaç
duyulduğunda oluşturulur.

## Kurulum

### Gereksinimler

- Python 3.12
- Git
- Geçerli bir Groq API key
- Model dosyalarının ilk kez indirilmesi ve LLM API erişimi için internet bağlantısı

Lokal modeller CPU üzerinde çalıştırılmaktadır. NVIDIA GPU veya CUDA
kurulumu gerekli değildir.

### 1. Repository'yi clone edin

```bash
git clone https://github.com/emresanal/AIML_HW.git
cd AIML_HW
```

### 2. Virtual environment oluşturun

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Anaconda / Miniconda alternatifi:

```powershell
conda create -n aiml_hw python=3.12 -y
conda activate aiml_hw
```

Temiz kurulum doğrulaması Windows 11 üzerinde yeni bir Conda
environment kullanılarak gerçekleştirilmiştir.

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Gerekli kütüphaneleri yükleyin

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. API key konfigürasyonu

Groq Console üzerinden bir API key oluşturun:

https://console.groq.com/

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Linux / macOS:

```bash
cp .env.example .env
```

Oluşturulan `.env` dosyasını düzenleyin:

```env
GROQ_API_KEY=your_api_key_here
```

API key kaynak kod içerisinde tutulmamalı veya GitHub üzerinden
paylaşılmamalıdır.

## Uygulamanın Çalıştırılması

Projenin kök dizininde:

```bash
python -m streamlit run main.py
```

Uygulamaya varsayılan olarak aşağıdaki adres üzerinden erişilebilir:

http://localhost:8501

İlk doküman yükleme veya sorgulama sırasında gerekli modellerin
indirilmesi ve initialize edilmesi nedeniyle işlem süresi daha
uzun olabilir.

## Kullanım

1. Document Management bölümünden bir veya birden fazla doküman seçin.
2. Upload butonuna basarak dokümanların işlenmesini bekleyin.
3. Chat bölümünden dokümanlarla ilgili sorular sorun.
4. Retrieval Settings üzerinden Top-K ve reranking parametrelerini
   isteğe bağlı olarak değiştirin.
5. Manage Documents bölümünden doküman koleksiyonunu temizleyebilirsiniz.

## Varsayılan Sistem Konfigürasyonu

Parametrik değerlendirme sonucunda aşağıdaki konfigürasyon seçilmiştir:

| Parametre | Değer |
|---|---:|
| Chunk size (kelime) | 100 |
| Chunk overlap (kelime) | 17 |
| Embedding dimension | 384 |
| Top-K | 5 |
| Reranking | Disabled |
| Reranking candidates | 10 |
| Inference device | CPU |

Parametreler `src/config.py` içerisinden değiştirilebilir.

Chunk size, overlap veya embedding modeli değiştirildiğinde mevcut
doküman index'inin yeniden oluşturulması gerekir.

## Test ve Performans Sonuçları

Proje kapsamında:

- 480 retrieval parameter sweep sorgusu.
- 80 reranking candidate sweep sorgusu.
- 72 end-to-end LLM evaluation sorgusu.
- 27 otomatik pytest testi.
- Manuel UI regression testleri.

gerçekleştirilmiştir.

### End-to-End Evaluation

| Metrik | Baseline | Optimized | Balanced |
|---|---:|---:|---:|
| Retrieval Hit@K | %56,25 | %87,50 | %81,25 |
| Cevap doğruluğu | %58,33 | %62,50 | %66,67 |
| Ortalama toplam sorgu süresi | 9,33 s | 5,29 s | 7,29 s |

Balanced konfigürasyon, mevcut test setinde en yüksek cevap
doğruluğunu sağlaması ve reranking inference maliyetini varsayılan
akıştan kaldırması nedeniyle tercih edilmiştir.

### Otomatik Testler

```bash
python -m pytest -v -s
```

Son test sonucu:

```text
27 passed, 7 warnings in 41.46s
```

### OCR Testleri

| Test | Metin benzerliği |
|---|---:|
| PNG OCR | %98,20 |
| Scanned PDF OCR fallback | %98,65 |

Metin benzerliği SequenceMatcher kullanılarak hesaplanmıştır.

Ayrıntılı test metodolojisi, deney sonuçları ve hata analizleri
[TESTING.md](TESTING.md) dosyasında bulunmaktadır.

## Bilinen Sınırlamalar

- Karmaşık tablolar, grafikler ve teknik çizimler yapısal olarak
  analiz edilmemektedir.
- Chunk sınırlarında bağlam kaybı oluşabilmektedir.
- Benzer teknik dokümanlar ve ürün varyantları arasında bilgi
  karışıklığı yaşanabilmektedir.
- LLM cevaplarının tamamen doğru olması garanti edilmemektedir.
- Çok kaynaklı sorularda retrieval başarısı sınırlıdır.
- Chat geçmişi kullanıcı arayüzünde korunmasına rağmen önceki
  mesajlar retrieval ve generation işlemlerine aktarılmamaktadır.
- CPU tabanlı OCR ve reranking işlemleri yüksek gecikmeye
  neden olabilmektedir.
- LLM generation harici Groq API erişimine bağlıdır.
- Dokümanlardan alınan ilgili metin parçaları harici LLM API'ye gönderilir.
- Deney sonuçları sınırlı bir veri setine dayanmaktadır.

## Future Work

- Layout-aware document parsing.
- Gelişmiş tablo ve görsel bilgi çıkarımı.
- Semantic ve lexical search birleştirilerek hybrid retrieval.
- Metadata filtering.
- Conversation-aware retrieval.
- Daha büyük doküman koleksiyonları için vector database kullanımı.
- Daha kapsamlı ve bağımsız evaluation dataset'leri.
- Gelişmiş citation ve grounding doğrulaması.

## Dokümantasyon

- [DEVLOG.md](DEVLOG.md): Geliştirme süreci, teknik kararlar ve
  karşılaşılan problemler.
- [TESTING.md](TESTING.md): Otomatik testler, deneysel sonuçlar ve
  performans değerlendirmesi.
- [Evaluation Results](evaluation/): Evaluation script'leri ve
  ham deney sonuçları.

## Geliştirici

Kaan Emre Sanal

AI/ML Case Study — Aralık 2026