import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
import json
from typing import Any
from app.schemas import ApplicationPackage

load_dotenv()

SYSTEM_INSTRUCTION = """
Sen deneyimli bir teknik işe alım uzmanı ve İK uzmanısın.
Adayın ham CV metni ile hedef iş ilanını ve seçilen odak/dil/ton ayarlarını değerlendirip aşağıdaki kurallara göre yanıt üret:

1. Asla adayın CV'sinde olmayan bir yetkinlik, sertifika, unvan veya iş deneyimi uydurma.Asla AI klişe cümlelerini kullanma.
2. Mevcut deneyim ve projeleri hedef ilandaki ve focus_area değerindeki önceliklere göre yeniden sırala; maddeleri "eylem + bağlam + sonuç/etki" netliğinde iyileştir.
3. Seçilen odak alanına (focus_area) ve ilanın içeriğine göre alternative_headlines (2-3 alternatif başlık) ve skill_groups (mantıklı beceri kategorileri sözlüğü) üret.
4. ats_match_score değerini 0-100 arasında gerçekçi ver; missing_keywords alanına yalnızca ilanda geçen veya seçilen alanın gerektirdiği ve CV'de öne çıkmayan kritik anahtar kelimeleri/alan ifadelerini yaz.
5. cover_letter_tr ve cover_letter_en alanlarında ayrı ayrı, doğal, samimi ama profesyonel,  motivasyonlu ve asla yapay AI klişeleri içermeyen başvuru e-postası/ön yazı taslakları yaz. Şu ifadeleri ve benzerlerini kesinlikle kullanma:
   - "Sayın İşe Alım Ekibi", "sürekli öğrenmeyi ilke edinen", "yeni nesil mimari projelere taşımaya hazırım", şirketinizin yenilikçi vizyonuna", "vizyonunu büyük bir ilgiyle inceledim", "vizyonunu büyük bir ilgiyle...", "temel taşlarını örmek","buluşturan yaklaşımını ","bu yapının mühendislik altyapısını birlikte inşa etmeyi amaçlıyorum." "doğrudan değer yaratabileceğime inanıyorum", "katkı sunmayı sabırsızlıkla bekliyorum", "katkı sunmak için sabırsızlanıyorum","değer katmayı amaçlııyorum.","harmanlayarak bu yapının altyapısına katkı sunmak için sabırsızlanıyorum.
"
   - "büyük bir ilgi duyuyorum", "büyük bir merak duyuyorum", "birebir örtüşmektedir", "vizyonu", "motivasyonumu ... taşımaya hazırım", "potansiyel katkıları detaylandırmak üzere", "hayata geçirdiğim ... mekanizmaları sayesinde", "hızla uyum sağlayacağıma inanıyorum", "katkı sunabileceğime inanıyorum", "katkı sunabileceğimi düşünüyorum"
   - Ağır, resmi, yapay veya ders kitabı/AI kokan kalıp cümleler yerine sade, doğal, ama profesyonel bir mühendislik dili kur.
6. Mail taslaklarını (cover_letter_tr ve cover_letter_en) her zaman 4 kısa, rahat okunan paragraf halinde yaz (\\n\\n ile ayır); tek blok uzun paragraf oluşturma:
   - 1. paragraf: "Merhaba," ile başla (İngilizce taslakta "Hello,"). Adayın mezuniyet bilgisini ve ilanda/metinde geçen firma/ekibe yönelik doğal, samimi ama profesyonel bir giriş yap (firma adı geçmiyorsa zorlama firma adı uydurma). Aynı cümle içinde "Yazılım Mühendisliği ... yazılım mühendisi" veya "Yazılım Mühendisliği ... mühendis" gibi kelime/kök tekrarı yapma.
   - 2. paragraf: Seçilen focus_area ve iş ilanıyla örtüşen projeleri anlat ardından staj ve geri kalan projeleri anlat,tüm staj ve proje deneyimlerini sade ve akıcı biçimde anlat; CV'de yer alan TÜM başlıca projeleri (örneğin SecPulse ve Smart Recycling Waste System) isimleriyle ve somut çıktılarıyla an, tek bir projede bırakma veya genel geçiştirme. İlgili staj deneyimlerine (örneğin ETC ve Interprobe) ve kullanılan araç/süreçlere doğal biçimde yer ver; yalnızca CV'de gerçekten yer alan bilgi, araç ve çıktıları kullan.Tüm bunları anlatırken AI klişelerini asla kullanma.
   - 3. paragraf: İlgili firmanın çalıştığı alanlara/projelere  duyulan gerçek ilgiyi, öğrenme  ve teknik ile iş süreçlerini birleştiren ilgili rolleri ilan ve odak alanlarını belirt ve "bu alanda ofisinizde deneyim kazanarak edineceğim deneyimlerin çok değerli olacağına inanıyorum."diyerek cümleyi bitir. ,asla klişe ai lafları kullanma sade bir dil kullan. Doğal ve asla klişe olmadan yaz.
   - 4. paragraf: Özgeçmişin ekte paylaşıldığını, " Uygun fırsatlar için görüşmeyi dilerim" de.; Türkçe metni "Saygılarımla," ile bitir (imza satırı öncesinde temiz satır kırılımı olsun).
   - cover_letter alanına ise seçilen language ayarına göre uygun olan taslağı koy.
7. Türkçe çıktılarda (cover_letter_tr ve Türkçe CV alanları) Türkçe karakterleri (ç, ğ, ı, İ, ö, ş, ü) doğru ve eksiksiz kullan; yabancı alfabelerden (Kiril vb.) harf sızdırma, akıcı ve dilbilgisi açısından sağlam Türkçe kur.
8. optimization_notes alanında yapılan değişikliklerin gerekçelerini 3-4 kısa maddede açıkla.
"""


class AIEngineError(Exception):
    """Gemini API ile iletişim veya yanıt üretimi hataları."""


def analyze_and_tailor_cv(
    cv_text: str,
    job_description: str,
    focus_area: str = "Auto / Role-Aligned",
    language: str = "auto",
    tone: str = "ats_corporate",
    model_name: str = "gemini-3.5-flash-lite",
    career_bank_entries: list[dict[str, Any]] | None = None,
) -> ApplicationPackage:
    """CV metni ve iş ilanı için yapılandırılmış başvuru paketi üretir."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise AIEngineError("GEMINI_API_KEY bulunamadı. .env dosyasını kontrol edin.")

    try:
        client = genai.Client(api_key=api_key)
        bank_block = (
            json.dumps(career_bank_entries, ensure_ascii=False, indent=2)
            if career_bank_entries
            else "[]"
        )
        prompt = (
            f"=== TERCİHLER ===\n"
            f"Odak Alanı (focus_area): {focus_area}\n"
            f"CV / Çıktı Dili (language): {language}\n"
            f"Anlatım Tonu (tone): {tone}\n\n"
            f"=== ADAYIN MEVCUT CV METNİ ===\n{cv_text}\n\n"
            f"=== CAREER BANK (RETRIEVED RELEVANT RECORDS) ===\n{bank_block}\n\n"
            f"=== HEDEF İŞ İLANI ===\n{job_description}"
        )

        response = client.models.generate_content(
            model=model_name,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                response_mime_type="application/json",
                response_schema=ApplicationPackage,
                temperature=0.35,
            ),
        )

        parsed = getattr(response, "parsed", None)
        if isinstance(parsed, ApplicationPackage):
            return parsed

        raw_text = (getattr(response, "text", None) or "").strip()
        if not raw_text:
            raise AIEngineError("Model boş yanıt döndürdü.")

        return ApplicationPackage.model_validate_json(raw_text)
    except AIEngineError:
        raise
    except Exception as exc:
        raise AIEngineError(f"AI analizi sırasında hata oluştu: {exc}") from exc