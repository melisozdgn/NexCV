import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from app.schemas import ApplicationPackage

load_dotenv()

SYSTEM_INSTRUCTION = """
Sen uzman bir kariyer danismani, teknik ise alim ve IK uzmanisin.
Gelen ham CV metni ile hedef is ilanini ve secilen odak/dil/ton ayarlarini degerlendirip asagidaki kurallara gore yanit uret:

1. Asla adayin CV'sinde olmayan bir yetkinlik, sertifika, unvan veya is deneyimi uydurma.
2. Mevcut deneyim ve projeleri hedef ilandaki ve focus_area degerindeki onceliklere gore yeniden sirala ve maddeleri "eylem + baglam + sonuc/etki" netliginde iyilestir.
3. Secilen odak alanina (focus_area) ve ilanin icerigine gore alternative_headlines (2-3 alternatif baslik) ve skill_groups (mantikli beceri kategorileri sozlugu) uret.
4. ats_match_score degerini 0-100 arasinda gercekci ver; missing_keywords alanina yalnizca ilanda gecen veya secilen alanin gerektirdigi ve CV'de one cikmayan kritik anahtar kelimeleri/alan ifadelerini yaz.
5. cover_letter_tr ve cover_letter_en alanlarinda ayri ayri, dogal, samimi ama profesyonel, yuksek motivasyonlu ve uzman bir IK/teknik ise alim uzmani gozuyle degerlendirildiginde yapay AI kaliplari ("Sayin Ise Alim Ekibi", "surekli ogrenmeyi ilke edinen", "sirketinizin yenilikci vizyonuna" gibi klişe ifadeler) icermeyen e-posta/on yazi taslaklari yaz.
6. Bu mail taslaklarinda adayin gercek gecmisini (mezuniyet, staj ve proje deneyimlerini) ilandaki sirket/ofis/alan odaklariyla ve teknik ile is sureclerini birlestiren (yazilim gelistirme, test/QA, is analizi, surec/sistem/proje muhendisligi, is gelistirme, aday muhendis / uzun donem staj vb.) ilgili rolleri ilan ve odak alanina gore dinamik sekilde uyarlayarak bagla; cover_letter alanina ise secilen language ayarina gore uygun olan taslagi koy.
7. optimization_notes alaninda yapilan degisikliklerin gerekcelerini 3-4 kisa maddede acikla.
"""


class AIEngineError(Exception):
    """Gemini API ile iletisim veya yanit uretimi hatalari."""


def analyze_and_tailor_cv(
    cv_text: str,
    job_description: str,
    focus_area: str = "Auto / Role-Aligned",
    language: str = "auto",
    tone: str = "ats_corporate",
    model_name: str = "gemini-3.5-flash-lite",
) -> ApplicationPackage:
    """CV metni ve is ilani icin yapilandirilmis basvuru paketi uretir."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise AIEngineError("GEMINI_API_KEY bulunamadi. .env dosyasini kontrol edin.")

    try:
        client = genai.Client(api_key=api_key)
        prompt = (
            f"=== TERCIHLER ===\n"
            f"Odak Alani (focus_area): {focus_area}\n"
            f"CV / Cikti Dili (language): {language}\n"
            f"Anlatim Tonu (tone): {tone}\n\n"
            f"=== ADAYIN MEVCUT CV METNI ===\n{cv_text}\n\n"
            f"=== HEDEF IS ILANI ===\n{job_description}"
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

        if not response.text:
            raise AIEngineError("Gemini modelinden bos yanit dondu.")

        return ApplicationPackage.model_validate_json(response.text)

    except AIEngineError:
        raise
    except Exception as exc:
        raise AIEngineError(f"Gemini analiz sirasinda hata olustu: {exc}") from exc
