# NexCV Studio

**🇹🇷 Türkçe** · [🇬🇧 English](#english)

CV'ni PDF olarak yükle, başvuracağın ilanı yapıştır; NexCV CV'ni o ilana göre yeniden düzenlesin, ATS uyum skorunu hesaplasın, eksik anahtar kelimeleri göstersin ve Türkçe/İngilizce başvuru maili taslağını hazırlasın. Sonucu tarayıcıda düzenleyip PDF olarak indirebilirsin.

**Canlı demo:** https://nexcv-mu.vercel.app

---

## Neden yaptım?

Her ilan için CV'yi baştan düzenlemek ve her seferinde yeni bir ön yazı yazmak zaman alıyor. Genel amaçlı bir sohbet botuna CV yapıştırınca da çoğu zaman şişirilmiş, "vizyonunuzu büyük bir ilgiyle inceledim" tarzı metinler çıkıyor. NexCV bu işi tek akışta çözmeyi hedefliyor ve modelin CV'de olmayan bir deneyimi veya yetkinliği uydurmasını açıkça yasaklıyor.

## Neler yapıyor?

- **PDF'ten CV okuma:** Yüklenen PDF'in metni sunucuda çıkarılır (en fazla 3 MB, metin seçilebilir PDF olmalı; taranmış görseller okunmaz).
- **İlana göre uyarlama:** Deneyim ve projeler ilanın içeriğine ve seçtiğin odak alanına göre yeniden sıralanır, maddeler "ne yaptım, hangi bağlamda, ne çıktı" netliğinde yeniden yazılır.
- **ATS uyum skoru (0–100)** ve CV'de öne çıkmayan **eksik anahtar kelimeler**.
- **Odak alanı seçimi:** Backend & Distributed Systems, AI/Data/Computer Vision, QA/Test/Systems Engineering, Product/Process/Business Analysis, Defense/Simulation/Embedded gibi hazır alanlar var; istediğin alanı kendin de ekleyebilirsin.
- **Dil ve ton:** Otomatik / Türkçe / English; Kurumsal & ATS, Hızlı Etki, Teknik Derinlik. Bunlara da özel seçenek eklenebilir.
- **Düzenlenebilir sonuç:** Başlık, iletişim satırı, özet ve deneyim/proje maddelerini indirmeden önce tarayıcıda değiştirebilirsin.
- **TR / EN mail taslağı:** Dört kısa paragraflık, kalıp cümlelerden arındırılmış başvuru maili. Tek tıkla kopyalanır.
- **Optimizasyon notları:** Modelin CV'de neyi neden değiştirdiğini kısa maddelerle açıklar.
- **PDF dışa aktarım:** Düzenlenmiş CV, sade bir A4 şablonla PDF olarak indirilir.

## Nasıl çalışıyor?

```
PDF + ilan metni + odak/dil/ton
        │
        ▼
React arayüzü ──► POST /api/tailor ──► pdfplumber (metin çıkarma)
                                          │
                                          ▼
                                  Gemini (yapılandırılmış JSON çıktı)
                                          │
        ◄───────── ApplicationPackage ◄───┘
        │
   düzenleme ──► POST /api/export-pdf ──► fpdf2 ──► PDF
```

Modelin cevabı Pydantic şemasına (`ApplicationPackage`) bağlıdır; yani arayüz serbest metin değil, doğrulanmış bir JSON alır.

## Teknolojiler

| Katman | Kullanılanlar |
| --- | --- |
| Arayüz | React 19, Vite, Tailwind CSS 4 |
| API | FastAPI, Pydantic, Uvicorn |
| AI | Google Gemini (`google-genai`) |
| PDF | pdfplumber (okuma), fpdf2 (üretim) |
| Yayın | Vercel (arayüz) |

## Proje yapısı

```
NexCV/
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py              # FastAPI uygulaması ve endpoint'ler
│       ├── schemas.py           # Pydantic modelleri
│       └── services/
│           ├── pdf_parser.py    # PDF → metin
│           ├── ai_engine.py     # Gemini çağrısı ve sistem talimatı
│           ├── pdf_builder.py   # Düzenlenmiş CV → PDF
│           └── tailor_service.py
└── frontend/
    ├── index.html
    └── src/
        ├── App.jsx              # Tüm arayüz
        └── main.jsx
```

## Yerelde çalıştırma

Gereksinimler: Python 3.11+, Node.js 20+ ve bir [Gemini API anahtarı](https://aistudio.google.com/apikey).

**1. Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install google-genai pdfplumber fpdf2 python-multipart
```

`backend/` klasöründe bir `.env` dosyası oluştur:

```env
GEMINI_API_KEY=anahtarini_buraya_yaz
# İsteğe bağlı, virgülle ayır. Boşsa localhost:5173 ve Vercel adresi kabul edilir.
ALLOWED_ORIGINS=http://localhost:5173
```

```bash
uvicorn app.main:app --reload --port 8000
```

**2. Frontend**

```bash
cd frontend
npm install
npm run dev
```

Arayüz `http://localhost:5173`, API `http://127.0.0.1:8000` adresinde açılır. Sağlık kontrolü için `GET /health` kullanılabilir.

## API

| Endpoint | Açıklama |
| --- | --- |
| `POST /api/tailor` | `multipart/form-data`: `cv_file` (PDF), `job_description` (min. 20 karakter), `focus_area`, `language`, `tone`. Skor, eksik kelimeler, uyarlanmış CV, mail taslakları ve notları döner. |
| `POST /api/export-pdf` | Düzenlenmiş CV JSON'unu alır, PDF dosyası döner. |
| `GET /health` | `{"status": "ok"}` |

## Bilinen sınırlar

- PDF çıktısında Türkçe karakterlerin doğru görünmesi için sunucuda Arial (Windows) veya DejaVu Sans (Linux) fontu bulunmalı. İkisi de yoksa Helvetica'ya düşer ve ç, ğ, ş gibi harfler bozulabilir.
- Taranmış (görsel) PDF'ler desteklenmiyor.
- Çıktı kalitesi CV'nin kalitesine bağlı: model yalnızca CV'de yazanla çalışır, ATS skoru da kesin bir ölçü değil, yönlendirici bir tahmin.
- Yüklenen CV'ler sunucuda saklanmaz, ancak metin Gemini API'sine gönderilir. Hassas bilgi içeren bir CV yüklemeden önce bunu göz önünde bulundur.

## Yol haritası

- [ ] Backend adresinin ortam değişkeninden okunması
- [ ] Alternatif başlıkların arayüzde gösterilmesi
- [ ] Birden fazla PDF şablonu
- [ ] Geçmiş başvuruların kaydedilmesi

---

<a id="english"></a>

# NexCV Studio (English)

[🇹🇷 Türkçe](#nexcv-studio) · **🇬🇧 English**

Upload your CV as a PDF, paste the job posting, and NexCV rewrites your CV for that role, scores the ATS match, lists missing keywords, and drafts a cover email in Turkish and English. You can edit the result in the browser and download it as a PDF.

**Live demo:** https://nexcv-mu.vercel.app

---

## Why I built it

Tailoring a CV for every posting and writing a fresh cover letter each time is slow. Pasting a CV into a general-purpose chatbot often returns padded, boilerplate text. NexCV puts the whole flow in one place, and its prompt explicitly forbids inventing experience, titles, or skills that aren't in your CV.

## Features

- **CV parsing from PDF:** Text is extracted server-side (max 3 MB, must be a text-based PDF; scanned images aren't supported).
- **Job-specific tailoring:** Experience and projects are reordered by relevance to the posting and your chosen focus area, and bullets are rewritten as action, context, outcome.
- **ATS match score (0–100)** and a list of **missing keywords**.
- **Focus areas:** Backend & Distributed Systems, AI/Data/Computer Vision, QA/Test/Systems Engineering, Product/Process/Business Analysis, Defense/Simulation/Embedded, plus your own custom areas.
- **Language and tone:** Auto / Türkçe / English; Corporate & ATS, Fast Impact, Technical Depth. Custom options can be added for both.
- **Editable output:** Change the headline, contact line, summary, and experience/project bullets in the browser before exporting.
- **TR / EN cover email:** Four short paragraphs, written to avoid stock phrases. One-click copy.
- **Optimization notes:** Short explanations of what the model changed and why.
- **PDF export:** The edited CV is rendered as a clean A4 PDF.

## How it works

```
PDF + job text + focus/language/tone
        │
        ▼
React UI ──► POST /api/tailor ──► pdfplumber (text extraction)
                                      │
                                      ▼
                              Gemini (structured JSON output)
                                      │
        ◄──────── ApplicationPackage ◄┘
        │
   edit in browser ──► POST /api/export-pdf ──► fpdf2 ──► PDF
```

The model's response is bound to a Pydantic schema (`ApplicationPackage`), so the UI receives validated JSON rather than free text.

## Tech stack

| Layer | Tools |
| --- | --- |
| Frontend | React 19, Vite, Tailwind CSS 4 |
| API | FastAPI, Pydantic, Uvicorn |
| AI | Google Gemini (`google-genai`) |
| PDF | pdfplumber (reading), fpdf2 (generation) |
| Hosting | Vercel (frontend) |

## Project structure

```
NexCV/
├── backend/
│   ├── requirements.txt
│   └── app/
│       ├── main.py              # FastAPI app and endpoints
│       ├── schemas.py           # Pydantic models
│       └── services/
│           ├── pdf_parser.py    # PDF → text
│           ├── ai_engine.py     # Gemini call and system instruction
│           ├── pdf_builder.py   # Edited CV → PDF
│           └── tailor_service.py
└── frontend/
    ├── index.html
    └── src/
        ├── App.jsx              # Entire UI
        └── main.jsx
```

## Running locally

Requirements: Python 3.11+, Node.js 20+, and a [Gemini API key](https://aistudio.google.com/apikey).

**1. Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pip install google-genai pdfplumber fpdf2 python-multipart
```

Create a `.env` file inside `backend/`:

```env
GEMINI_API_KEY=your_key_here
# Optional, comma-separated. If empty, localhost:5173 and the Vercel URL are allowed.
ALLOWED_ORIGINS=http://localhost:5173
```

```bash
uvicorn app.main:app --reload --port 8000
```

**2. Frontend**

```bash
cd frontend
npm install
npm run dev
```

The UI runs at `http://localhost:5173` and the API at `http://127.0.0.1:8000`. Use `GET /health` for a quick health check.

## API

| Endpoint | Description |
| --- | --- |
| `POST /api/tailor` | `multipart/form-data`: `cv_file` (PDF), `job_description` (min. 20 chars), `focus_area`, `language`, `tone`. Returns the score, missing keywords, tailored CV, cover emails, and notes. |
| `POST /api/export-pdf` | Takes the edited CV JSON and returns a PDF file. |
| `GET /health` | `{"status": "ok"}` |

## Known limitations

- For Turkish characters to render correctly in the exported PDF, the server needs Arial (Windows) or DejaVu Sans (Linux). Without either, it falls back to Helvetica and characters like ç, ğ, ş may break.
- Scanned (image-only) PDFs aren't supported.
- Output quality depends on the CV you give it: the model only works with what's written there, and the ATS score is a guiding estimate, not an exact measure.
- Uploaded CVs aren't stored on the server, but their text is sent to the Gemini API. Keep that in mind before uploading a CV with sensitive details.

## Roadmap

- [ ] Read the backend URL from an environment variable
- [ ] Show alternative headlines in the UI
- [ ] Multiple PDF templates
- [ ] Save past applications
