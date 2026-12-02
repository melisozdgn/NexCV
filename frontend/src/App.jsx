import { useEffect, useState } from "react";

const RAW_API_BASE = (import.meta.env.VITE_API_URL || "").trim().replace(/\/+$/, "");
const API_BASE_URL =
  RAW_API_BASE ||
  (typeof window !== "undefined" && ["localhost", "127.0.0.1"].includes(window.location.hostname)
    ? "http://127.0.0.1:8000"
    : "");



const FOCUS_AREAS = [
  "Auto / Role-Aligned",
  "Backend & Distributed Systems",
  "AI, Data & Computer Vision",
  "QA, Test & Systems Engineering",
  "Product, Process & Business Analysis",
  "Defense, Simulation ,Embedded Systems",
];

const LANGUAGE_OPTIONS = [
  { value: "auto", label: "Otomatik" },
  { value: "tr", label: "Türkçe" },
  { value: "en", label: "English" },
];

const TONE_OPTIONS = [
  { value: "ats_corporate", label: "Kurumsal & ATS" },
  { value: "startup_impact", label: "Hızlı Etki" },
  { value: "technical_depth", label: "Teknik Derinlik" },
];

export default function App() {
  const [cvFile, setCvFile] = useState(null);
  const [jobDescription, setJobDescription] = useState("");

  const [customFocusAreas, setCustomFocusAreas] = useState([]);
  const [focusArea, setFocusArea] = useState(FOCUS_AREAS[0]);
  const [isAddingFocus, setIsAddingFocus] = useState(false);
  const [customFocusInput, setCustomFocusInput] = useState("");

  const [customLanguages, setCustomLanguages] = useState([]);
  const [language, setLanguage] = useState("auto");
  const [isAddingLanguage, setIsAddingLanguage] = useState(false);
  const [customLanguageInput, setCustomLanguageInput] = useState("");

  const [customTones, setCustomTones] = useState([]);
  const [tone, setTone] = useState("ats_corporate");
  const [isAddingTone, setIsAddingTone] = useState(false);
  const [customToneInput, setCustomToneInput] = useState("");

  const [loading, setLoading] = useState(false);
  const [exporting, setExporting] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState(null);
  const [editableCv, setEditableCv] = useState(null);
  const [mailLang, setMailLang] = useState("tr");
  const [copied, setCopied] = useState(false);

  const [bankEntries, setBankEntries] = useState([]);
  const [bankLoading, setBankLoading] = useState(false);
  const [bankSaving, setBankSaving] = useState(false);
  const [bankMessage, setBankMessage] = useState("");
  const [bankTitle, setBankTitle] = useState("");
  const [bankType, setBankType] = useState("project");
  const [bankRole, setBankRole] = useState("");
  const [bankPeriod, setBankPeriod] = useState("");
  const [bankSkills, setBankSkills] = useState("");
  const [bankSummary, setBankSummary] = useState("");
  const [bankHighlights, setBankHighlights] = useState("");

  const loadCareerBank = async () => {
    setBankLoading(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/career-bank`);
      if (!res.ok) return;
      const data = await res.json();
      setBankEntries(Array.isArray(data.entries) ? data.entries : []);
    } catch (_) {
    } finally {
      setBankLoading(false);
    }
  };

  useEffect(() => {
    loadCareerBank();
  }, []);

  const handleAddBankEntry = async (e) => {
    e.preventDefault();
    setBankMessage("");
    if (bankTitle.trim().length < 2 || bankSummary.trim().length < 5) {
      setBankMessage("Başlık ve en az 5 karakter özet girin.");
      return;
    }
    setBankSaving(true);
    try {
      const res = await fetch(`${API_BASE_URL}/api/career-bank`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: bankTitle.trim(),
          entry_type: bankType,
          role_or_context: bankRole.trim(),
          period: bankPeriod.trim(),
          skills: bankSkills.split(",").map((s) => s.trim()).filter(Boolean),
          summary: bankSummary.trim(),
          highlights: bankHighlights.split("\n").map((h) => h.trim()).filter(Boolean),
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Kayıt eklenemedi.");
      setBankTitle("");
      setBankRole("");
      setBankPeriod("");
      setBankSkills("");
      setBankSummary("");
      setBankHighlights("");
      setBankMessage("Kayıt havuza eklendi.");
      await loadCareerBank();
    } catch (err) {
      setBankMessage(err.message || "Kayıt eklenirken hata oluştu.");
    } finally {
      setBankSaving(false);
    }
  };

  const allFocusAreas = [...FOCUS_AREAS, ...customFocusAreas];
  const allLanguages = [...LANGUAGE_OPTIONS, ...customLanguages];
  const allTones = [...TONE_OPTIONS, ...customTones];

  const handleAddCustomFocus = () => {
    const trimmed = customFocusInput.trim();
    if (!trimmed) return;

    const existing = allFocusAreas.find(
      (item) => item.toLowerCase() === trimmed.toLowerCase()
    );

    if (existing) {
      setFocusArea(existing);
    } else {
      setCustomFocusAreas((prev) => [...prev, trimmed]);
      setFocusArea(trimmed);
    }

    setCustomFocusInput("");
    setIsAddingFocus(false);
  };

  const handleAddCustomLanguage = () => {
    const trimmed = customLanguageInput.trim();
    if (!trimmed) return;

    const existing = allLanguages.find(
      (item) =>
        item.value.toLowerCase() === trimmed.toLowerCase() ||
        item.label.toLowerCase() === trimmed.toLowerCase()
    );

    if (existing) {
      setLanguage(existing.value);
    } else {
      setCustomLanguages((prev) => [...prev, { value: trimmed, label: trimmed }]);
      setLanguage(trimmed);
    }

    setCustomLanguageInput("");
    setIsAddingLanguage(false);
  };

  const handleAddCustomTone = () => {
    const trimmed = customToneInput.trim();
    if (!trimmed) return;

    const existing = allTones.find(
      (item) =>
        item.value.toLowerCase() === trimmed.toLowerCase() ||
        item.label.toLowerCase() === trimmed.toLowerCase()
    );

    if (existing) {
      setTone(existing.value);
    } else {
      setCustomTones((prev) => [...prev, { value: trimmed, label: trimmed }]);
      setTone(trimmed);
    }

    setCustomToneInput("");
    setIsAddingTone(false);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    if (!cvFile) return setError("Lütfen bir PDF CV dosyası seçiniz.");
    if (jobDescription.trim().length < 20) {
      return setError("Lütfen en az 20 karakterlik bir iş ilanı metni girin.");
    }
    setLoading(true);
    try {
      const formData = new FormData();
      formData.append("cv_file", cvFile);
      formData.append("job_description", jobDescription);
      formData.append("focus_area", focusArea);
      formData.append("language", language);
      formData.append("tone", tone);

      const res = await fetch(`${API_BASE_URL}/api/tailor`, {
        method: "POST",
        body: formData,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "İstek sırasında hata oluştu.");

      setResult(data);
      setEditableCv(structuredClone(data.tailored_cv));
      setMailLang(language.toLowerCase() === "en" ? "en" : "tr");
    } catch (err) {
      setError(err.message || "Beklenmeyen bir hata oluştu.");
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPdf = async () => {
    if (!editableCv) return;
    setExporting(true);
    setError("");
    try {
      const res = await fetch(`${API_BASE_URL}/api/export-pdf`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(editableCv),
      });
      if (!res.ok) throw new Error("PDF oluşturulurken hata oluştu.");
      const blob = await res.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      const safeName = (editableCv.full_name || "Tailored_CV").replace(
        /[^a-zA-Z0-9_-]/g,
        "_"
      );
      a.download = `${safeName}_Tailored.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(err.message || "PDF indirilemedi.");
    } finally {
      setExporting(false);
    }
  };

  const updateExpHighlight = (eIdx, hIdx, value) => {
    setEditableCv((prev) => {
      const next = structuredClone(prev);
      next.experiences[eIdx].highlights[hIdx] = value;
      return next;
    });
  };

  const updateProjHighlight = (pIdx, hIdx, value) => {
    setEditableCv((prev) => {
      const next = structuredClone(prev);
      next.projects[pIdx].highlights[hIdx] = value;
      return next;
    });
  };

  const handleCopyMail = async () => {
    await navigator.clipboard.writeText(activeMail);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const activeMail =
    mailLang === "en"
      ? result?.cover_letter_en || result?.cover_letter || ""
      : result?.cover_letter_tr || result?.cover_letter || "";

  return (
    <div className="min-h-screen bg-white text-slate-800">
      <header className="sticky top-0 z-10 bg-white/95 backdrop-blur border-b border-teal-100">
        <div className="max-w-7xl mx-auto px-6 py-4 flex flex-wrap items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-teal-600 text-white font-bold flex items-center justify-center shadow-xs">
              NX
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight text-slate-900">
                NexCV Studio
              </h1>
              <p className="text-xs text-slate-500">
                CV uyarlama, PDF dışa aktarım ve TR/EN mail stüdyosu
              </p>
            </div>
          </div>

          {editableCv && (
            <button
              type="button"
              onClick={handleDownloadPdf}
              disabled={exporting}
              className="px-4 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-sm font-semibold text-white shadow-xs transition cursor-pointer"
            >
              {exporting ? "PDF Hazırlanıyor..." : "Kabul Et & PDF İndir"}
            </button>
          )}
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-7 grid grid-cols-1 lg:grid-cols-12 gap-6">
        <form
          onSubmit={handleSubmit}
          className="lg:col-span-5 bg-white border border-teal-100 rounded-2xl p-5 shadow-xs space-y-4 h-fit"
        >
          <div>
            <label className="block text-sm font-semibold text-slate-800 mb-1.5">
              CV PDF Dosyası (max 3 MB)
            </label>
            <input
              type="file"
              accept="application/pdf,.pdf"
              onChange={(e) => setCvFile(e.target.files?.[0] || null)}
              className="block w-full text-sm text-slate-600 file:mr-3 file:py-2 file:px-3.5 file:rounded-xl file:border file:border-teal-200 file:bg-teal-50 file:text-teal-800 file:font-medium hover:file:bg-teal-100 cursor-pointer"
            />
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-800 mb-1.5">
              Odak Alanı
            </label>
            <div className="flex flex-wrap gap-1.5">
              {allFocusAreas.map((area) => (
                <button
                  key={area}
                  type="button"
                  onClick={() => setFocusArea(area)}
                  className={`px-2.5 py-1.5 rounded-xl text-xs font-medium border transition cursor-pointer ${
                    focusArea === area
                      ? "bg-teal-600 border-teal-600 text-white"
                      : "bg-teal-50/50 border-teal-100 text-slate-700 hover:bg-teal-50"
                  }`}
                >
                  {area}
                </button>
              ))}

              <button
                type="button"
                onClick={() => {
                  setIsAddingFocus((prev) => !prev);
                  setCustomFocusInput("");
                }}
                aria-label="Özel odak alanı ekle"
                title="Özel odak alanı ekle"
                className="px-2.5 py-1.5 rounded-xl text-xs font-semibold border border-dashed border-teal-300 bg-white text-teal-700 hover:bg-teal-50 transition cursor-pointer"
              >
                {isAddingFocus ? "×" : "+"}
              </button>
            </div>

            {isAddingFocus && (
              <div className="mt-2 flex items-center gap-2">
                <input
                  type="text"
                  value={customFocusInput}
                  onChange={(e) => setCustomFocusInput(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === "Enter") {
                      e.preventDefault();
                      handleAddCustomFocus();
                    }
                  }}
                  placeholder="Örn: DevOps & Cloud, İş Analizi..."
                  autoFocus
                  className="flex-1 rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-1.5 text-xs text-slate-800 placeholder:text-slate-400"
                />
                <button
                  type="button"
                  onClick={handleAddCustomFocus}
                  className="px-3 py-1.5 rounded-xl text-xs font-semibold bg-teal-600 hover:bg-teal-700 text-white transition cursor-pointer"
                >
                  Ekle
                </button>
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-semibold text-slate-800 mb-1">
                Dil
              </label>
              <div className="flex items-center gap-1.5">
                <select
                  value={language}
                  onChange={(e) => setLanguage(e.target.value)}
                  className="flex-1 min-w-0 rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-2 text-sm text-slate-800"
                >
                  {allLanguages.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  onClick={() => {
                    setIsAddingLanguage((prev) => !prev);
                    setCustomLanguageInput("");
                  }}
                  aria-label="Özel dil ekle"
                  title="Özel dil ekle"
                  className="w-9 h-[38px] shrink-0 rounded-xl text-sm font-semibold border border-dashed border-teal-300 bg-white text-teal-700 hover:bg-teal-50 flex items-center justify-center transition cursor-pointer"
                >
                  {isAddingLanguage ? "×" : "+"}
                </button>
              </div>
              {isAddingLanguage && (
                <div className="mt-1.5 flex items-center gap-1.5">
                  <input
                    type="text"
                    value={customLanguageInput}
                    onChange={(e) => setCustomLanguageInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") {
                        e.preventDefault();
                        handleAddCustomLanguage();
                      }
                    }}
                    placeholder="Örn: Almanca..."
                    autoFocus
                    className="flex-1 min-w-0 rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-2.5 py-1.5 text-xs text-slate-800 placeholder:text-slate-400"
                  />
                  <button
                    type="button"
                    onClick={handleAddCustomLanguage}
                    className="px-2.5 py-1.5 rounded-xl text-xs font-semibold bg-teal-600 hover:bg-teal-700 text-white transition cursor-pointer"
                  >
                    Ekle
                  </button>
                </div>
              )}
            </div>

            <div>
              <label className="block text-sm font-semibold text-slate-800 mb-1">
                Anlatım Tonu
              </label>
              <div className="flex items-center gap-1.5">
                <select
                  value={tone}
                  onChange={(e) => setTone(e.target.value)}
                  className="flex-1 min-w-0 rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-2 text-sm text-slate-800"
                >
                  {allTones.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
                <button
                  type="button"
                  onClick={() => {
                    setIsAddingTone((prev) => !prev);
                    setCustomToneInput("");
                  }}
                  aria-label="Özel anlatım tonu ekle"
                  title="Özel anlatım tonu ekle"
                  className="w-9 h-[38px] shrink-0 rounded-xl text-sm font-semibold border border-dashed border-teal-300 bg-white text-teal-700 hover:bg-teal-50 flex items-center justify-center transition cursor-pointer"
                >
                  {isAddingTone ? "×" : "+"}
                </button>
              </div>
              {isAddingTone && (
                <div className="mt-1.5 flex items-center gap-1.5">
                  <input
                    type="text"
                    value={customToneInput}
                    onChange={(e) => setCustomToneInput(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === "Enter") {
                        e.preventDefault();
                        handleAddCustomTone();
                      }
                    }}
                    placeholder="Örn: Samimi & Teknik..."
                    autoFocus
                    className="flex-1 min-w-0 rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-2.5 py-1.5 text-xs text-slate-800 placeholder:text-slate-400"
                  />
                  <button
                    type="button"
                    onClick={handleAddCustomTone}
                    className="px-2.5 py-1.5 rounded-xl text-xs font-semibold bg-teal-600 hover:bg-teal-700 text-white transition cursor-pointer"
                  >
                    Ekle
                  </button>
                </div>
              )}
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-800 mb-1">
              İş İlanı Metni
            </label>
            <textarea
              rows={8}
              value={jobDescription}
              onChange={(e) => setJobDescription(e.target.value)}
              placeholder="Hedef pozisyonun iş tanımını, istenen yetkinlikleri ve ekip detaylarını yapıştırın..."
              className="w-full rounded-xl bg-teal-50/25 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none p-3 text-sm text-slate-800 placeholder:text-slate-400"
            />
          </div>

          {error && (
            <div className="rounded-xl bg-red-50 border border-red-200 px-3.5 py-2.5 text-sm text-red-700">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full py-2.5 px-4 rounded-xl bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-sm font-semibold text-white shadow-xs transition cursor-pointer"
          >
            {loading ? "CV Analiz Ediliyor..." : "CV ve Başvuru Paketi Oluştur"}
          </button>
        </form>

        <section className="lg:col-span-7 space-y-5">
          {!result || !editableCv ? (
            <div className="bg-teal-50/40 border border-teal-100 rounded-2xl p-10 text-center text-slate-600">
              PDF CV yükleyip iş ilanını yapıştırdığınızda ATS skoru, canlı düzenlenebilir CV, tüm projeler, TR/EN mail taslakları ve PDF indirme seçeneği burada açılır.
            </div>
          ) : (
            <>
              <div className="bg-white border border-teal-100 rounded-2xl p-5 shadow-xs space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-slate-800">
                    ATS Uyum Skoru
                  </span>
                  <span className="text-xl font-bold text-teal-700">
                    {result.ats_match_score} / 100
                  </span>
                </div>
                <div className="w-full bg-teal-100 rounded-full h-2.5 overflow-hidden">
                  <div
                    className="bg-teal-600 h-2.5 transition-all"
                    style={{
                      width: `${Math.min(100, Math.max(0, result.ats_match_score))}%`,
                    }}
                  />
                </div>
                {result.missing_keywords?.length > 0 && (
                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {result.missing_keywords.map((kw) => (
                      <span
                        key={kw}
                        className="px-2.5 py-1 rounded-full text-xs font-medium bg-teal-50 text-teal-800 border border-teal-200"
                      >
                        {kw}
                      </span>
                    ))}
                  </div>
                )}
              </div>

              <div className="bg-white border border-teal-100 rounded-2xl p-5 shadow-xs space-y-4">
                <div className="flex flex-wrap items-center justify-between gap-2 border-b border-teal-50 pb-3">
                  <h2 className="text-base font-bold text-slate-900">
                    {editableCv.full_name} — Düzenlenebilir CV
                  </h2>
                  <button
                    type="button"
                    onClick={handleDownloadPdf}
                    disabled={exporting}
                    className="px-3.5 py-1.5 rounded-xl text-xs font-semibold bg-teal-600 hover:bg-teal-700 text-white cursor-pointer"
                  >
                    {exporting ? "Hazırlanıyor..." : "Kabul Et & PDF İndir"}
                  </button>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 mb-1">
                      Unvan / Başlık
                    </label>
                    <input
                      value={editableCv.headline || ""}
                      onChange={(e) =>
                        setEditableCv({ ...editableCv, headline: e.target.value })
                      }
                      className="w-full rounded-xl bg-teal-50/20 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none px-3 py-2 text-sm text-slate-900"
                    />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold text-slate-600 mb-1">
                      İletişim Satırı
                    </label>
                    <input
                      value={editableCv.contact_line || ""}
                      onChange={(e) =>
                        setEditableCv({
                          ...editableCv,
                          contact_line: e.target.value,
                        })
                      }
                      placeholder="e-posta | telefon | linkedin | github"
                      className="w-full rounded-xl bg-teal-50/20 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none px-3 py-2 text-sm text-slate-900"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-600 mb-1">
                    Profesyonel Özet
                  </label>
                  <textarea
                    rows={3}
                    value={editableCv.summary || ""}
                    onChange={(e) =>
                      setEditableCv({ ...editableCv, summary: e.target.value })
                    }
                    className="w-full rounded-xl bg-teal-50/20 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none px-3 py-2 text-sm text-slate-800"
                  />
                </div>

                {(editableCv.experiences || []).map((exp, ei) => (
                  <div
                    key={`${exp.company}-${ei}`}
                    className="bg-teal-50/30 border border-teal-100 rounded-xl p-3.5 space-y-2"
                  >
                    <div className="flex flex-wrap justify-between gap-2 text-sm font-semibold text-slate-900">
                      <span>
                        {exp.role} —{" "}
                        <span className="text-teal-700">{exp.company}</span>
                      </span>
                      <span className="text-xs text-slate-500">{exp.period}</span>
                    </div>
                    {(exp.highlights || []).map((h, hi) => (
                      <input
                        key={hi}
                        value={h}
                        onChange={(e) =>
                          updateExpHighlight(ei, hi, e.target.value)
                        }
                        className="w-full rounded-lg bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-2.5 py-1.5 text-xs text-slate-800"
                      />
                    ))}
                  </div>
                ))}

                {(editableCv.projects || []).map((proj, pi) => (
                  <div
                    key={`${proj.name}-${pi}`}
                    className="bg-teal-50/30 border border-teal-100 rounded-xl p-3.5 space-y-2"
                  >
                    <div className="flex flex-wrap justify-between gap-2 text-sm font-semibold text-slate-900">
                      <span>{proj.name}</span>
                      <span className="text-xs text-teal-700">
                        {(proj.tech_stack || []).join(", ")}
                      </span>
                    </div>
                    {(proj.highlights || []).map((h, hi) => (
                      <input
                        key={hi}
                        value={h}
                        onChange={(e) =>
                          updateProjHighlight(pi, hi, e.target.value)
                        }
                        className="w-full rounded-lg bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-2.5 py-1.5 text-xs text-slate-800"
                      />
                    ))}
                  </div>
                ))}
              </div>

              <div className="bg-white border border-teal-100 rounded-2xl p-5 shadow-xs space-y-3">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setMailLang("tr")}
                      className={`px-3 py-1.5 rounded-xl text-xs font-semibold cursor-pointer ${
                        mailLang === "tr"
                          ? "bg-teal-600 text-white"
                          : "bg-teal-50 text-teal-900 hover:bg-teal-100"
                      }`}
                    >
                      Türkçe Mail Taslağı
                    </button>
                    <button
                      type="button"
                      onClick={() => setMailLang("en")}
                      className={`px-3 py-1.5 rounded-xl text-xs font-semibold cursor-pointer ${
                        mailLang === "en"
                          ? "bg-teal-600 text-white"
                          : "bg-teal-50 text-teal-900 hover:bg-teal-100"
                      }`}
                    >
                      English Mail Draft
                    </button>
                  </div>
                  <button
                    type="button"
                    onClick={handleCopyMail}
                    className="px-3 py-1.5 rounded-xl text-xs font-medium bg-white hover:bg-teal-50 border border-teal-200 text-teal-800 cursor-pointer"
                  >
                    {copied ? "Kopyalandı" : "Maili Kopyala"}
                  </button>
                </div>
                <pre className="whitespace-pre-wrap font-sans text-sm text-slate-800 bg-teal-50/25 border border-teal-100 rounded-xl p-4 leading-relaxed">
                  {activeMail}
                </pre>
              </div>

              {result.optimization_notes?.length > 0 && (
                <div className="bg-white border border-teal-100 rounded-2xl p-5 shadow-xs">
                  <h3 className="text-sm font-semibold text-slate-900 mb-2">
                    CV İçin Kişiye Özel Öneriler
                  </h3>
                  <ul className="space-y-1.5 text-sm text-slate-600 list-disc list-inside">
                    {result.optimization_notes.map((note, idx) => (
                      <li key={idx}>{note}</li>
                    ))}
                  </ul>
                </div>
              )}
            </>
          )}
        </section>

        <div className="lg:col-span-12 bg-white border border-teal-100 rounded-2xl p-5 shadow-xs space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-teal-50 pb-3">
            <div>
              <h2 className="text-base font-bold text-slate-900">Kariyer Havuzu (Career Bank)</h2>
              <p className="text-xs text-slate-500">
                Proje ve deneyim kayıtları ekleyerek /api/tailor akışına doğrulanmış bağlam sağla
              </p>
            </div>
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-teal-50 text-teal-800 border border-teal-200">
              {bankLoading ? "Yükleniyor..." : `${bankEntries.length} Kayıt`}
            </span>
          </div>

          <form onSubmit={handleAddBankEntry} className="grid grid-cols-1 md:grid-cols-4 gap-3">
            <input
              type="text"
              value={bankTitle}
              onChange={(e) => setBankTitle(e.target.value)}
              placeholder="Başlık (Örn: NexCV RAG Pipeline)"
              className="md:col-span-2 rounded-xl bg-teal-50/25 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            />
            <select
              value={bankType}
              onChange={(e) => setBankType(e.target.value)}
              className="rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            >
              <option value="project">Proje (project)</option>
              <option value="experience">Deneyim (experience)</option>
            </select>
            <input
              type="text"
              value={bankPeriod}
              onChange={(e) => setBankPeriod(e.target.value)}
              placeholder="Dönem (Örn: 2026)"
              className="rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            />
            <input
              type="text"
              value={bankRole}
              onChange={(e) => setBankRole(e.target.value)}
              placeholder="Rol / Bağlam (Örn: Backend / AI)"
              className="rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            />
            <input
              type="text"
              value={bankSkills}
              onChange={(e) => setBankSkills(e.target.value)}
              placeholder="Beceriler (virgülle: FastAPI, Python, React)"
              className="md:col-span-3 rounded-xl bg-white border border-slate-200 focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            />
            <textarea
              rows={2}
              value={bankSummary}
              onChange={(e) => setBankSummary(e.target.value)}
              placeholder="Kısa özet (ne yapıldı, hangi problem çözüldü?)"
              className="md:col-span-2 rounded-xl bg-teal-50/25 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            />
            <textarea
              rows={2}
              value={bankHighlights}
              onChange={(e) => setBankHighlights(e.target.value)}
              placeholder="Öne çıkan maddeler (her satıra bir madde)"
              className="md:col-span-2 rounded-xl bg-teal-50/25 border border-slate-200 focus:bg-white focus:border-teal-500 focus:outline-none px-3 py-2 text-xs text-slate-800"
            />
            <div className="md:col-span-4 flex flex-wrap items-center justify-between gap-2">
              <span className="text-xs text-teal-800">{bankMessage}</span>
              <button
                type="submit"
                disabled={bankSaving}
                className="px-4 py-2 rounded-xl bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-xs font-semibold text-white cursor-pointer"
              >
                {bankSaving ? "Ekleniyor..." : "Havuza Kayıt Ekle"}
              </button>
            </div>
          </form>

          {bankEntries.length > 0 && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
              {bankEntries.map((item) => (
                <div
                  key={item.id}
                  className="rounded-xl bg-teal-50/30 border border-teal-100 p-3 space-y-1"
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-bold text-slate-900">{item.title}</span>
                    <span className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-white border border-teal-200 text-teal-700">
                      {item.entry_type}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600">{item.summary}</p>
                  {(item.skills || []).length > 0 && (
                    <p className="text-[11px] text-teal-800 font-medium">
                      {item.skills.join(" · ")}
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}