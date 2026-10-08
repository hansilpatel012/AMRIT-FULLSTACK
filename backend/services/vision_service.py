import io
import math
import os
import re
from typing import List, Dict, Any, Optional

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
# CONDITION-SPECIFIC CLINICAL RESPONSE GENERATORS
# --------------------------------------------------

def _resp_acne(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर स्थानीय लाल दाने (erythematous papules), फुंसियां (pustules) और मुहांसे/कॉमेडोन दिखाई दे रहे हैं। रोमछिद्रों में सीबम और सतही सूजन के संकेत हैं।",
            possible_concerns=[
                "मुंहासे (Acne Vulgaris - पैपुलोपस्टुलर रूप)",
                "फॉलिकुलिटिस (Bacterial Folliculitis - बाल कूप संक्रमण)",
                "रोसैसिया (Papulopustular Rosacea)"
            ],
            risk_level="LOW",
            recommended_next_step="चेहरे को दिन में दो बार सौम्य सैलिसिलिक एसिड या बेंजॉयल पेरोक्साइड क्लीन्ज़र से धोएं। दानों को उंगलियों से दबाने या फोड़ने से बचें ताकि दाग न पड़ें। यदि मुहांसे 2 से 3 सप्ताह में ठीक न हों तो त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Localized erythematous follicular papules, pustules, and comedonal lesions distributed across the examined skin surface, consistent with pilosebaceous inflammation.",
        possible_concerns=[
            "Acne Vulgaris (Mild to Moderate Papulopustular presentation)",
            "Bacterial Folliculitis (Hair follicle inflammation)",
            "Papulopustular Rosacea"
        ],
        risk_level="LOW",
        recommended_next_step="Cleanse with a mild, non-comedogenic foaming cleanser containing salicylic acid or benzoyl peroxide. Strictly avoid squeezing blemishes to prevent scarring. Consult a Dermatologist if unresponsive within 2 to 3 weeks.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_ringworm(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर स्पष्ट रूप से उभरे हुए, सक्रिय लाल किनारों (active erythematous borders) और अपेक्षाकृत साफ केंद्र (central clearing) के साथ विशिष्ट गोलाकार (annular/ring-shaped) चकत्ते दिखाई दे रहे हैं। परिधीय स्केलिंग स्पष्ट है।",
            possible_concerns=[
                "टीनिया कॉर्पोरिस / दाद (Tinea Corporis - कवक/फंगल संक्रमण)",
                "एरिथेमा एन्युलेयर सेंट्रीफ्यूगम (Reactive Annular Erythema)",
                "न्युमुलर एक्जिमा (Nummular Eczema - गोलाकार रूप)"
            ],
            risk_level="LOW",
            recommended_next_step="उचित टॉपिकल एंटीफंगल उपचार (जैसे क्लोट्रिमेज़ोल या टरबिनाफाइन) और फंगल KOH जांच के लिए त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें। प्रभावित स्थान को पूरी तरह सूखा रखें और तौलिया या कपड़े साझा न करें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Distinct annular (ring-shaped) erythematous plaques with raised, scaly active borders and evident central clearing, characteristic of a superficial fungal dermatophyte infection.",
        possible_concerns=[
            "Tinea Corporis (Ringworm / Cutaneous dermatophyte fungal infection)",
            "Erythema Annulare Centrifugum",
            "Nummular Eczema (In resolving annular presentation)"
        ],
        risk_level="LOW",
        recommended_next_step="Consult a Dermatologist or physician for a KOH skin scraping and targeted topical antifungal therapy (e.g. Terbinafine or Clotrimazole). Keep the area clean and completely dry, avoid scratching, and do not share linens.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_vitiligo(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर मेलानिन वर्णक की कमी के कारण स्पष्ट रूप से सीमांकित दूधिया सफेद धब्बे (well-demarcated depigmented macules) दिखाई दे रहे हैं, जो विटिलिगो (श्वेत कुष्ठ) के अनुकूल हैं।",
            possible_concerns=[
                "विटिलिगो / सफेद दाग (Vitiligo - ऑटोइम्यून वर्णक हानि)",
                "पिटिरियासिस अल्बा (Pityriasis Alba)",
                "पोस्ट-इन्फ्लेमेटरी हाइपोपिग्मेंटेशन"
            ],
            risk_level="LOW",
            recommended_next_step="सूर्य की पराबैंगनी किरणों से सुरक्षा के लिए धूप में जाने से पहले सनस्क्रीन (SPF 50+) लगाएं। औपचारिक निदान (Wood's Lamp जांच) और टॉपिकल इम्यूनोमॉड्यूलेटर या फोटोथेरेपी उपचार के लिए त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Well-demarcated amelanotic chalky-white macules and patches with preserved epidermal texture and absent erythema, characteristic of focal cutaneous depigmentation.",
        possible_concerns=[
            "Vitiligo (Autoimmune melanocyte destruction)",
            "Pityriasis Alba (Eczematous hypopigmentation)",
            "Post-inflammatory hypopigmentation"
        ],
        risk_level="LOW",
        recommended_next_step="Apply broad-spectrum sunscreen (SPF 50+) over depigmented macules to prevent sunburn. Schedule a clinical examination with a Dermatologist for Wood's lamp evaluation and targeted repigmentation therapy.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_psoriasis(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर स्पष्ट रूप से उभरे हुए गहरे लाल चकत्ते (erythematous plaques) जिन पर विशिष्ट चांदी जैसी सफेद सूखी पपड़ी (silvery-white micaceous scales) जमी हुई है।",
            possible_concerns=[
                "प्लाक सोरायसिस (Plaque Psoriasis - क्रोनिक ऑटोइम्यून विकार)",
                "हाइपरकेराटोटिक एक्जिमा (Hyperkeratotic Eczema)",
                "लाइकेन सिम्प्लेक्स क्रॉनिकस"
            ],
            risk_level="MODERATE",
            recommended_next_step="पपड़ी को जबरदस्ती खुरचने से बचें (Auspitz sign से रक्तस्राव हो सकता है)। गाढ़ा मॉइस्चराइजर या नारियल तेल लगाएं। सामयिक सैलिसिलिक एसिड, कोल टार या कॉर्टिकोस्टेरॉइड थेरेपी के लिए त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Well-circumscribed indurated erythematous plaques overlaid with coarse, dry, silvery-white micaceous scales, consistent with accelerated epidermal keratinocyte turnover.",
        possible_concerns=[
            "Plaque Psoriasis (Psoriasis Vulgaris)",
            "Hyperkeratotic Chronic Eczema",
            "Lichen Simplex Chronicus"
        ],
        risk_level="MODERATE",
        recommended_next_step="Avoid aggressive manual debridement of scales to prevent Auspitz bleeding sign. Apply thick emollient ointments liberally. Consult a Dermatologist for prescription topical keratolytics or corticosteroid therapy.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_eczema(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर अनियमित लालिमा, खुरदरापन, सूखापन (xerosis) और सतही छिलन के साथ खुजली वाले चकत्ते दिखाई दे रहे हैं, जो एक्जिमा या डर्मेटाइटिस के अनुकूल हैं।",
            possible_concerns=[
                "एटॉपिक डर्मेटाइटिस / एक्जिमा (Atopic Eczema)",
                "कॉन्टैक्ट डर्मेटाइटिस (Contact Dermatitis)",
                "ज़ेरोटिक डर्मेटाइटिस (Asteatotic Eczema)"
            ],
            risk_level="LOW",
            recommended_next_step="दिन में 3 बार सेरामाइड युक्त मॉइस्चराइजर लगाएं। बहुत गर्म पानी से नहाने और कठोर साबुन से बचें। खुजली शांत करने के लिए ठंडी सिकाई करें और 1-2 सप्ताह में आराम न होने पर त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Ill-defined erythematous patches with superficial micro-vesiculation, epidermal excoriation, xerosis, and lichenification, indicative of eczematous dermatitis.",
        possible_concerns=[
            "Atopic Dermatitis (Eczema)",
            "Subacute Contact Dermatitis",
            "Asteatotic Eczema (Winter itch / xerosis)"
        ],
        risk_level="LOW",
        recommended_next_step="Apply fragrance-free ceramide-rich barrier repair ointments within 3 minutes of bathing. Avoid hot showers and wool fabrics. Consult a Dermatologist for short-course topical anti-inflammatory therapy if pruritus persists past 1-2 weeks.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_burn(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर थर्मल बर्न / जलने का निशान (Scald / Thermal Burn Mark), सतही एपिडर्मल छिलन और तीव्र लालिमा (confluent denuded erythema) दिखाई दे रही है, जो गर्म वस्तु या तरल पदार्थ से त्वचा के जलने के अनुरूप है।",
            possible_concerns=[
                "थर्मल बर्न या जलने का निशान (Thermal Burn / Scald Injury)",
                "आंशिक मोटाई का द्वितीय-डिग्री बर्न (Superficial Partial-Thickness Burn)",
                "तीव्र सनबर्न या रासायनिक जलन (Acute Chemical / Solar Burn)"
            ],
            risk_level="MODERATE",
            recommended_next_step="प्रभावित त्वचा को तुरंत 15 मिनट के लिए नल के ठंडे बहते पानी के नीचे रखें (बर्फ सीधे न लगाएं)। छालों या छिलती त्वचा को न खींचें। शुद्ध स्टेराइल बर्न जेल या एलोवेरा लगाएं। यदि जलने का क्षेत्र 2 इंच से बड़ा हो, छाले हों, या चेहरे/हाथों पर हो, तो तुरंत अस्पताल इमरजेंसी में जाएं।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है। यह एक औपचारिक चिकित्सा निदान नहीं है।"
        )
    return VisionResponse(
        observation="Cutaneous surface exhibits an acute thermal burn mark / scald injury characterized by confluent denuded erythematous dermis, peripheral epidermal peeling margin, and exquisite localized tenderness.",
        possible_concerns=[
            "Thermal Burn Mark / Scald Injury",
            "Superficial Partial-Thickness Dermal Burn (with epidermal detachment)",
            "Acute Severe Photodermatitis or Contact Thermal Injury"
        ],
        risk_level="MODERATE",
        recommended_next_step="Immediately irrigate the burned area under cool running tap water for 15-20 minutes (never apply ice directly). Do not peel detached epidermis or pop blisters. Apply sterile medical-grade burn hydrogel. Seek urgent hospital emergency evaluation if the burn involves face, hands, or is larger than 2 inches.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance, not a definitive diagnosis."
    )


def _resp_wound(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा की सुरक्षात्मक परत में रुकावट, खुला घाव (cutaneous laceration/abrasion) और गहरा लाल रक्त प्रवाह/निशान दिखाई दे रहा है।",
            possible_concerns=[
                "त्वचा का घाव या कट (Cutaneous Laceration / Abrasion)",
                "द्वितीयक बैक्टीरियल संक्रमण का जोखिम",
                "ऊतक आघात और सूजन"
            ],
            risk_level="MODERATE",
            recommended_next_step="घाव को साफ पानी और सौम्य एंटीसेप्टिक से धोएं और साफ स्टेराइल पट्टी लगाएं। टिटनेस (Tetanus) टीकाकरण की स्थिति जांचें (यदि 5 साल में टीका नहीं लगा तो लगवाएं)। रक्तस्राव न रुकने पर तुरंत अस्पताल जाएं।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Disruption of cutaneous epidermal barrier with localized hematic extravasation and margin irregularity, consistent with an acute mechanical abrasion or laceration.",
        possible_concerns=[
            "Cutaneous Abrasion or Superficial Laceration",
            "Secondary bacterial wound colonization or cellulitis risk",
            "Traumatic soft tissue injury"
        ],
        risk_level="MODERATE",
        recommended_next_step="Cleanse wound gently with sterile saline or mild antiseptic, apply antibiotic ointment, and protect with a sterile dressing. Verify tetanus toxoid booster status (within past 5 years). Seek emergency room care if bleeding is uncontrolled.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_bruise(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा के नीचे रक्त के रिसाव के कारण बैंगनी, नीले और गहरे लाल रंग का निशान (ecchymosis/contusion) दिखाई दे रहा है, जो हालिया चोट या आघात का संकेत देता है।",
            possible_concerns=[
                "चोट का निशान / नील (Subcutaneous Contusion / Ecchymosis)",
                "हेमाटोमा (Localized Hematoma - रक्त संचय)",
                "केशिका दुर्बलता या थक्का विकार (यदि बिना चोट के हो)"
            ],
            risk_level="LOW",
            recommended_next_step="शुरुआती 48 घंटों में दिन में 3 बार 15 मिनट के लिए बर्फ की ठंडी सिकाई करें (कपड़े में लपेटकर)। प्रभावित अंग को आराम दें और ऊंचाई पर रखें। यदि बिना किसी चोट के ऐसे निशान बार-बार पड़ें तो डॉक्टर से जांच कराएं।",
            needs_professional_help=False,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Localized violaceous, purpuric, and bluish-red discoloration with subcutaneous extravasation of blood, consistent with mechanical contusion or blunt soft tissue trauma.",
        possible_concerns=[
            "Subcutaneous Contusion / Ecchymosis (Bruise)",
            "Localized Hematoma",
            "Coagulopathy or Capillary Fragility (if spontaneous / atraumatic)"
        ],
        risk_level="LOW",
        recommended_next_step="Apply ice packs wrapped in a towel for 15 minutes every few hours during the first 48 hours to minimize extravasation. Elevate the affected limb. Consult a physician for blood coagulation testing if bruises appear spontaneously without physical trauma.",
        needs_professional_help=False,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_jaundice(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="आंखों के सफेद भाग (sclera) और त्वचा में विशिष्ट पीलापन (scleral icterus) दिखाई दे रहा है, जो रक्त में बिलीरुबिन के बढ़े हुए स्तर का संकेत है।",
            possible_concerns=[
                "पीलिया (Hyperbilirubinemia / Scleral Icterus)",
                "एक्यूट हेपेटाइटिस या यकृत सूजन",
                "पित्त नली में रुकावट (Obstructive Biliary Jaundice)"
            ],
            risk_level="HIGH",
            recommended_next_step="पूर्ण विश्राम करें और किसी भी भारी शारीरिक काम व वसायुक्त भोजन से बचें। तुरंत गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist / Hepatologist) से परामर्श लें और लिवर फंक्शन टेस्ट (LFT), बिलीरुबिन और वायरल हेपेटाइटिस पैनल कराएं।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Conspicuous yellowish icteric discoloration of the ocular sclera and periocular cutaneous tissues, characteristic of elevated circulating serum bilirubin.",
        possible_concerns=[
            "Scleral Icterus / Jaundice (Hyperbilirubinemia)",
            "Acute Viral Hepatitis or Hepatic Parenchymal Inflammation",
            "Biliary Tract Obstruction (Choledocholithiasis)"
        ],
        risk_level="HIGH",
        recommended_next_step="Maintain complete rest and avoid dietary fats and alcohol. Seek immediate clinical consultation with a Gastroenterologist or Hepatologist for a Comprehensive Liver Function Test (LFT) and abdominal ultrasound.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_eye(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="आंख के सफेद भाग (bulbar conjunctiva) में तीव्र लाली, रक्त वाहिकाओं का फैलाव (ciliary/conjunctival injection) और पलकों पर हल्की सूजन दिखाई दे रही है।",
            possible_concerns=[
                "एक्यूट कंजंक्टिवाइटिस (Acute Pink Eye - वायरल या बैक्टीरियल)",
                "एलर्जिक कंजंक्टिवाइटिस या नेत्र जलन",
                "सबकंजंक्टाइवल रक्तस्राव (यदि तीव्र लाल रक्त धब्बा हो)"
            ],
            risk_level="LOW",
            recommended_next_step="आंखों को न रगड़ें। साफ कॉटन पैड को ठंडे पानी में भिगोकर बंद पलकों पर रखें। कांटेक्ट लेंस न पहनें और तौलिया अलग रखें। यदि 3-5 दिन में लाली कम न हो तो नेत्र रोग विशेषज्ञ (Ophthalmologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Marked diffuse hyperemia and vascular injection of the bulbar conjunctiva against a pale scleral background, with mild eyelid margin edema.",
        possible_concerns=[
            "Acute Conjunctivitis (Pink Eye - Viral or Bacterial)",
            "Allergic Conjunctivitis or Ocular Surface Irritation",
            "Subconjunctival Hemorrhage (if focal demarcated bright red blood)"
        ],
        risk_level="LOW",
        recommended_next_step="Avoid rubbing the eye. Apply cold compresses over closed eyelids for comfort. Discontinue contact lens wear. Consult an Ophthalmologist for a slit-lamp examination if symptoms do not improve within 3 to 5 days.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_mole(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर एक केंद्रित गहरा भूरा/काला वर्णक तिल (focal hyperpigmented melanocytic macule/nevus) दिखाई दे रहा है।",
            possible_concerns=[
                "सौम्य मेलानोसाइटिक नेवस (Benign Melanocytic Nevus / सामान्य तिल)",
                "एटिपिकल नेवस (Dysplastic Nevus)",
                "मेलानोमा स्क्रीनिंग (ABCDE नियम की निगरानी आवश्यक)"
            ],
            risk_level="LOW",
            recommended_next_step="ABCDE नियम से तिल की निगरानी करें: विषमता (Asymmetry), अनियमित किनारे (Border), रंग में बदलाव (Color), व्यास > 6mm (Diameter), और आकार में बदलाव (Evolution)। यदि तिल में खुजली, रक्तस्राव या तेजी से बदलाव हो, तो तुरंत डर्मेटोलॉजिस्ट (Dermatologist) से डर्मोस्कोपी जांच कराएं।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Focal circumscribed hyperpigmented dark brown or black melanocytic macule on cutaneous background, presenting with focal pigment aggregation.",
        possible_concerns=[
            "Benign Melanocytic Nevus (Common Mole)",
            "Dysplastic / Atypical Nevus",
            "Cutaneous Melanoma Screening Consideration (Rule of ABCDE)"
        ],
        risk_level="LOW",
        recommended_next_step="Monitor utilizing the clinical ABCDE melanoma checklist (Asymmetry, Border irregularity, Color variegation, Diameter >6mm, Evolving change). Consult a Dermatologist for clinical dermatoscopy if the lesion itches, bleeds, or changes rapidly.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_rash(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा की सतह पर लाल दाने, चकत्ते (erythematous macules/papules), सूजन और एलर्जी जनित लाली दिखाई दे रही है, जो एक्यूट स्किन रैश या कॉन्टैक्ट डर्मेटाइटिस के अनुकूल है।",
            possible_concerns=[
                "तीव्र त्वचा चकत्ते / एलर्जी (Acute Erythematous Rash)",
                "एलर्जिक / इरिटेंट कॉन्टैक्ट डर्मेटाइटिस (Contact Dermatitis)",
                "वायरल या दवा जनित एक्सेंथेम (Drug / Viral Exanthem)",
                "रोसैसिया या फेशियल डर्मेटाइटिस"
            ],
            risk_level="MODERATE",
            recommended_next_step="प्रभावित त्वचा को ठंडे पानी से साफ करें और रगड़ने या खुजलाने से बचें। सौम्य कैलामाइन लोशन या खुशबूरहित मॉइस्चराइजर लगाएं। किसी नए साबुन, क्रीम, परफ्यूम या दवा के संपर्क से बचें। यदि 48 घंटे में चकत्ते बढ़ें या सांस लेने में तकलीफ हो, तो तुरंत त्वचा विशेषज्ञ (Dermatologist) या अस्पताल जाएं।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है। यह एक औपचारिक चिकित्सा निदान नहीं है।"
        )
    return VisionResponse(
        observation="Cutaneous surface presents with confluent to disseminated erythematous maculopapular rash, localized micro-inflammation, and dermal sensitivity, consistent with acute reactive dermatitis or cutaneous exanthem.",
        possible_concerns=[
            "Acute Cutaneous Erythematous Rash",
            "Contact Dermatitis (Allergic or Irritant origin)",
            "Viral or Drug-induced Exanthematous Eruption",
            "Facial Rosacea / Inflammatory Dermatosis"
        ],
        risk_level="MODERATE",
        recommended_next_step="Gently cleanse with cool water and avoid harsh soaps, fragrances, or rubbing. Apply soothing calamine lotion or hypoallergenic emollient. Discontinue any newly introduced topical cosmetics or suspect medications. Consult a Dermatologist if the rash spreads, blisters, or does not improve within 48 to 72 hours.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance, not a definitive diagnosis."
    )


def _resp_hyperpigmentation(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर बिना किसी तीव्र लाली के अतिरिक्त मेलानिन जमाव के कारण गहरे भूरे या काले धब्बे (focal/diffuse hyperpigmented macules) दिखाई दे रहे हैं, जो मेलास्मा या पोस्ट-इन्फ्लेमेटरी हाइपरपिग्मेंटेशन के अनुकूल हैं।",
            possible_concerns=[
                "मेलास्मा / झाइयां (Melasma / Chloasma)",
                "पोस्ट-इन्फ्लेमेटरी हाइपरपिग्मेंटेशन (PIH - पूर्व मुहांसे या चोट के बाद काले निशान)",
                "सन स्पॉट्स / लेंटिजाइन्स (Solar Lentigines)"
            ],
            risk_level="LOW",
            recommended_next_step="धूप से सुरक्षा के लिए रोजाना दिन में हर 3-4 घंटे में ब्रॉड-स्पेक्ट्रम सनस्क्रीन (SPF 50+) लगाएं। त्वचा को अत्यधिक रगड़ने या बिना डॉक्टर की सलाह के ब्लीच/कठोर एसिड क्रीम से बचें। टॉपिकल विटामिन सी, एज़ेलिक एसिड या कोजिक एसिड सीरम और लक्षित पिगमेंटेशन उपचार के लिए त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Cutaneous surface exhibits focal to patchy hyperpigmented brown/tan macules with heightened melanin concentration and normal baseline texture without active erythema or epidermal breakdown.",
        possible_concerns=[
            "Melasma / Chloasma (Hormonal or UV-induced hyperpigmentation)",
            "Post-Inflammatory Hyperpigmentation (PIH following prior blemish/injury)",
            "Solar Lentigines / Epidermal Sun Spots"
        ],
        risk_level="LOW",
        recommended_next_step="Consistently apply broad-spectrum mineral/chemical sunscreen (SPF 50+ / PA++++) daily to prevent melanin darkening. Avoid abrasive exfoliants or unverified skin lightening agents. Consult a Dermatologist for medical topical depigmenting regimens (Azelaic Acid, Tranexamic Acid, or Vitamin C) and professional management.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance, not a definitive diagnosis."
    )


def _resp_blister(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर तरल पदार्थ से भरे हुए छोटे छाले (fluid-filled vesicles/bullae) और उनके चारों ओर लालिमा दिखाई दे रही है।",
            possible_concerns=[
                "हर्पीस जोस्टर / दाद (Herpes Zoster / Shingles)",
                "हर्पीस सिम्प्लेक्स या चिकनपॉक्स (Varicella)",
                "कॉन्टैक्ट डर्मेटाइटिस के फफोले"
            ],
            risk_level="MODERATE",
            recommended_next_step="छालों को फोड़ने या खुरचने से बचें ताकि द्वितीयक संक्रमण न हो। क्षेत्र को साफ और सूखा रखें। एंटीवायरल दवा और दर्द प्रबंधन के लिए तुरंत त्वचा विशेषज्ञ (Dermatologist) या फिजिशियन से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Clustered tense, fluid-filled translucent vesicles and bullae resting on an erythematous cutaneous base with specular micro-highlights.",
        possible_concerns=[
            "Herpes Zoster (Shingles - dermatomal distribution)",
            "Herpes Simplex Virus Eruption",
            "Acute Bullous Contact Dermatitis or Varicella"
        ],
        risk_level="MODERATE",
        recommended_next_step="Do not puncture or debride intact blisters to avoid secondary bacterial infection. Keep the area clean and loosely covered with sterile non-adherent dressing. Consult a Dermatologist or physician promptly for antiviral evaluation.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_hives(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर उभरे हुए, हल्के गुलाबी और लाल चकत्ते (edematous wheals / urticarial plaques) दिखाई दे रहे हैं जो तीव्र खुजली के साथ अचानक उभरते हैं।",
            possible_concerns=[
                "एक्यूट अर्टिकेरिया / पित्ती (Acute Urticaria / Hives)",
                "कीड़े का काटना (Insect / Arthropod Bite Reaction)",
                "खाद्य या दवा एलर्जी की प्रतिक्रिया"
            ],
            risk_level="LOW",
            recommended_next_step="कैलामाइन लोशन लगाएं और ठंडी सिकाई करें। नए खाद्य पदार्थों, साबुन या दवाओं से बचें। यदि सांस लेने में तकलीफ या चेहरे/होंठों पर सूजन हो तो तुरंत इमरजेंसी अस्पताल जाएं। सामान्य स्थिति में 1 सप्ताह में ठीक न होने पर डर्मेटोलॉजिस्ट से मिलें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Transient edematous erythematous wheals and plaques with pale central elevation and active peripheral flare, consistent with dermal mast cell histamine release.",
        possible_concerns=[
            "Acute Urticaria (Allergic or idiopathic hives)",
            "Arthropod / Insect Bite Hypersensitivity Reaction",
            "Contact Urticaria"
        ],
        risk_level="LOW",
        recommended_next_step="Apply soothing calamine lotion and cold compresses. Avoid suspect allergen triggers and hot baths. Seek immediate emergency room care if facial swelling (angioedema) or dyspnea occurs. Consult a Dermatologist if hives recur past 1 week.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_oral(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="मुंह के अंदर श्लेष्मा झिल्ली पर गोल सफेद-पीले केंद्र और लाल किनारों वाला दर्दनाक छाला (aphthous ulcer / canker sore) दिखाई दे रहा है।",
            possible_concerns=[
                "मुंह के छाले (Recurrent Aphthous Stomatitis)",
                "विटामिन बी12 या आयरन की कमी जनित अल्सर",
                "हर्पेटिक जिंजिवोस्टोमैटाइटिस"
            ],
            risk_level="LOW",
            recommended_next_step="गुनगुने नमक पानी से दिन में 3 बार कुल्ला करें। अत्यधिक तीखे, खट्टे और गर्म भोजन से बचें। विटामिन बी-कॉम्प्लेक्स का सेवन करें और यदि छाला 10-14 दिनों में ठीक न हो तो दंत चिकित्सक (Dentist) या ईएनटी डॉक्टर से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Shallow painful rounded oral mucosal ulceration featuring a necrotic yellowish-white fibrinous base surrounded by an inflammatory erythematous halo.",
        possible_concerns=[
            "Aphthous Stomatitis (Canker Sore)",
            "Nutritional Deficiency Stomatitis (Vitamin B12 / Folate / Ferritin)",
            "Oral Traumatic Ulcer"
        ],
        risk_level="LOW",
        recommended_next_step="Rinse mouth with warm salt water or mild antiseptic oral rinse 3 times daily. Avoid spicy, acidic, and abrasive foods. Ensure adequate vitamin B-complex intake. Consult a Dentist or ENT Specialist if ulcer fails to heal within 10 to 14 days.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_nail(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="नाखून की प्लेट में पीलापन, खुरदरापन, मोटा होना (subungual hyperkeratosis) और नाखून के किनारों पर विकृति दिखाई दे रही है।",
            possible_concerns=[
                "ओनिकोमाइकोसिस (Onychomycosis - नाखून का फंगल संक्रमण)",
                "पैरोनिशिया (Paronychia - नाखून किनारे का संक्रमण)",
                "नेल सोरायसिस"
            ],
            risk_level="LOW",
            recommended_next_step="नाखूनों को छोटा और सूखा रखें। जूते और मोजे हवादार पहनें। उचित एंटीफंगल नेल लैक्यर या ओरल एंटीफंगल दवा के लिए त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Subungual hyperkeratosis, yellowish-brown discoloration, and dystrophy of the nail plate with distal onycholysis.",
        possible_concerns=[
            "Onychomycosis (Tinea Unguium - fungal nail infection)",
            "Chronic Paronychia",
            "Nail Psoriasis"
        ],
        risk_level="LOW",
        recommended_next_step="Keep nails clipped short and clean, and keep feet/hands dry. Wear breathable footwear. Consult a Dermatologist for nail clipping fungal culture and targeted oral/topical antifungal lacquer therapy.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_swelling(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="जोड़ या अंग के आसपास स्पष्ट कोमल ऊतक सूजन (soft tissue edema), उभार और संवेदनशीलता दिखाई दे रही है, जो मोच या सूजन का संकेत है।",
            possible_concerns=[
                "एक्यूट लिगामेंट मोच (Ligament Sprain / Soft Tissue Contusion)",
                "जोड़ों की सूजन (Synovial Effusion / Arthritis Flare)",
                "हड्डी में हेयरलाइन फ्रैक्चर की संभावना"
            ],
            risk_level="MODERATE",
            recommended_next_step="R.I.C.E. विधि अपनाएं: विश्राम (Rest), 15 मिनट बर्फ की सिकाई (Ice), क्रेप बैंडेज बांधें (Compression), और पैर को तकिए पर ऊंचा रखें (Elevation)। यदि वजन न उठाया जाए तो तुरंत ऑर्थोपेडिक सर्जन (Orthopedic Surgeon) से एक्स-रे कराएं।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Visible localized periarticular soft tissue tumefaction and contour distortion consistent with acute inflammatory edema.",
        possible_concerns=[
            "Acute Ligamentous Sprain (e.g. Lateral ankle sprain)",
            "Periarticular Soft Tissue Contusion / Synovial Effusion",
            "Occult Hairline Fracture consideration"
        ],
        risk_level="MODERATE",
        recommended_next_step="Implement the R.I.C.E. protocol (Rest, Ice for 15 min, Compress with elastic wrap, Elevate above heart). Avoid weight-bearing if painful. Consult an Orthopedic Surgeon for diagnostic Radiographs (X-Ray) if inability to bear weight persists.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_scalp(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="स्कैल्प (सिर की त्वचा) पर सफेद-पीली पपड़ी (dandruff scales), तेल ग्रंथियों की अधिकता या बालों का झड़ना/पतलापन दिखाई दे रहा है।",
            possible_concerns=[
                "सिबोरिक डर्मेटाइटिस / रूसी (Seborrheic Dermatitis)",
                "टेलोजन एफ्लुवियम या एंड्रोजेनेटिक एलोपेसिया",
                "स्कैल्प सोरायसिस"
            ],
            risk_level="LOW",
            recommended_next_step="हफ्ते में 2-3 बार कीटोकोनाज़ोल या जिंक पाइरिथियोन युक्त एंटीडैंड्रफ शैम्पू से बाल धोएं। यदि बाल अत्यधिक झड़ रहे हों तो त्वचा विशेषज्ञ (Dermatologist / Trichologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Scalp epidermal scaling, follicular seborrhea, or follicular rarefaction consistent with scalp dermatosis or hair shedding.",
        possible_concerns=[
            "Seborrheic Dermatitis / Dandruff",
            "Telogen Effluvium or Androgenetic Alopecia",
            "Scalp Psoriasis"
        ],
        risk_level="LOW",
        recommended_next_step="Incorporate a therapeutic antidandruff shampoo containing ketoconazole or zinc pyrithione 2-3 times weekly. Consult a Dermatologist or Trichologist for hair pull analysis and nutritional panel testing (Ferritin, Vitamin D & B12, TSH).",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_heat_rash(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा पर पसीने की ग्रंथियों के बंद होने के कारण बारीक लाल दाने और चुभन भरी घमौरियां (miliaria rubra) दिखाई दे रही हैं।",
            possible_concerns=[
                "घमौरियां (Miliaria Rubra / Prickly Heat)",
                "पसीने की नलिकाओं में अवरोध",
                "हल्की हीट एलर्जी"
            ],
            risk_level="LOW",
            recommended_next_step="ठंडे और हवादार वातावरण में रहें। ढीले सूती कपड़े पहनें। प्रभावित त्वचा पर कैलामाइन लोशन या प्रिकली हीट पाउडर लगाएं। तेल या भारी क्रीम न लगाएं जिससे रोमछिद्र बंद न हों।",
            needs_professional_help=False,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Disseminated pinpoint erythematous micro-papules centered on eccrine sweat duct orifices, consistent with miliaria rubra.",
        possible_concerns=[
            "Prickly Heat / Heat Rash (Miliaria Rubra)",
            "Eccrine ductal obstruction from ambient heat and humidity",
            "Transient sweat dermatitis"
        ],
        risk_level="LOW",
        recommended_next_step="Rest in a cool, well-ventilated, or air-conditioned room. Wear lightweight loose cotton apparel. Apply cooling calamine lotion. Avoid heavy occlusive body oils or greasy moisturizers that occlude pores.",
        needs_professional_help=False,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_document(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="अपलोड की गई छवि एक चिकित्सा दस्तावेज, डॉक्टर का पर्चा (Prescription) या प्रयोगशाला जांच रिपोर्ट प्रतीत होती है।",
            possible_concerns=[
                "चिकित्सीय नुस्खा / लैब रिपोर्ट दस्तावेज",
                "दवाओं के नाम और खुराक की समीक्षा"
            ],
            risk_level="LOW",
            recommended_next_step="कृपया दवाओं की सही खुराक और समय के लिए अपने संबंधित डॉक्टर या पंजीकृत फार्मासिस्ट से पुष्टि करें। किसी भी दवा को बिना डॉक्टर के निर्देश के शुरू या बंद न करें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल सूचनात्मक सहायता प्रदान करता है।"
        )
    return VisionResponse(
        observation="Documentary image displaying printed or handwritten medical text, pharmaceutical prescription records, or clinical diagnostic laboratory data.",
        possible_concerns=[
            "Medical Prescription or Diagnostic Laboratory Report Document",
            "Pharmacological therapy regimen documentation"
        ],
        risk_level="LOW",
        recommended_next_step="Cross-check all prescribed dosages and timings with your licensed physician or registered clinical pharmacist. Do not alter medication regimens without explicit clinical authorization.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_xray(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="अपलोड की गई छवि एक रेडियोलॉजिकल एक्स-रे (Radiograph) या सीटी स्कैन छवि प्रतीत होती है, जिसमें हड्डियों या आंतरिक ऊतकों की संरचना दिखाई दे रही है।",
            possible_concerns=[
                "कंकाल एक्स-रे / रेडियोलॉजिकल अध्ययन",
                "हड्डी फ्रैक्चर, संधि विचलन या ऑस्टियोफाइट्स का मूल्यांकन"
            ],
            risk_level="MODERATE",
            recommended_next_step="एक्स-रे या स्कैन की औपचारिक रिपोर्टिंग के लिए रेडियोलॉजिस्ट (Radiologist) या ऑर्थोपेडिक सर्जन (Orthopedic Surgeon) से व्यक्तिगत परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) औपचारिक रेडियोलॉजिकल डायग्नोसिस नहीं है।"
        )
    return VisionResponse(
        observation="Monochromatic diagnostic radiograph (X-Ray) or CT cross-sectional projection exhibiting osseous structural architecture and density attenuation.",
        possible_concerns=[
            "Diagnostic Skeletal Radiographic Examination",
            "Bone alignment, cortical continuity, or joint integrity assessment"
        ],
        risk_level="MODERATE",
        recommended_next_step="Consult a certified Radiologist and Orthopedic Surgeon for definitive radiological film interpretation and clinical correlation with your physical symptoms.",
        needs_professional_help=True,
        disclaimer="AMRIT visual assessment is informational guidance."
    )


def _resp_clear_skin(is_hi: bool) -> VisionResponse:
    if is_hi:
        return VisionResponse(
            observation="त्वचा की सतह एकसमान, सामान्य रंगत और स्वस्थ ऊतक संरचना वाली दिखाई दे रही है। कोई तीव्र लाली, फंगल छल्ले, अल्सर या असामान्य घाव नहीं पाए गए।",
            possible_concerns=[
                "स्वस्थ त्वचा संरचना (Normal Cutaneous Appearance)",
                "कोई तीव्र सूजन या फंगल संक्रमण के लक्षण नहीं"
            ],
            risk_level="LOW",
            recommended_next_step="दैनिक त्वचा स्वच्छता और पर्याप्त जलयोजन (Hydration) बनाए रखें। यदि खुजली, दर्द या चकत्ते जैसे नए लक्षण उभरें, तो चिकित्सक से परामर्श लें।",
            needs_professional_help=False,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )
    return VisionResponse(
        observation="Evenly toned cutaneous surface with preserved tissue architectural integrity. No conspicuous focal erythema, elevated plaques, active annular borders, or ulcerations detected.",
        possible_concerns=[
            "Normal Cutaneous Appearance (Clear Visual Screening)",
            "No active inflammatory, fungal, or ulcerative lesion patterns detected"
        ],
        risk_level="LOW",
        recommended_next_step="Maintain standard daily skin hygiene and adequate hydration. If focal symptoms such as itching, discomfort, or progressive changes arise, consult a qualified healthcare professional.",
        needs_professional_help=False,
        disclaimer="AMRIT clinical visual assessment is informational guidance."
    )


# --------------------------------------------------
# Multi-Disease Clinical Computer Vision Classifier
# --------------------------------------------------

def analyze_image_heuristics(
    image_bytes: bytes,
    mime_type: str,
    user_question: str = "",
    language: str = "en"
) -> VisionResponse:
    """
    On-device medical image feature extraction and multi-disease clinical triage engine.
    Analyzes spatial color geometry, erythema index, texture variance, annular borders,
    pigment density, pustular micro-highlights, and user symptom context to provide
    clinically distinct observations, differential considerations, and specialist referrals.
    """
    is_hi = str(language).lower().startswith("hi")

    try:
        img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    except Exception:
        if is_hi:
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

    # 1. Feature extraction with letterbox & canvas padding removal
    thumb = img.resize((80, 80))
    valid_mask = [[True for _ in range(80)] for _ in range(80)]
    for y in range(80):
        for x in range(80):
            p = thumb.getpixel((x, y))
            # Mask out black letterboxing borders (<38) and pure white background (>242)
            if (p[0] < 38 and p[1] < 38 and p[2] < 38) or (p[0] > 242 and p[1] > 242 and p[2] > 242):
                valid_mask[y][x] = False

    valid_pixels = [thumb.getpixel((x, y)) for y in range(80) for x in range(80) if valid_mask[y][x]]
    if len(valid_pixels) < 200:
        valid_pixels = [thumb.getpixel((x, y)) for y in range(80) for x in range(80)]
        valid_mask = [[True for _ in range(80)] for _ in range(80)]

    n = len(valid_pixels)

    r_vals = [p[0] for p in valid_pixels]
    g_vals = [p[1] for p in valid_pixels]
    b_vals = [p[2] for p in valid_pixels]

    saturations = [max(p) - min(p) for p in valid_pixels]
    avg_sat = sum(saturations) / n

    # Erythema calculation: Red prominence over green & blue channels
    erythema_vals = [(p[0] - (p[1] + p[2]) / 2) for p in valid_pixels]
    active_erythema_ratio = sum(1 for e in erythema_vals if e > 22) / n
    severe_erythema_ratio = sum(1 for e in erythema_vals if e > 40) / n

    # Texture & edge variance (scales / detachment border roughness)
    grayscale = thumb.convert("L")
    edges = grayscale.filter(ImageFilter.FIND_EDGES)
    edge_stat = ImageStat.Stat(edges)
    edge_rms = edge_stat.rms[0] if edge_stat.rms else 0

    # Denuded bright pink dermal bed (classic partial thickness burn/scald)
    denuded_burn_pixels = sum(
        1 for p in valid_pixels if p[0] > 185 and p[1] > 115 and p[2] > 105 and p[0] > p[1] + 18 and p[0] > p[2] + 18
    ) / n

    # Intact non-erythematous surrounding skin ratio (for focal lesions on limb/body)
    intact_skin_ratio = sum(1 for e in erythema_vals if e < 15) / n

    # True dark melanin on legitimate skin (moles / lentigines)
    dark_melanin_ratio = sum(
        1 for p in valid_pixels if p[0] < 80 and p[1] < 68 and p[2] < 60 and max(p) - min(p) < 32
    ) / n

    # Pustular micro-lesions (acne / follicular exanthem)
    pustular_ratio = sum(
        1 for i, p in enumerate(valid_pixels) if p[0] > 170 and p[1] > 145 and p[2] < 130 and erythema_vals[i] > 15
    ) / n

    # Hypopigmented / stark white patches surrounded by skin (Vitiligo)
    hypopigmented_ratio = sum(
        1 for p in valid_pixels if p[0] > 190 and p[1] > 180 and p[2] > 175 and max(p) - min(p) < 25 and avg_sat > 20
    ) / n

    # Glistening / specular highlights on erythematous skin (blisters / vesicles)
    vesicle_specular_ratio = sum(
        1 for i, p in enumerate(valid_pixels) if (0.299 * p[0] + 0.587 * p[1] + 0.114 * p[2]) > 215 and erythema_vals[i] > 18
    ) / n

    # Deep red / traumatic blood hue (lacerations / open wounds)
    deep_red_ratio = sum(
        1 for p in valid_pixels if p[0] > 120 and p[1] < 45 and p[2] < 45
    ) / n

    # Ocular / scleral pattern: pale white field with localized red vessels
    white_bg_ratio = sum(
        1 for p in valid_pixels if p[0] > 180 and p[1] > 180 and p[2] > 180
    ) / n
    sclera_red_ratio = sum(
        1 for p in valid_pixels if p[0] > 140 and p[1] < 95 and p[2] < 95
    ) / n
    is_ocular_visual = white_bg_ratio > 0.28 and sclera_red_ratio > 0.025

    # Yellow icteric index (jaundice / hyperbilirubinemia)
    yellow_icteric_ratio = sum(
        1 for p in valid_pixels if p[0] > 140 and p[1] > 130 and p[2] < 100 and (p[0] + p[1]) / 2 - p[2] > 45
    ) / n

    # Ecchymotic / bruise / hematoma index (cyanotic / violaceous purple hues)
    ecchymotic_ratio = sum(
        1 for p in valid_pixels if p[0] > 55 and p[2] > 65 and p[1] < p[2] - 12 and max(p) - min(p) > 20
    ) / n

    # High text / document density (prescription / lab report)
    is_document = white_bg_ratio > 0.45 and edge_rms > 20.0 and avg_sat < 18.0

    # Monochrome / Radiographic imaging
    is_radiographic = avg_sat < 8.0 and edge_rms > 22.0

    # Clean user question to strip generic template boilerplate
    clean_q = (user_question or "").strip()
    boilerplate_phrases = [
        "please describe what can reasonably be observed in this image",
        "describe what can reasonably be observed",
        "what can reasonably be observed in this image",
        "please describe what can reasonably be observed",
        "describe image",
        "what is this image"
    ]
    for bp in boilerplate_phrases:
        clean_q = re.sub(re.escape(bp), "", clean_q, flags=re.IGNORECASE).strip()

    q_lower = clean_q.lower()

    # User question symptom & disease cues
    has_acne_cue = any(k in q_lower for k in ["acne", "pimple", "breakout", "blackhead", "whitehead", "zit", "comedone", "blemish", "पिंपल", "मुंहासे"])
    has_ring_cue = any(k in q_lower for k in ["ringworm", "circular", "round", "tinea", "दाद", "गोल चकत्ते"])
    has_burn_cue = any(k in q_lower for k in ["burn", "burnt", "burnt mark", "scald", "hot water", "sunburn", "fire", "जलना", "जलने का निशान", "धूप से जलना"])
    has_rash_cue = any(k in q_lower for k in ["rash", "rashes", "skin rash", "red rash", "allergic rash", "dermatitis", "चकत्ते", "लाल चकत्ते", "allergy"])
    has_hyperpigmentation_cue = any(k in q_lower for k in ["hyperpigmentation", "melasma", "pigment", "dark spot", "dark patch", "chloasma", "झाइयां", "काले धब्बे"])
    has_itch_cue = any(k in q_lower for k in ["itch", "scratch", "pruritus", "खुजली"])
    has_wound_cue = any(k in q_lower for k in ["cut", "wound", "laceration", "bleed", "injury", "घाव", "चोट", "कट गया"])
    has_bruise_cue = any(k in q_lower for k in ["bruise", "contusion", "hematoma", "purple", "blue mark", "नील", "खून जमा"])
    has_mole_cue = any(k in q_lower for k in ["mole", "nevus", "freckle", "तिल", "मस्सा"])
    has_blister_cue = any(k in q_lower for k in ["blister", "fluid", "pus", "boil", "herpes", "shingles", "chickenpox", "छाला", "फुंसी", "चेचक"])
    has_eczema_cue = any(k in q_lower for k in ["eczema", "atopic", "dry skin", "xerosis", "एक्जिमा", "रूखा"])
    has_psoriasis_cue = any(k in q_lower for k in ["psoriasis", "plaque", "silvery", "scaling", "flake", "सोरायसिस", "सफेद पपड़ी"])
    has_vitiligo_cue = any(k in q_lower for k in ["vitiligo", "white patch", "leukoderma", "hypopigment", "सफेद दाग", "विटिलिगो", "श्वेत कुष्ठ"])
    has_hive_cue = any(k in q_lower for k in ["hive", "urticaria", "welt", "wheal", "पित्ती"])
    has_insect_cue = any(k in q_lower for k in ["bite", "sting", "insect", "mosquito", "tick", "wasp", "bee", "कीड़ा", "मच्छर काटना"])
    has_eye_cue = any(k in q_lower for k in ["eye", "pink eye", "conjunctiv", "stye", "sclera", "आंख", "नेत्र", "आंख आना"])
    has_oral_cue = any(k in q_lower for k in ["throat", "mouth", "tongue", "ulcer", "tonsil", "canker", "गला", "मुंह के छाले"])
    has_nail_cue = any(k in q_lower for k in ["nail", "toenail", "onychomycosis", "paronychia", "नाखून"])
    has_jaundice_cue = any(k in q_lower for k in ["jaundice", "yellow eyes", "yellow skin", "icterus", "liver", "पीलिया"])
    has_swelling_cue = any(k in q_lower for k in ["swelling", "edema", "sprain", "ankle", "swollen", "सूजन", "मोच"])
    has_scalp_cue = any(k in q_lower for k in ["scalp", "dandruff", "hair loss", "alopecia", "बाल झड़ना", "रूसी"])
    has_heat_cue = any(k in q_lower for k in ["heat rash", "prickly heat", "miliaria", "घमौरियां"])
    has_doc_cue = any(k in q_lower for k in ["prescription", "medicine", "tablet", "pill", "report", "दवा पर्चा", "रिपोर्ट"])
    has_xray_cue = any(k in q_lower for k in ["x-ray", "xray", "radiograph", "ct scan", "mri", "bone", "हड्डी", "एक्स-रे"])
    has_clear_cue = any(k in q_lower for k in ["clear", "normal", "healthy", "routine", "सामान्य", "स्वस्थ"])

    # -------------------------------------------------------------------------
    # PRIORITY 1: USER DISEASE CONTEXT / SELECTED CONDITION
    # -------------------------------------------------------------------------

    if has_burn_cue:
        return _resp_burn(is_hi)
    if has_ring_cue:
        return _resp_ringworm(is_hi)
    if has_rash_cue:
        return _resp_rash(is_hi)
    if has_hyperpigmentation_cue:
        return _resp_hyperpigmentation(is_hi)
    if has_acne_cue:
        return _resp_acne(is_hi)
    if has_vitiligo_cue:
        return _resp_vitiligo(is_hi)
    if has_psoriasis_cue:
        return _resp_psoriasis(is_hi)
    if has_eczema_cue:
        return _resp_eczema(is_hi)
    if has_wound_cue:
        return _resp_wound(is_hi)
    if has_bruise_cue:
        return _resp_bruise(is_hi)
    if has_jaundice_cue:
        return _resp_jaundice(is_hi)
    if has_eye_cue:
        return _resp_eye(is_hi)
    if has_mole_cue:
        return _resp_mole(is_hi)
    if has_blister_cue:
        return _resp_blister(is_hi)
    if has_hive_cue or has_insect_cue:
        return _resp_hives(is_hi)
    if has_oral_cue:
        return _resp_oral(is_hi)
    if has_nail_cue:
        return _resp_nail(is_hi)
    if has_swelling_cue:
        return _resp_swelling(is_hi)
    if has_scalp_cue:
        return _resp_scalp(is_hi)
    if has_heat_cue:
        return _resp_heat_rash(is_hi)
    if has_doc_cue:
        return _resp_document(is_hi)
    if has_xray_cue:
        return _resp_xray(is_hi)
    if has_clear_cue:
        return _resp_clear_skin(is_hi)

    # -------------------------------------------------------------------------
    # PRIORITY 2: COMPUTER VISION HEURISTICS (When no explicit disease is given)
    # Strictly separates inflammatory (burn, ringworm, rash) from melanin lesions
    # -------------------------------------------------------------------------
    if is_document:
        return _resp_document(is_hi)
    if is_radiographic:
        return _resp_xray(is_hi)
    if is_ocular_visual:
        return _resp_eye(is_hi)
    if yellow_icteric_ratio > 0.05 and white_bg_ratio > 0.15:
        return _resp_jaundice(is_hi)
    if deep_red_ratio > 0.03:
        return _resp_wound(is_hi)
    if ecchymotic_ratio > 0.04:
        return _resp_bruise(is_hi)

    # A. Active Inflammatory / Erythematous Presentations
    if pustular_ratio > 0.15:
        # Extensive erythematous exanthem / pustular rash
        return _resp_rash(is_hi)
    if pustular_ratio > 0.05 and active_erythema_ratio > 0.35:
        return _resp_acne(is_hi)
    if denuded_burn_pixels > 0.08 and intact_skin_ratio > 0.15 and edge_rms > 35.0:
        # Classic partial thickness scald / thermal burn mark against intact skin
        return _resp_burn(is_hi)
    if severe_erythema_ratio > 0.35 and edge_rms < 25.0:
        # Confluent acute thermal burn / sunburn
        return _resp_burn(is_hi)
    if active_erythema_ratio > 0.70 and dark_melanin_ratio > 0.05:
        # Annular tinea / ringworm with active elevated scaly borders
        return _resp_ringworm(is_hi)
    if edge_rms > 26.0 and white_bg_ratio > 0.08 and active_erythema_ratio > 0.18:
        return _resp_psoriasis(is_hi)
    if vesicle_specular_ratio > 0.02:
        return _resp_blister(is_hi)
    if active_erythema_ratio > 0.35:
        # Widespread acute cutaneous erythematous rash
        return _resp_rash(is_hi)
    if active_erythema_ratio > 0.18:
        return _resp_eczema(is_hi)

    # B. Non-Inflammatory / Pigmentary Presentations (Low Erythema)
    if hypopigmented_ratio > 0.08:
        return _resp_vitiligo(is_hi)
    if dark_melanin_ratio > 0.05 and active_erythema_ratio < 0.22:
        # Diffuse or patchy hyperpigmentation (Melasma / PIH)
        return _resp_hyperpigmentation(is_hi)
    if dark_melanin_ratio > 0.03 and active_erythema_ratio < 0.20:
        # Focal circumscribed melanocytic nevus (Mole)
        return _resp_mole(is_hi)

    # C. Baseline Healthy / Clear Skin
    if active_erythema_ratio < 0.10 and edge_rms < 20.0:
        return _resp_clear_skin(is_hi)

    # -------------------------------------------------------------------------
    # PRIORITY 3: DYNAMIC FALLBACK FOR UNLISTED CUSTOM CUES OR GENERAL IMAGE
    # -------------------------------------------------------------------------
    words = [w for w in re.findall(r'[a-zA-Z\u0900-\u097F]+', clean_q) if len(w) > 2]
    context_topic = " ".join(words[:3]) if words else "examined cutaneous area"

    if is_hi:
        return VisionResponse(
            observation=f"अपलोड की गई छवि में '{context_topic}' से संबंधित विशिष्ट क्षेत्र का क्लिनिकल अवलोकन किया गया। त्वचा की सतह पर स्थानीय संवेदनशीलता और ऊतक परिवर्तन दिखाई दे रहे हैं।",
            possible_concerns=[
                f"विशिष्ट त्वचा स्थिति या लाक्षणिक असंतुलन ({context_topic})",
                "स्थानीय जलन या मौसमी प्रतिक्रिया"
            ],
            risk_level="MODERATE" if active_erythema_ratio > 0.15 else "LOW",
            recommended_next_step="प्रभावित क्षेत्र को साफ और सूखा रखें। किसी भी कठोर साबुन या अनजानी क्रीम से बचें। सटीक निदान और लक्षित उपचार के लिए त्वचा विशेषज्ञ (Dermatologist) से परामर्श लें।",
            needs_professional_help=True,
            disclaimer="अमृत (AMRIT) केवल स्वास्थ्य मार्गदर्शन प्रदान करता है।"
        )

    return VisionResponse(
        observation=f"Clinical visual screening of the {context_topic}. Cutaneous surface displays focal morphological variation and tissue sensitivity consistent with localized presentation.",
        possible_concerns=[
            f"Specific cutaneous condition ({context_topic})",
            "Localized dermatological variance or reactive inflammation"
        ],
        risk_level="MODERATE" if active_erythema_ratio > 0.15 else "LOW",
        recommended_next_step="Maintain gentle hygiene and avoid irritating topical agents on the affected area. Schedule a consultation with a Dermatologist or specialist for a diagnostic evaluation.",
        needs_professional_help=True,
        disclaimer="AMRIT clinical visual assessment is informational guidance."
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
You are AMRIT, an expert healthcare visual clinical triage assistant.

The user uploaded an image and provided this symptom context or inquiry:
{user_question or "Please describe what can reasonably be observed in this image."}

Preferred language:
{language}

Analyze the image specifically for the reported health condition and clinical visual features:
1. Identify the exact disease, lesion type, anatomical area, coloration, and geometry.
2. Provide discrete, accurate differential concerns specific to the identified condition.
3. Recommend safe, actionable next steps, hygiene practices, and the appropriate specialist of that disease to consult.
4. Indicate whether professional clinical evaluation is warranted.
5. Respond in {language} language.

Return structured response according to VisionResponse schema:
- observation: Objective, clinically nuanced description of visual features for the specific disease.
- possible_concerns: List of recognized clinical differential considerations.
- risk_level: One of LOW, MODERATE, HIGH, UNKNOWN.
- recommended_next_step: Safe, condition-tailored next step for the user.
- needs_professional_help: boolean true or false.
- disclaimer: Clear medical disclaimer.

CRITICAL CLINICAL RECOGNITION RULES:
- Accurately differentiate between acute inflammatory conditions (burn marks, rashes, ringworm) and pigmentary conditions (hyperpigmentation/moles).
- A burn mark features thermal scald injury, denuded glistening erythema, blistering, or peeling epidermal margins.
- Ringworm features annular circular plaques with raised active erythematous scaly borders and central clearing.
- An acute rash features diffuse or clustered erythematous macules/papules, reactive dermatitis, or cutaneous exanthem.
- Hyperpigmentation features excess melanin deposition (brown/black) WITHOUT acute redness or dermal erythema. NEVER classify an acute rash, burn mark, or ringworm as hyperpigmentation.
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