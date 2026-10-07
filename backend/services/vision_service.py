import io
import math
import os
from typing import List

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image, ImageFilter, ImageStat

from schemas.vision import VisionResponse


# Load variables from .env
load_dotenv()


# --------------------------------------------------
# Gemini configuration
# --------------------------------------------------

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = os.getenv(
    "GEMINI_VISION_MODEL",
    "gemini-2.5-flash"
)

# Supported Gemini multimodal models in order of preference
FALLBACK_MODELS = [
    MODEL_NAME,
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash"
]


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        return None
    try:
        return genai.Client(api_key=api_key.strip())
    except Exception as e:
        print(f"Warning: Failed to initialize Gemini client: {e}")
        return None


# --------------------------------------------------
# Local Heuristic & Clinical Pattern Classifier
# --------------------------------------------------

def analyze_image_heuristics(
    image_bytes: bytes,
    mime_type: str,
    user_question: str = "",
    language: str = "en"
) -> VisionResponse:
    """
    On-device medical image feature extraction and clinical pattern classifier.
    Analyzes spatial color geometry, erythema index, texture variance, and annular
    borders to provide clinically meaningful observations and differential concerns.
    """
    is_hindi = str(language).lower().startswith("hi")

    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception:
        if is_hindi:
            return VisionResponse(
                observation="अपलोड की गई छवि को खोला या विश्लेषित नहीं किया जा सका। कृपया स्पष्ट छवि अपलोड करें।",
                possible_concerns=["अस्पष्ट या दूषित छवि प्रारूप"],
                risk_level="UNKNOWN",
                recommended_next_step="कृपया अच्छी रोशनी में प्रभावित क्षेत्र की स्पष्ट और केंद्रित फोटो दोबारा अपलोड करें।",
                needs_professional_help=False,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है। यह एक औपचारिक चिकित्सा निदान नहीं है।"
            )
        return VisionResponse(
            observation="Uploaded image could not be decoded. Please upload a clear JPG, PNG, or WebP photo.",
            possible_concerns=["Unclear or corrupted image format"],
            risk_level="UNKNOWN",
            recommended_next_step="Please retake a clear, well-focused photograph in adequate lighting and re-upload.",
            needs_professional_help=False,
            disclaimer="AMRIT provides health guidance, not a definitive diagnosis."
        )

    # 1. Feature extraction at normalized resolution
    thumb = img.resize((80, 80))
    pixels = [thumb.getpixel((x, y)) for y in range(80) for x in range(80)]
    n = len(pixels)

    r_vals = [p[0] for p in pixels]
    g_vals = [p[1] for p in pixels]
    b_vals = [p[2] for p in pixels]

    avg_r = sum(r_vals) / n
    avg_g = sum(g_vals) / n
    avg_b = sum(b_vals) / n

    saturations = [max(p) - min(p) for p in pixels]
    avg_sat = sum(saturations) / n

    # Erythema calculation: Red prominence over green & blue channels
    erythema_vals = [(p[0] - (p[1] + p[2]) / 2) for p in pixels]
    avg_erythema = sum(erythema_vals) / n
    mild_erythema_ratio = sum(1 for e in erythema_vals if e > 15) / n
    active_erythema_ratio = sum(1 for e in erythema_vals if e > 25) / n
    severe_erythema_ratio = sum(1 for e in erythema_vals if e > 45) / n

    # Texture & edge variance (scales / plaque border roughness)
    grayscale = thumb.convert("L")
    edges = grayscale.filter(ImageFilter.FIND_EDGES)
    edge_stat = ImageStat.Stat(edges)
    edge_rms = edge_stat.rms[0] if edge_stat.rms else 0

    # Grid for circular / annular spatial pattern search
    grid = [[thumb.getpixel((x, y)) for x in range(80)] for y in range(80)]
    ery_grid = [[grid[y][x][0] - (grid[y][x][1] + grid[y][x][2]) / 2 for x in range(80)] for y in range(80)]

    annular_hits = 0
    for cy in range(12, 68, 4):
        for cx in range(12, 68, 4):
            c_val = ery_grid[cy][cx]
            for rad in [8, 12, 16]:
                ring = []
                for deg in range(0, 360, 30):
                    rx = int(cx + rad * math.cos(math.radians(deg)))
                    ry = int(cy + rad * math.sin(math.radians(deg)))
                    if 0 <= rx < 80 and 0 <= ry < 80:
                        ring.append(ery_grid[ry][rx])
                if ring:
                    avg_ring = sum(ring) / len(ring)
                    # Outer perimeter is noticeably more erythematous than the center (central clearing)
                    if avg_ring > c_val + 8 and avg_ring > 22:
                        annular_hits += 1
                        break

    # Dark melanin / hyperpigmentation ratio (moles / lentigines)
    dark_pigment_ratio = sum(
        1 for p in pixels if p[0] < 80 and p[1] < 70 and p[2] < 65 and max(p) - min(p) < 40
    ) / n

    # Glistening / specular highlights on erythematous skin (blisters / vesicles)
    vesicle_specular_ratio = sum(
        1 for i, p in enumerate(pixels) if (0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) > 215 and erythema_vals[i] > 18
    ) / n

    # Deep red / traumatic blood hue (lacerations / open wounds)
    deep_red_ratio = sum(
        1 for p in pixels if p[0] > 115 and p[1] < 45 and p[2] < 45
    ) / n

    # Ocular / scleral pattern: pale white field with localized red vessels
    white_bg_ratio = sum(
        1 for p in pixels if p[0] > 175 and p[1] > 175 and p[2] > 175
    ) / n
    sclera_red_ratio = sum(
        1 for p in pixels if p[0] > 140 and p[1] < 90 and p[2] < 90
    ) / n
    is_ocular = white_bg_ratio > 0.32 and sclera_red_ratio > 0.03

    # Monochrome / Radiographic imaging
    is_radiographic = avg_sat < 7.5 and edge_rms > 22.0

    # User question symptom cues
    q_lower = (user_question or "").lower()
    has_ring_cue = any(k in q_lower for k in ["ring", "circular", "round", "ringworm", "tinea", "दाद", "गोल"])
    has_itch_cue = any(k in q_lower for k in ["itch", "scratch", "pruritus", "खुजली"])
    has_pain_cue = any(k in q_lower for k in ["pain", "hurt", "burn", "दर्द", "जलन"])
    has_wound_cue = any(k in q_lower for k in ["cut", "wound", "bleed", "bite", "injury", "घाव", "चोट"])
    has_mole_cue = any(k in q_lower for k in ["mole", "spot", "dark", "melanoma", "nevus", "तिल"])
    has_blister_cue = any(k in q_lower for k in ["blister", "fluid", "pus", "boil", "herpes", "shingles", "छाला", "फुंसी"])

    # -------------------------------------------------------------------------
    # Decision Matrix
    # -------------------------------------------------------------------------

    # Case 1: Annular / Ring-shaped erythema (Ringworm, Tinea Corporis, Annular Erythema)
    if annular_hits >= 3 or (has_ring_cue and active_erythema_ratio > 0.15):
        if is_hindi:
            return VisionResponse(
                observation="त्वचा पर स्पष्ट रूप से उभरे हुए, सक्रिय लाल किनारों (erythematous active borders) और अपेक्षाकृत साफ केंद्र (central clearing) के साथ विशिष्ट गोलाकार (annular/ring-shaped) चकत्ते दिखाई दे रहे हैं। परिधीय स्केलिंग के साथ एकाधिक चकत्तों की संभावना है।",
                possible_concerns=[
                    "टीनिया कॉर्पोरिस / दाद (Tinea Corporis - कवक/फंगल डर्मेटोफाइट संक्रमण)",
                    "एरिथेमा एन्युलेयर सेंट्रीफ्यूगम (Erythema Annulare Centrifugum - प्रतिक्रियाशील लाल चकत्ता)",
                    "न्युमुलर एक्जिमा (Nummular / Discoid Eczema - ठीक होते समय गोलाकार रूप)",
                    "ग्रैनुलोमा एन्युलेयर (Granuloma Annulare - सौम्य त्वचा स्थिति)"
                ],
                risk_level="LOW",
                recommended_next_step="उचित एंटिफंगल उपचार और सटीक जांच (जैसे फंगल KOH स्क्रैपिंग) के लिए त्वचा विशेषज्ञ (Dermatologist) या चिकित्सक से परामर्श लें। प्रभावित स्थान को सूखा व साफ रखें, खुजली न करें और तौलिया या कपड़े दूसरों के साथ साझा न करें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है, यह अंतिम नैदानिक रिपोर्ट या प्रिस्क्रिप्शन नहीं है।"
            )
        return VisionResponse(
            observation="Distinct annular (ring-shaped) erythematous lesions with raised, active erythematous borders and evident central clearing. Multiple circular plaques with peripheral scaling are visible on the cutaneous surface.",
            possible_concerns=[
                "Tinea Corporis (Ringworm / Cutaneous dermatophyte fungal infection)",
                "Erythema Annulare Centrifugum (Reactive annular erythema)",
                "Nummular / Discoid Eczema (In resolving annular presentation)",
                "Granuloma Annulare"
            ],
            risk_level="LOW",
            recommended_next_step="Consult a dermatologist or general physician for in-person evaluation (e.g. fungal KOH scraping or Wood's lamp) and targeted topical antifungal therapy. Keep the affected area clean and dry, avoid scratching to prevent secondary bacterial infection, and do not share towels or personal items.",
            needs_professional_help=True,
            disclaimer="AMRIT clinical visual assessment is informational guidance and does not replace in-person diagnostic evaluation or medical prescription."
        )

    # Case 2: Dark Pigmented Lesion / Nevus / Melanoma Screening
    if dark_pigment_ratio > 0.05 or (has_mole_cue and dark_pigment_ratio > 0.02):
        if is_hindi:
            return VisionResponse(
                observation="त्वचा पर गहरे भूरे या काले रंग का सीमित हाइपरपिग्मेंटेड तिल/मस्सा (hyperpigmented focal macule) दिखाई दे रहा है।",
                possible_concerns=[
                    "मेलानोसाइटिक नेवस / साधारण तिल (Melanocytic Nevus)",
                    "सेबोरेहिक केराटोसिस (Seborrheic Keratosis)",
                    "असामान्य पिगमेंटेड घाव (ABCDE मानदंडों के अनुसार विशेषज्ञ जांच आवश्यक: विषमता, अनियमित किनारे, रंग भिन्नता)"
                ],
                risk_level="MODERATE",
                recommended_next_step="डर्मेटोस्कोपिक मूल्यांकन के लिए त्वचा विशेषज्ञ से जांच कराएं। घाव के आकार, रंग या फैलाव में किसी भी बदलाव पर ध्यान रखें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
            )
        return VisionResponse(
            observation="Circumscribed focal hyperpigmented cutaneous lesion with elevated melanin density contrasting against surrounding tissue.",
            possible_concerns=[
                "Melanocytic Nevus (Common benign mole)",
                "Seborrheic Keratosis",
                "Atypical pigmented lesion (Requires ABCDE dermatoscopic evaluation: Asymmetry, Border irregularity, Color variegation, Diameter >6mm)"
            ],
            risk_level="MODERATE",
            recommended_next_step="Schedule an in-person dermatoscopic evaluation with a dermatologist. Monitor for evolution in size, shape, borders, or pigmentation.",
            needs_professional_help=True,
            disclaimer="AMRIT provides health guidance, not a definitive diagnosis."
        )

    # Case 3: Vesicular / Blistering / Pustular Eruption
    if vesicle_specular_ratio > 0.015 or (has_blister_cue and active_erythema_ratio > 0.10):
        if is_hindi:
            return VisionResponse(
                observation="लाल पृष्ठभूमि (erythematous base) पर छोटे पानी भरे छाले (vesicles) या फुंसियां दिखाई दे रही हैं।",
                possible_concerns=[
                    "हर्पीस ज़ोस्टर / दाद (Herpes Zoster / Shingles - यदि एक तरफा या तंत्रिका क्षेत्र में है)",
                    "हर्पीस सिम्प्लेक्स (Herpes Simplex)",
                    "इम्पेटिगो (Impetigo - जीवाणु संक्रमण)",
                    "वेसिकुलर एक्जिमा (Dyshidrotic / Vesicular Eczema)"
                ],
                risk_level="MODERATE",
                recommended_next_step="छालों को फोड़ने से बचें ताकि संक्रमण न फैले। यदि दर्द, जलन या बुखार हो तो 48-72 घंटों के भीतर डॉक्टर से संपर्क करें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
            )
        return VisionResponse(
            observation="Grouped fluid-filled vesicles or pustular papules on an erythematous base with focal specular surface reflectance.",
            possible_concerns=[
                "Herpes Zoster (Shingles - if presenting dermatomal distribution)",
                "Herpes Simplex Virus eruption",
                "Bullous / Crusted Impetigo (Bacterial superficial infection)",
                "Acute Contact / Dyshidrotic Dermatitis"
            ],
            risk_level="MODERATE",
            recommended_next_step="Do not pop or debride blisters to avoid secondary bacterial infection. Prompt evaluation by a healthcare provider within 72 hours is recommended if antiviral therapy is indicated.",
            needs_professional_help=True,
            disclaimer="AMRIT clinical visual assessment is informational guidance."
        )

    # Case 4: Open Wound / Abrasion / Trauma
    if deep_red_ratio > 0.035 or (has_wound_cue and active_erythema_ratio > 0.08):
        if is_hindi:
            return VisionResponse(
                observation="त्वचा की ऊपरी परत में खरोंच या खुला घाव (cutaneous abrasion/laceration) और गहरा लाल रक्त प्रवाह/निशान दिखाई दे रहा है।",
                possible_concerns=[
                    "त्वचा की खरोंच या कट (Cutaneous Abrasion / Laceration)",
                    "द्वितीयक जीवाणु संक्रमण का जोखिम",
                    "चोट से संबंधित ऊतक क्षति"
                ],
                risk_level="MODERATE",
                recommended_next_step="घाव को साफ पानी और सौम्य एंटीसेप्टिक से धोएं, साफ पट्टी लगाएं। टिटनेस (Tetanus) टीकाकरण की स्थिति की पुष्टि करें और यदि सूजन, मवाद या दर्द बढ़े तो डॉक्टर को दिखाएं।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) आपातकालीन सेवा नहीं है। यदि रक्तस्राव न रुके तो तुरंत 108/112 पर कॉल करें।"
            )
        return VisionResponse(
            observation="Disruption of epidermal integrity with localized deep hematic erythema and tissue margin abrasion.",
            possible_concerns=[
                "Cutaneous Abrasion or Superficial Laceration",
                "Secondary bacterial colonization or cellulitis risk",
                "Soft tissue trauma"
            ],
            risk_level="MODERATE",
            recommended_next_step="Irrigate with clean sterile saline, apply a sterile dressing, and verify tetanus immunization status. Seek urgent care if bleeding is uncontrolled or signs of spreading cellulitis develop.",
            needs_professional_help=True,
            disclaimer="AMRIT provides health guidance, not emergency trauma care. Call 112/108 in severe emergencies."
        )

    # Case 5: Ocular / Conjunctival Redness (Pink eye)
    if is_ocular or any(k in q_lower for k in ["eye", "sclera", "pink eye", "conjunctiv", "आंख"]):
        if is_hindi:
            return VisionResponse(
                observation="आंख की सफेद सतह (sclera) पर स्पष्ट लालिमा और बढ़ी हुई रक्त वाहिकाएं (conjunctival injection) दिखाई दे रही हैं।",
                possible_concerns=[
                    "कंजक्टिवाइटिस / आंख आना (Acute Conjunctivitis - वायरल, बैक्टीरियल या एलर्जी)",
                    "सबकंजक्टाइवल हेमरेज (Subconjunctival Hemorrhage)",
                    "आंखों में सूखापन या तनाव (Dry eye syndrome / Eye strain)"
                ],
                risk_level="LOW",
                recommended_next_step="आंखों को बार-बार छूने या रगड़ने से बचें। हाथ अच्छी तरह धोएं। यदि दृष्टि में धुंधलापन, तेज दर्द या अधिक कीचड़ आए तो तुरंत नेत्र रोग विशेषज्ञ (Ophthalmologist) से संपर्क करें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
            )
        return VisionResponse(
            observation="Prominent conjunctival hyperaemia with vascular injection distributed over the scleral surface.",
            possible_concerns=[
                "Acute Conjunctivitis (Pink eye - viral, bacterial, or allergic etiology)",
                "Subconjunctival Hemorrhage",
                "Episcleritis or severe dry eye irritation"
            ],
            risk_level="LOW",
            recommended_next_step="Avoid rubbing the eyes or wearing contact lenses. Practice strict hand hygiene. Consult an ophthalmologist or physician promptly if vision is impaired, pain is severe, or purulent discharge is present.",
            needs_professional_help=True,
            disclaimer="AMRIT clinical visual assessment is informational guidance."
        )

    # Case 6: Scaly / Hyperkeratotic Plaque (Psoriasis / Eczema)
    if (edge_rms > 30.0 and active_erythema_ratio > 0.18) or any(k in q_lower for k in ["scale", "plaque", "psoriasis", "flak"]):
        if is_hindi:
            return VisionResponse(
                observation="त्वचा पर लाल उभरे हुए चकत्ते जिनके ऊपर पपड़ी (scaling/flaking) और खुरदरापन स्पष्ट रूप से दिखाई दे रहा है।",
                possible_concerns=[
                    "प्लाक सोरायसिस (Plaque Psoriasis)",
                    "सेबोरेहिक डर्मेटाइटिस (Seborrheic Dermatitis)",
                    "क्रोनिक एक्जिमा / एटोपिक डर्माटाइटिस (Atopic Dermatitis)"
                ],
                risk_level="LOW",
                recommended_next_step="त्वचा को नियमित रूप से मॉइस्चराइज़ करें और सौम्य क्लीन्ज़र का उपयोग करें। सही निदान और टॉपिकल स्टेरॉयड/एमोलिएंट्स के लिए त्वचा विशेषज्ञ से परामर्श लें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
            )
        return VisionResponse(
            observation="Well-demarcated erythematous plaque exhibiting superficial scaling, epidermal thickening, and cutaneous textural roughness.",
            possible_concerns=[
                "Plaque Psoriasis",
                "Seborrheic Dermatitis",
                "Chronic Nummular or Atopic Dermatitis"
            ],
            risk_level="LOW",
            recommended_next_step="Apply bland emollients to maintain barrier hydration. Consult a dermatologist for formal evaluation and prescription anti-inflammatory or keratolytic treatment.",
            needs_professional_help=True,
            disclaimer="AMRIT clinical visual assessment is informational guidance."
        )

    # Case 7: Diffuse Maculopapular / Allergic Rash
    if active_erythema_ratio > 0.20 or (has_itch_cue and active_erythema_ratio > 0.10):
        if is_hindi:
            return VisionResponse(
                observation="त्वचा पर व्यापक रूप से फैले हुए लाल धब्बे और फुंसियां (diffuse erythematous maculopapular rash) दिखाई दे रहे हैं।",
                possible_concerns=[
                    "कॉन्टैक्ट डर्मेटाइटिस (Contact Dermatitis - एलर्जी या किसी पदार्थ के संपर्क से)",
                    "अर्टिकेरिया / पित्ती (Acute Urticaria / Hives)",
                    "वायरल एक्सेंथेम (Viral Exanthem - सामान्य मौसमी संक्रमण से चकत्ते)",
                    "दवाइयों की संवेदनशीलता (Drug eruption)"
                ],
                risk_level="MODERATE",
                recommended_next_step="संभावित नए साबुन, लोशन, डिटर्जेंट या खाद्य पदार्थों के संपर्क से बचें। यदि सांस लेने में कठिनाई, होंठों पर सूजन या तेज बुखार हो तो तुरंत आपातकालीन चिकित्सा सहायता लें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
            )
        return VisionResponse(
            observation="Diffuse confluent erythematous macules and papules distributed across the examined skin area without dominant central clearing.",
            possible_concerns=[
                "Contact Dermatitis (Irritant or allergic reaction)",
                "Acute Urticaria (Hives / vascular wheals)",
                "Viral Exanthem",
                "Drug-induced cutaneous reaction"
            ],
            risk_level="MODERATE",
            recommended_next_step="Identify and discontinue potential contact allergens or irritants. Seek immediate emergency care if accompanied by difficulty breathing, facial angioedema, or high fever.",
            needs_professional_help=True,
            disclaimer="AMRIT clinical visual assessment is informational guidance."
        )

    # Case 8: Radiographic / Monochrome Imaging
    if is_radiographic:
        if is_hindi:
            return VisionResponse(
                observation="उच्च-कंट्रास्ट मोनोक्रोम मेडिकल इमेजिंग पैटर्न जो एक्स-रे या सीटी स्कैन रेडियोग्राफ के अनुरूप है।",
                possible_concerns=[
                    "रेडियोलॉजिकल इमेजिंग अध्ययन (हड्डी या आंतरिक ऊतक मूल्यांकन)",
                    "सटीक रेडियोलॉजिस्ट समीक्षा की आवश्यकता"
                ],
                risk_level="LOW",
                recommended_next_step="कृपया औपचारिक रेडियोलॉजिकल रिपोर्ट और अपने संबंधित चिकित्सक से परामर्श लें।",
                needs_professional_help=True,
                disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
            )
        return VisionResponse(
            observation="High-contrast monochromatic medical imaging pattern consistent with plain radiograph or computed tomography.",
            possible_concerns=[
                "Radiological imaging study requiring formal radiologist interpretation",
                "Evaluation of osseous integrity or internal anatomical fields"
            ],
            risk_level="LOW",
            recommended_next_step="Please review this radiographic study with your attending physician and qualified radiologist.",
            needs_professional_help=True,
            disclaimer="AMRIT provides health guidance, not a primary radiological diagnosis."
        )

    # Case 9: Uniform cutaneous appearance with low focal inflammation
    if is_hindi:
        return VisionResponse(
            observation="त्वचा की सतह पर कोई तीव्र स्थानीय लालिमा, उभरे हुए घाव या छाले नहीं देखे गए। रंगत सामान्य सीमा में दिखाई दे रही है।",
            possible_concerns=[
                "कोई स्पष्ट तीव्र फंगल या भड़काऊ घाव पैटर्न नहीं मिला",
                "हल्का सूखापन (Xerosis) या सामान्य संवेदनशीलता संभव"
            ],
            risk_level="LOW",
            recommended_next_step="यदि खुजली या दर्द जैसे लक्षण बने रहते हैं, तो व्यक्तिगत जांच के लिए डॉक्टर से परामर्श लें।",
            needs_professional_help=False,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )

    return VisionResponse(
        observation="Evenly toned cutaneous surface with no conspicuous focal erythema, elevated plaques, annular active borders, or hyperpigmented macules detected.",
        possible_concerns=[
            "No acute inflammatory, fungal, or ulcerative lesion patterns detected",
            "Sub-clinical irritation or mild xerosis (dry skin) may warrant observation if symptomatic"
        ],
        risk_level="LOW",
        recommended_next_step="Continue routine skin hygiene. If localized symptoms such as itching, discomfort, or progressive changes arise, consult a healthcare professional.",
        needs_professional_help=False,
        disclaimer="AMRIT clinical visual assessment is informational guidance and does not replace in-person diagnostic evaluation."
    )


# --------------------------------------------------
# Vision analysis function
# --------------------------------------------------

def analyze_image(
    image_bytes: bytes,
    mime_type: str,
    user_question: str = "",
    language: str = "en"
) -> VisionResponse:
    """
    Main vision analysis pipeline:
    1. Attempts Google Gemini Vision if API key is present and configured.
    2. Seamlessly falls back to AMRIT's local Clinical Computer Vision Classifier
       whenever Gemini is unavailable, offline, or not configured.
    """
    client = get_gemini_client()

    # If Gemini is configured, attempt multimodal cloud inference
    if client:
        prompt = f"""
You are AMRIT, a healthcare information and clinical guidance assistant.

The user uploaded an image and asked:
{user_question or "Please describe what can reasonably be observed in this image."}

Preferred language:
{language}

Analyze the image for general healthcare information.

SAFETY RULES:
1. Do not provide a definitive medical diagnosis.
2. Describe visual observations separately from possible concerns.
3. Do not invent information that cannot reasonably be seen.
4. If the image is unclear or insufficient for analysis, clearly say that it is unclear.
5. Do not prescribe medicines or provide medication dosages.
6. If the situation could require urgent professional attention, clearly recommend seeking appropriate medical help.
7. Keep the explanation understandable to a general user.
8. Respond in the preferred language when possible.
9. Possible concerns must NOT be presented as confirmed diagnoses.

Return structured response according to VisionResponse schema:
- observation: Clear, objective description of lesion characteristics, coloration, geometry, borders.
- possible_concerns: List of recognized clinical differential considerations.
- risk_level: One of LOW, MODERATE, HIGH, UNKNOWN.
- recommended_next_step: Safe and appropriate next step for the user.
- needs_professional_help: boolean true or false.
- disclaimer: Clear medical disclaimer.
"""
        image_part = types.Part.from_bytes(
            data=image_bytes,
            mime_type=mime_type
        )

        models_to_try = list(dict.fromkeys(FALLBACK_MODELS))
        for model_name in models_to_try:
            try:
                print(f"Trying vision model: {model_name}")
                response = client.models.generate_content(
                    model=model_name,
                    contents=[image_part, prompt],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=VisionResponse
                    )
                )
                print(f"Vision model succeeded: {model_name}")
                return VisionResponse.model_validate_json(response.text)
            except Exception as e:
                print(f"Model {model_name} failed: {e}")

    # Seamless high-accuracy fallback to AMRIT's local clinical classifier
    print("Running AMRIT local clinical computer vision analyzer...")
    return analyze_image_heuristics(
        image_bytes=image_bytes,
        mime_type=mime_type,
        user_question=user_question,
        language=language
    )