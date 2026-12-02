# NexCV 

**🇹🇷 Türkçe** · [🇬🇧 English](#english)

CV'ni PDF olarak yükle, başvuracağın ilanı yapıştır. NexCV, kariyer havuzundaki ilgili proje ve deneyimleri de hesaba katarak CV'ni o ilana göre yeniden düzenler, ATS uyum skorunu hesaplar, eksik anahtar kelimeleri gösterir ve Türkçe/İngilizce başvuru maili taslağı yazar. Sonucu tarayıcıda düzenleyip PDF olarak indirebilirsin.

| | |
| --- | --- |
| **Arayüz** | https://nexcv-mu.vercel.app (Vercel) |
| **API** | https://nexcv-backend-b6tq.onrender.com (Render) |

---

## Neden yaptım?

Her ilan için CV'yi baştan düzenlemek ve her seferinde yeni bir ön yazı yazmak zaman alıyor. Genel amaçlı bir sohbet botuna CV yapıştırınca da çoğu zaman şişirilmiş, kalıp cümlelerle dolu metinler çıkıyor. NexCV bu işi tek akışta çözmeyi hedefliyor. Modele CV'de olmayan bir deneyim, unvan veya yetkinlik uydurmamasını ve klişe ifadelerden kaçınmasını açıkça söylüyor.

## Neler yapıyor?

- **PDF'ten CV okuma:** Metin sunucuda çıkarılır (en fazla 3 MB, metin seçilebilir PDF olmalı; taranmış görseller okunmaz).
- **Kariyer havuzu (RAG):** CV'ye sığmayan proje ve deneyimlerini `career_bank.json` içinde tutarsın. Her başvuruda ilana en çok uyan 3 kayıt bulunur ve modele ek bağlam olarak verilir.
- **İlana göre uyarlama:** Deneyim ve projeler ilana ve seçtiğin odak alanına göre yeniden sıralanır, maddeler "ne yaptım, hangi bağlamda, ne çıktı" netliğinde yeniden yazılır.
- **ATS uyum skoru (0–100)** ve CV'de öne çıkmayan **eksik anahtar kelimeler**.
- **Odak alanı, dil, ton:** Hazır seçenekler var (Backend & Distributed Systems, AI/Data/Computer Vision, QA/Test/Systems Engineering gibi), üçüne de kendi seçeneğini ekleyebilirsin.
- **Düzenlenebilir sonuç:** Başlık, iletişim satırı, özet ve deneyim/proje maddelerini indirmeden önce tarayıcıda değiştirebilirsin.
- **TR / EN mail taslağı:** Dört kısa paragraflık başvuru maili. Tek tıkla kopyalanır.
- **Optimizasyon notları:** Modelin neyi neden değiştirdiğini kısa maddelerle açıklar.
- **PDF dışa aktarım:** Düzenlenmiş CV sade bir A4 şablonla indirilir.

## Nasıl çalışıyor?

```
PDF + ilan metni + odak/dil/ton
        │
        ▼
React arayüzü ──► POST /api/tailor
                     │
                     ├─► pdfplumber ─────────► CV metni
                     ├─► rag_store ──────────► ilana en uygun 3 kayıt
                     │   (career_bank.json)
                     ▼
              Gemini (şemaya bağlı JSON çıktı)
                     │
        ◄── ApplicationPackage ◄┘
        │
  düzenleme ──► POST /api/export-pdf ──► fpdf2 ──► PDF
```

**RAG kısmı bilerek hafif tutuldu.** Gömme (embedding) veya vektör veritabanı yok. Kayıtlar, ilan metnindeki kelimelerle eşleşme üzerinden puanlanır: beceri eşleşmesi en yüksek ağırlığı taşır, ardından başlık, rol, özet ve öne çıkanlar gelir. Hiçbir kayıt eşleşmezse ilk 3 kayıt kullanılır. Küçük bir havuz için yeterli ve ek maliyet getirmiyor. Havuz büyürse embedding tabanlı aramaya geçmek mantıklı olur.

Modelin cevabı Pydantic şemasına (`ApplicationPackage`) bağlıdır, yani arayüz serbest metin değil doğrulanmış JSON alır.

## Teknolojiler

| Katman | Kullanılanlar |
| --- | --- |
| Arayüz | React 19, Vite, Tailwind CSS 4 |
| API | FastAPI, Pydantic, Uvicorn |
| AI | Google Gemini (`google-genai`) |
| Retrieval | Kendi yazdığım anahtar kelime tabanlı puanlama (`rag_store.py`) |
| PDF | pdfplumber (okuma), fpdf2 (üretim) |
| Yayın | Vercel (arayüz), Render (API) |

## Proje yapısı

```
NexCV/
├── backend/
│   ├── requirements.txt
│   ├── data/
│   │   └── career_bank.json     # Kariyer havuzu
│   └── app/
│       ├── main.py              # Endpoint'ler, CORS
│       ├── schemas.py           # Pydantic modelleri
│       ├── rag_store.py         # Havuz okuma/yazma ve eşleştirme
│       └── services/
│           ├── pdf_parser.py    # PDF → metin
│           ├── ai_engine.py     # Gemini çağrısı ve sistem talimatı
│           ├── pdf_builder.py   # Düzenlenmiş CV → PDF
│           └── tailor_service.py
└── frontend/
    └── src/
        ├── App.jsx              # Arayüz
        └── main.jsx
```

## Yerelde çalıştırma

Gereksinimler: Python 3.11+, Node.js 20.19+ ve bir [Gemini API anahtarı](https://aistudio.google.com/apikey).

**1. Backend**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

`backend/.env` dosyasını oluştur:

```env
GEMINI_API_KEY=anahtarini_buraya_yaz
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Sağlık kontrolü: http://127.0.0.1:8000/health

**2. Frontend**

```bash
cd frontend
npm install
npm run dev
```

Arayüz http://localhost:5173 adresinde açılır. `VITE_API_URL` tanımlı değilse ve sayfa `localhost`/`127.0.0.1` üzerinden açıldıysa API adresi otomatik olarak `http://127.0.0.1:8000` olur.

## Ortam değişkenleri

| Değişken | Nerede | Açıklama |
| --- | --- | --- |
| `GEMINI_API_KEY` | Backend | Zorunlu. |
| `ALLOWED_ORIGINS` | Backend | Virgülle ayrılmış izinli arayüz adresleri. Boşsa `localhost:5173`, `127.0.0.1:5173` ve `nexcv-mu.vercel.app` kabul edilir. |
| `VITE_API_URL` | Frontend | API'nin temel adresi, örn. `https://nexcv-backend-b6tq.onrender.com`. |

> `VITE_*` değişkenleri **build sırasında** pakete gömülür. Vercel'de `VITE_API_URL` değiştirdikten sonra yeniden deploy almak gerekir.

## API

| Endpoint | Açıklama |
| --- | --- |
| `POST /api/tailor` | `multipart/form-data`: `cv_file` (PDF), `job_description` (min. 20 karakter), `focus_area`, `language`, `tone`. Skor, eksik kelimeler, uyarlanmış CV, mail taslakları ve notları döner. |
| `POST /api/export-pdf` | Düzenlenmiş CV JSON'unu alır, PDF döner. |
| `GET /api/career-bank` | Havuzdaki tüm kayıtları listeler. |
| `POST /api/career-bank` | Havuza kayıt ekler. |
| `GET /health` | `{"status": "ok"}` |

### Kariyer havuzu kaydı

Kayıt türü `project` veya `experience` olabilir.

```json
{
  "id": "proj-nexcv-fullstack",
  "title": "NexCV — Full-Stack AI Resume Tailoring & PDF Export",
  "entry_type": "project",
  "role_or_context": "Full-Stack Developer",
  "period": "2026",
  "summary": "React/Vite ve FastAPI ile geliştirilmiş, Gemini ile CV uyarlayan web uygulaması.",
  "skills": ["React", "FastAPI", "Python", "Gemini API", "fpdf2"],
  "highlights": [
    "LLM uyarlama akışını PDF üretiminden ayıran uç noktalar tasarladım."
  ]
}
```

Arayüzdeki "Kariyer Havuzu" bölümünden de kayıt ekleyip listeleyebilirsin.

## Dağıtım notları

- **Render ücretsiz katmanı:** Servis boşta uyur, ilk istek birkaç saniye gecikebilir. Ayrıca disk kalıcı değildir; çalışma anında havuza eklenen kayıtlar servis yeniden başlayınca silinebilir. Kalıcı veri için harici bir veritabanı kullanmak ya da kayıtları repodaki `career_bank.json` içine eklemek gerekir.
- **Kimlik doğrulama yok:** Kariyer havuzu uçları herkese açıktır. Canlı sürümde havuzu gören ve kayıt ekleyen herkes aynı veriyi paylaşır. Gerçek kişisel bilgi girmemek en güvenlisi.
- **Yazı tipi:** PDF'te Türkçe karakterlerin düzgün çıkması için sunucuda Arial (Windows) veya DejaVu Sans (Linux) bulunmalı. İkisi de yoksa Helvetica'ya düşer ve ç, ğ, ş gibi harfler bozulabilir.

## Bilinen sınırlar

- Taranmış (görsel) PDF'ler desteklenmiyor.
- Model yalnızca CV'de ve havuzda yazanla çalışır. ATS skoru kesin bir ölçü değil, yönlendirici bir tahmin.
- Yüklenen CV sunucuda saklanmaz ama metni Gemini API'sine gönderilir. Hassas bilgi içeren bir CV yüklemeden önce bunu göz önünde bulundur.
- Mail taslağı talimatı şu an yazarın kendi profiline göre ayarlı. Başka biri kullanacaksa `ai_engine.py` içindeki `SYSTEM_INSTRUCTION` düzenlenmeli.

## Yol haritası

- [ ] Embedding tabanlı havuz araması
- [ ] Havuz için kalıcı depolama
- [ ] Havuz kayıtlarını düzenleme ve silme
- [ ] Alternatif başlıkların arayüzde gösterilmesi
- [ ] Birden fazla PDF şablonu

---

<a id="english"></a>

# NexCV Studio (English)

[🇹🇷 Türkçe](#nexcv-studio) · **🇬🇧 English**

Upload your CV as a PDF and paste the job posting. NexCV rewrites your CV for that role, drawing on the relevant projects and experience in your career bank, scores the ATS match, lists missing keywords, and drafts a cover email in Turkish and English. You can edit the result in the browser and download it as a PDF.

| | |
| --- | --- |
| **Frontend** | https://nexcv-mu.vercel.app (Vercel) |
| **API** | https://nexcv-backend-b6tq.onrender.com (Render) |

---

## Why I built it

Tailoring a CV for every posting and writing a new cover letter each time is slow, and pasting a CV into a general-purpose chatbot often returns padded, boilerplate text. NexCV puts the whole flow in one place. The prompt tells the model not to invent experience, titles, or skills that aren't in your CV, and to avoid stock phrases.

## Features

- **CV parsing from PDF:** Text is extracted server-side (max 3 MB, must be a text-based PDF; scanned images aren't supported).
- **Career bank (RAG):** Keep projects and experience that don't fit on your CV in `career_bank.json`. For each application, the 3 records that best match the posting are retrieved and passed to the model as extra context.
- **Job-specific tailoring:** Experience and projects are reordered by relevance to the posting and your chosen focus area, and bullets are rewritten as action, context, outcome.
- **ATS match score (0–100)** and **missing keywords** that don't stand out in your CV.
- **Focus area, language, tone:** Presets are included (Backend & Distributed Systems, AI/Data/Computer Vision, QA/Test/Systems Engineering, and more), and you can add your own for all three.
- **Editable output:** Change the headline, contact line, summary, and experience/project bullets before exporting.
- **TR / EN cover email:** Four short paragraphs, one-click copy.
- **Optimization notes:** Short explanations of what the model changed and why.
- **PDF export:** The edited CV is rendered as a clean A4 PDF.

## How it works

```
PDF + job text + focus/language/tone
        │
        ▼
React UI ──► POST /api/tailor
                │
                ├─► pdfplumber ─────────► CV text
                ├─► rag_store ──────────► top 3 matching records
                │   (career_bank.json)
                ▼
         Gemini (schema-bound JSON output)
                │
   ◄── ApplicationPackage ◄┘
   │
 edit ──► POST /api/export-pdf ──► fpdf2 ──► PDF
```

**The RAG part is deliberately lightweight.** There are no embeddings or vector database. Records are scored by keyword overlap with the job posting: skill matches weigh the most, followed by title, role, summary, and highlights. If nothing matches, the first 3 records are used. That's enough for a small bank and adds no extra cost. If the bank grows, moving to embedding-based search would make sense.

The model's response is bound to a Pydantic schema (`ApplicationPackage`), so the UI receives validated JSON rather than free text.

## Tech stack

| Layer | Tools |
| --- | --- |
| Frontend | React 19, Vite, Tailwind CSS 4 |
| API | FastAPI, Pydantic, Uvicorn |
| AI | Google Gemini (`google-genai`) |
| Retrieval | Custom keyword scoring (`rag_store.py`) |
| PDF | pdfplumber (reading), fpdf2 (generation) |
| Hosting | Vercel (frontend), Render (API) |

## Project structure

```
NexCV/
├── backend/
│   ├── requirements.txt
│   ├── data/
│   │   └── career_bank.json     # Career bank
│   └── app/
│       ├── main.py              # Endpoints, CORS
│       ├── schemas.py           # Pydantic models
│       ├── rag_store.py         # Bank read/write and matching
│       └── services/
│           ├── pdf_parser.py    # PDF → text
│           ├── ai_engine.py     # Gemini call and system instruction
│           ├── pdf_builder.py   # Edited CV → PDF
│           └── tailor_service.py
└── frontend/
    └── src/
        ├── App.jsx              # UI
        └── main.jsx
```

## Running locally

Requirements: Python 3.11+, Node.js 20.19+, and a [Gemini API key](https://aistudio.google.com/apikey).

**1. Backend**

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env`:

```env
GEMINI_API_KEY=your_key_here
ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
```

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check: http://127.0.0.1:8000/health

**2. Frontend**

```bash
cd frontend
npm install
npm run dev
```

The UI runs at http://localhost:5173. If `VITE_API_URL` isn't set and the page is opened from `localhost`/`127.0.0.1`, the API URL falls back to `http://127.0.0.1:8000`.

## Environment variables

| Variable | Where | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | Backend | Required. |
| `ALLOWED_ORIGINS` | Backend | Comma-separated allowed frontend origins. If empty, `localhost:5173`, `127.0.0.1:5173` and `nexcv-mu.vercel.app` are allowed. |
| `VITE_API_URL` | Frontend | Base URL of the API, e.g. `https://nexcv-backend-b6tq.onrender.com`. |

> `VITE_*` variables are baked in **at build time**. After changing `VITE_API_URL` on Vercel, redeploy.

## API

| Endpoint | Description |
| --- | --- |
| `POST /api/tailor` | `multipart/form-data`: `cv_file` (PDF), `job_description` (min. 20 chars), `focus_area`, `language`, `tone`. Returns the score, missing keywords, tailored CV, cover emails, and notes. |
| `POST /api/export-pdf` | Takes the edited CV JSON and returns a PDF. |
| `GET /api/career-bank` | Lists all records in the bank. |
| `POST /api/career-bank` | Adds a record to the bank. |
| `GET /health` | `{"status": "ok"}` |

### Career bank record

`entry_type` can be `project` or `experience`.

```json
{
  "id": "proj-nexcv-fullstack",
  "title": "NexCV — Full-Stack AI Resume Tailoring & PDF Export",
  "entry_type": "project",
  "role_or_context": "Full-Stack Developer",
  "period": "2026",
  "summary": "Web app built with React/Vite and FastAPI that tailors resumes with Gemini.",
  "skills": ["React", "FastAPI", "Python", "Gemini API", "fpdf2"],
  "highlights": [
    "Designed endpoints that separate LLM tailoring from PDF generation."
  ]
}
```

You can also add and list records from the "Career Bank" section of the UI.

## Deployment notes

- **Render free tier:** The service sleeps when idle, so the first request can be slow. The disk is also ephemeral: records added at runtime can disappear when the service restarts. For persistent data, use an external database or commit records to `career_bank.json` in the repo.
- **No authentication:** The career bank endpoints are public. Everyone using the live version sees and writes to the same data, so it's safest not to enter real personal details.
- **Fonts:** For Turkish characters to render correctly in the exported PDF, the server needs Arial (Windows) or DejaVu Sans (Linux). Without either, it falls back to Helvetica and characters like ç, ğ, ş may break.

## Known limitations

- Scanned (image-only) PDFs aren't supported.
- The model only works with what's in the CV and the bank. The ATS score is a guiding estimate, not an exact measure.
- Uploaded CVs aren't stored on the server, but their text is sent to the Gemini API. Keep that in mind before uploading a CV with sensitive details.
- The cover email instructions are currently tuned to the author's own profile. To use it for someone else, edit `SYSTEM_INSTRUCTION` in `ai_engine.py`.

## Roadmap

- [ ] Embedding-based bank search
- [ ] Persistent storage for the bank
- [ ] Edit and delete bank records
- [ ] Show alternative headlines in the UI
- [ ] Multiple PDF templates
