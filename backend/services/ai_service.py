import os
import json
import logging
import re
from typing import Dict, Any, List
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

logger = logging.getLogger(__name__)

API_KEY = os.getenv("GEMINI_API_KEY")

FALLBACK_MODELS = list(dict.fromkeys([
    os.getenv("GEMINI_VISION_MODEL", "gemini-2.5-flash"),
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
]))


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or not api_key.strip():
        return None
    try:
        return genai.Client(api_key=api_key.strip())
    except Exception as e:
        logger.warning("Failed to initialize Gemini client for AI chat: %s", type(e).__name__)
        return None


# ==============================================================================
# AMRIT CLINICAL KNOWLEDGE BASE & CONDITION-SPECIFIC TRIAGE ENGINE
# ==============================================================================

def get_clinical_knowledge_response(message: str, language: str = "en") -> dict:
    is_hi = str(language).lower().startswith("hi")
    m = message.lower().strip()

    # --------------------------------------------------------------------------
    # GROUP 0: GREETINGS & GENERAL HEALTH CONVERSATION (No False Diagnosis)
    # --------------------------------------------------------------------------
    is_greeting = any(m == g or m.startswith(g + " ") for g in [
        "hi", "hello", "hey", "namaste", "namaskar", "pranam", "good morning", "good evening", "good afternoon",
        "नमस्ते", "नमस्कार", "प्रणाम", "हेलो", "हाय"
    ]) or m in ["who are you", "what can you do", "help", "who is amrit", "what is amrit", "आप कौन हैं", "मदद"]

    if is_greeting:
        if is_hi:
            return {
                "summary": "नमस्ते! मैं AMRIT (अमृत) हूँ — आपका AI स्वास्थ्य और नैदानिक मार्गदर्शन सहायक।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "सामान्य स्वास्थ्य परामर्श (General Health Guidance)", "confidence": 1.0}
                ],
                "possible_concerns": [
                    "लक्षणों की प्रारंभिक नैदानिक समीक्षा",
                    "स्वस्थ जीवनशैली और प्राथमिक उपचार मार्गदर्शन"
                ],
                "self_care": [
                    "आप किसी भी बीमारी या लक्षण (जैसे बुखार, सिरदर्द, पेट दर्द, खांसी आदि) के बारे में पूछ सकते हैं।",
                    "आवाज़ के ज़रिए बात करने के लिए ऊपर दिए गए 'माइक' (Microphone) बटन का उपयोग करें।",
                    "त्वचा की समस्याओं, चकत्तों या चोटों की जांच के लिए 'Vision Analysis' टैब में फोटो अपलोड करें।",
                    "आपातकालीन स्थिति में तुरंत 'Emergency' टैब में 112 या 108 पर संपर्क करें।"
                ],
                "warning_signs": [
                    "अचानक सीने में दर्द या सांस लेने में भारी तकलीफ",
                    "चेहरे का टेढ़ा होना या बोलने में असमर्थता",
                    "गंभीर असहनीय दर्द या अत्यधिक रक्तस्राव"
                ],
                "hospital_guidance": "यदि आप या कोई अन्य व्यक्ति आपातकालीन लक्षणों (जैसे सीने में तेज दर्द या सांस रुकना) का सामना कर रहा है, तो तुरंत निकटतम अस्पताल जाएं या 112 / 108 डायल करें।",
                "recovery_timeline": "स्वास्थ्य संबंधित किसी भी समय मार्गदर्शन उपलब्ध है।",
                "specialist_consultation": "विशिष्ट स्वास्थ्य समस्याओं के लिए संबंधित विशेषज्ञ चिकित्सक (Specialist Doctor) से नियमित जांच कराएं।",
                "when_to_seek_care": "गंभीर लक्षणों पर तुरंत डॉक्टर से मिलें।",
                "recommended_next_step": "कृपया अपने लक्षणों या स्वास्थ्य संबंधी प्रश्नों का विवरण साझा करें ताकि मैं स्थिति-विशिष्ट मार्गदर्शन दे सकूँ।",
                "sources": ["AMRIT Healthcare Information System", "National Health Portal India"]
            }
        return {
            "summary": "Hello! I am AMRIT — your intelligent multilingual healthcare consultation and clinical triage assistant.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "General Healthcare Consultation", "confidence": 1.0}
            ],
            "possible_concerns": [
                "Early symptom triage and clinical guidance",
                "Health literacy and preventive self-care"
            ],
            "self_care": [
                "Describe any symptoms you are experiencing (e.g. fever, migraine, cough, abdominal pain, sprain).",
                "Use the microphone button above to speak in English or Hindi hands-free.",
                "Visit the 'Vision Analysis' tab to upload medical photographs of skin conditions, rashes, or cuts.",
                "In urgent situations, access the 'Emergency' section for 112 and 108 direct hotlines."
            ],
            "warning_signs": [
                "Sudden acute chest pressure or severe breathlessness",
                "Sudden facial droop, arm weakness, or slurred speech",
                "Uncontrolled hemorrhaging or loss of consciousness"
            ],
            "hospital_guidance": "In life-threatening situations, immediately visit the nearest emergency medical facility or call 112 / 108 emergency services.",
            "recovery_timeline": "Immediate assistance is available for any health question.",
            "specialist_consultation": "For persistent or progressive conditions, always seek in-person consultation with the dedicated medical specialist for that disease.",
            "when_to_seek_care": "Seek medical evaluation if experiencing acute or persistent discomfort.",
            "recommended_next_step": "Please enter your symptoms or health query below so I can provide condition-specific clinical guidance.",
            "sources": ["AMRIT Healthcare Intelligence", "World Health Organization"]
        }

    # Gratitude
    if any(m == g or m.startswith(g + " ") for g in ["thank you", "thanks", "dhanyawad", "shukriya", "धन्यवाद", "शुक्रिया"]):
        if is_hi:
            return {
                "summary": "आपका स्वागत है! AMRIT हमेशा आपके और आपके परिवार के बेहतर स्वास्थ्य के लिए समर्पित है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [{"name": "परामर्श समापन (Consultation Complete)", "confidence": 1.0}],
                "possible_concerns": ["स्वास्थ्य सुधार और निरंतर देखभाल"],
                "self_care": [
                    "डॉक्टर द्वारा बताए गए निर्देशों और दवाओं का समय पर पालन करें।",
                    "स्वच्छ जल पिएं, संतुलित पौष्टिक आहार लें और 7-8 घंटे की पर्याप्त नींद लें।",
                    "यदि लक्षण दोबारा उभरें तो तुरंत डॉक्टर या विशेषज्ञ से परामर्श लें।"
                ],
                "warning_signs": ["लक्षणों का दोबारा अचानक बढ़ना", "तेज बुखार या तीव्र दर्द"],
                "hospital_guidance": "यदि स्थिति अचानक बिगड़ती है, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "निर्देशों का पालन करने पर निरंतर स्वास्थ्य लाभ प्राप्त होता है।",
                "specialist_consultation": "लक्षणों के दोबारा लौटने या न सुधरने पर संबंधित विशेषज्ञ डॉक्टर से मिलें।",
                "when_to_seek_care": "लक्षण गंभीर होने पर तुरंत डॉक्टर से परामर्श लें।",
                "recommended_next_step": "आराम करें, स्वस्थ दिनचर्या बनाए रखें और आवश्यकता पड़ने पर कभी भी AMRIT से परामर्श लें।",
                "sources": ["AMRIT Healthcare Portal"]
            }
        return {
            "summary": "You are very welcome! AMRIT is always here to assist you with reliable clinical guidance.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [{"name": "Consultation Complete", "confidence": 1.0}],
            "possible_concerns": ["Ongoing Recovery and Health Maintenance"],
            "self_care": [
                "Follow all prescribed clinical regimens, hydration, and nutritional guidance diligently.",
                "Ensure 7 to 8 hours of restorative nightly rest to accelerate recovery.",
                "Monitor any symptom shifts and reconnect whenever you require further clinical insights."
            ],
            "warning_signs": ["Sudden acute recurrence of severe symptoms"],
            "hospital_guidance": "Seek immediate emergency hospital care if red flag warning signs manifest unexpectedly.",
            "recovery_timeline": "Steady recovery with adherence to restorative care.",
            "specialist_consultation": "Consult the designated specialist if your condition does not completely cure within the recommended timeframe.",
            "when_to_seek_care": "Consult a healthcare professional if symptoms persist or deteriorate.",
            "recommended_next_step": "Stay well-hydrated, rest adequately, and feel free to ask any further health queries.",
            "sources": ["AMRIT Healthcare Intelligence"]
        }

    # --------------------------------------------------------------------------
    # GROUP 1: EMERGENCY RED FLAGS (HIGHEST PRIORITY - ALWAYS EVALUATE FIRST)
    # --------------------------------------------------------------------------
    try:
        from services.risk_engine import calculate_clinical_risk
        clin_risk = calculate_clinical_risk(message)
    except Exception:
        clin_risk = None

    is_cardiac_emergency = False
    if clin_risk and (clin_risk.get("is_emergency") or clin_risk.get("cardiac_score", 0) >= 70 or clin_risk.get("risk_level") == "HIGH"):
        is_cardiac_emergency = True

    is_chest_cardiac = is_cardiac_emergency or any(k in m for k in [
        "chest pain", "heart attack", "cardiac", "angina", "crushing pain", "radiating pain",
        "pressure in chest", "pain in my chest", "pain in chest", "pain on my left chest", "left chest",
        "chest tightness", "chest pressure", "tightness in chest", "chest discomfort", "heaviness in chest",
        "chest heaviness", "pai n on my left chest", "सीने में दर्द", "छाती में दर्द", "दिल का दौरा",
        "हार्ट अटैक", "सीने में भारीपन", "सीने में जकड़न", "सीने में जलन"
    ])
    is_stroke = (clin_risk and clin_risk.get("neurological_score", 0) >= 70) or any(k in m for k in ["stroke", "face droop", "slurred speech", "paralysis", "लकवा", "पक्षाघात"])
    is_severe_breathing = any(k in m for k in [
        "cannot breathe", "can't breathe", "suffocating", "severe breathlessness", "gasping for air",
        "सांस नहीं आ रही", "दम घुट रहा", "सांस रुक"
    ])
    is_unconscious_or_bleed = (clin_risk and clin_risk.get("trauma_score", 0) >= 70) or any(k in m for k in ["unconscious", "fainted", "heavy bleeding", "profuse bleeding", "बेहोश", "भारी रक्तस्राव"])

    if is_chest_cardiac or is_stroke or is_severe_breathing or is_unconscious_or_bleed:
        if is_hi:
            return {
                "summary": "चेतावनी: आपके द्वारा बताए गए लक्षण (सीने में दर्द / सांस में रुकावट / स्ट्रोक) एक गंभीर मेडिकल इमरजेंसी का संकेत देते हैं। तुरंत अस्पताल जाएं।",
                "risk_level": "high",
                "emergency": True,
                "possible_conditions": [
                    {"name": "एक्यूट कोरोनरी सिंड्रोम / मायोकार्डियल इन्फ्रार्कशन (Heart Attack)", "confidence": 0.90},
                    {"name": "एक्यूट पल्मोनरी एम्बोलिज्म या गंभीर श्वसन विफलता", "confidence": 0.75},
                    {"name": "एक्यूट सेरेब्रोवास्कुलर स्ट्रोक (Brain Stroke)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "हृदय की मांसपेशियों में रक्त प्रवाह की अचानक रुकावट (Heart Attack)",
                    "मस्तिष्क में रक्त प्रवाह में रुकावट या रक्तस्राव (Stroke)",
                    "गंभीर ऑक्सीजन की कमी और कार्डियोवैस्कुलर संकट"
                ],
                "self_care": [
                    "तुरंत 112 या 108 डायल करके आपातकालीन एम्बुलेंस को कॉल करें।",
                    "रोगी को शांत रखें, आरामदायक बैठने या लेटने की स्थिति में रखें और कपड़े ढीले करें।",
                    "किसी भी प्रकार का शारीरिक परिश्रम, चलना या सीढ़ियां चढ़ना पूरी तरह वर्जित रखें।",
                    "बिना डॉक्टर के परामर्श के कोई भी ठोस भोजन या पानी जबरदस्ती न दें।",
                    "यदि रोगी को एस्पिरिन से एलर्जी नहीं है और डॉक्टर ने पूर्व में सलाह दी है, तो आपातकालीन सहायता आने तक चिकित्सकीय निर्देश का पालन करें।"
                ],
                "warning_signs": [
                    "सीने में असहनीय दबाव, जकड़न जो बाएं हाथ, जबड़े या पीठ तक फैले",
                    "सांस लेने में अत्यधिक कठिनाई, ठंडा पसीना और उल्टी आना",
                    "चेहरे का एक तरफ झुकना, आवाज लड़खड़ाना या हाथ में कमजोरी",
                    "बेहोशी या अत्यधिक चक्कर आना"
                ],
                "hospital_guidance": "बिना एक सेकंड भी गंवाए तुरंत नजदीकी आपातकालीन अस्पताल (ICU / Emergency Room) में जाएं। यह जीवन रक्षक आपातकाल है।",
                "recovery_timeline": "आपातकालीन स्थिति; तुरंत अगले 15-30 मिनट (Golden Hour) के भीतर आपातकालीन अस्पताल में भर्ती होना अनिवार्य है।",
                "specialist_consultation": "अस्पताल पहुंचने पर तुरंत कार्डियोलॉजिस्ट (Cardiologist) या न्यूरोलॉजिस्ट (Neurologist) और इमरजेंसी फिजिशियन द्वारा ईसीजी (ECG), ट्रॉपोनिन-टी और सीटी स्कैन की जांच की जानी चाहिए।",
                "when_to_seek_care": "तत्काल आपातकालीन सहायता (112 या 108) लें।",
                "recommended_next_step": "तुरंत 112/108 डायल करें या निकटतम हृदय/मल्टीस्पेशलिटी अस्पताल के इमरजेंसी वार्ड में जाएं।",
                "sources": ["American Heart Association (AHA)", "AIIMS Emergency Protocols", "WHO Cardiovascular Guidance"]
            }
        return {
            "summary": "CRITICAL EMERGENCY ALERT: Your reported symptoms indicate a potential acute cardiovascular or neurological emergency requiring immediate hospitalization.",
            "risk_level": "high",
            "emergency": True,
            "possible_conditions": [
                {"name": "Acute Coronary Syndrome / Myocardial Infarction (Heart Attack)", "confidence": 0.90},
                {"name": "Acute Pulmonary Embolism or Severe Respiratory Failure", "confidence": 0.75},
                {"name": "Acute Ischemic / Hemorrhagic Stroke", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Myocardial ischemia or coronary arterial occlusion (Heart Attack)",
                "Cerebral hypoperfusion or stroke with neurological deficit",
                "Severe respiratory compromise and systemic hypoxia"
            ],
            "self_care": [
                "Immediately call national emergency hotlines: Dial 112 or 108 for an advanced cardiac ambulance.",
                "Have the patient sit semi-reclined in a relaxed, comfortable position and loosen tight collar/clothing.",
                "Strictly prohibit physical movement, walking, driving, or stair climbing.",
                "Do not administer solid foods or liquids to prevent aspiration.",
                "If the patient becomes unresponsive and pulseless, immediately initiate bystander Hands-Only CPR."
            ],
            "warning_signs": [
                "Crushing central chest tightness radiating to the left shoulder, arm, jaw, or upper back",
                "Profuse cold sweating (diaphoresis) with nausea, dizziness, or lightheadedness",
                "F.A.S.T. stroke signs: Facial asymmetry, Arm weakness, Slurred speech, Time to call emergency",
                "Sudden profound dyspnea or acute syncope (loss of consciousness)"
            ],
            "hospital_guidance": "Proceed IMMEDIATELY to the nearest Hospital Emergency Room (Cath Lab / Stroke Unit). Every minute counts during the Golden Hour.",
            "recovery_timeline": "Immediate emergency care required within 30 to 60 minutes for tissue salvage.",
            "specialist_consultation": "Immediate emergency intervention by a Cardiologist, Neurologist, and Critical Care Physician for emergent 12-lead ECG, cardiac biomarkers (Troponin-I/T), or non-contrast brain CT.",
            "when_to_seek_care": "Seek immediate emergency medical attention (Call 112 or 108).",
            "recommended_next_step": "Call 112/108 immediately or dispatch the patient to the closest emergency hospital room.",
            "sources": ["American College of Cardiology (ACC)", "American Heart Association (AHA)", "WHO Emergency Guidelines"]
        }

    # --------------------------------------------------------------------------
    # GROUP 2: FEVERS & VECTOR-BORNE INFECTIONS
    # --------------------------------------------------------------------------

    # Dengue / Malaria / Chikungunya
    if any(k in m for k in ["dengue", "malaria", "chikungunya", "platelet", "mosquito", "डेंगू", "मलेरिया", "चिकनगुनिया", "प्लेटलेट"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण मच्छर जनित संक्रमण जैसे डेंगू (Dengue) या मलेरिया (Malaria) की संभावना दर्शाते हैं, जिसमें तेज बुखार, जोड़ों में तेज दर्द और प्लेटलेट्स की निगरानी आवश्यक है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "डेंगू बुखार (Dengue Fever)", "confidence": 0.82},
                    {"name": "मलेरिया परजीवी संक्रमण (Malaria - Plasmodium)", "confidence": 0.70},
                    {"name": "चिकनगुनिया वायरल आर्थराइटिस", "confidence": 0.55}
                ],
                "possible_concerns": [
                    "डेंगू वायरस से थ्रोम्बोसाइटोपेनिया (प्लेटलेट्स में गिरावट)",
                    "मलेरिया परजीवी से आरबीसी का टूटना और एनीमिया",
                    "गंभीर डिहाइड्रेशन और प्लाज्मा लीकेज"
                ],
                "self_care": [
                    "भरपूर मात्रा में ओआरएस (ORS), नारियल पानी, ताजे फलों का रस और गुनगुना पानी पिएं ताकि शरीर हाइड्रेटेड रहे।",
                    "पूर्ण शारीरिक विश्राम करें; किसी भी प्रकार के भारी काम से बचें।",
                    "एस्पिरिन (Aspirin) या आईबुप्रोफेन (Ibuprofen) का सेवन बिल्कुल न करें क्योंकि इनसे रक्तस्राव का खतरा बढ़ सकता है।",
                    "मच्छरदानी का उपयोग करें और शरीर को ढकने वाले पूरे कपड़े पहनें।",
                    "पपीते के पत्तों का अर्क या कीवी जैसे पोषक तत्व प्लेटलेट संतुलन में सहायक हो सकते हैं।"
                ],
                "warning_signs": [
                    "मसूड़ों, नाक या मल-मूत्र से खून आना",
                    "पेट में लगातार तेज दर्द और बार-बार उल्टी होना",
                    "त्वचा पर लाल-बैंगनी चकत्ते (Petechiae) पड़ना",
                    "प्लेटलेट काउंट का 50,000 से नीचे जाना या अत्यधिक कमजोरी"
                ],
                "hospital_guidance": "यदि नाक/मसूड़ों से रक्तस्राव हो, काले रंग का मल आए, पेट में असहनीय दर्द हो या मरीज सुस्त/बेहोश होने लगे, तो तुरंत अस्पताल में भर्ती हों।",
                "recovery_timeline": "डेंगू और मलेरिया के लक्षण सामान्यतः 7 से 10 दिनों में ठीक होते हैं, बशर्ते प्लेटलेट और हाइड्रेशन स्थिर रहे।",
                "specialist_consultation": "यदि बुखार 3 दिनों के भीतर कम न हो, या प्लेटलेट कम हो रहे हों, तो जनरल फिजिशियन (Internal Medicine Physician) या संक्रामक रोग विशेषज्ञ (Infectious Disease Specialist) से तुरंत CBC, Dengue NS1/IgM और Malaria Smear टेस्ट करवाकर परामर्श लें।",
                "when_to_seek_care": "यदि प्लेटलेट्स 1 लाख से कम हों या रक्तस्राव हो तो तुरंत अस्पताल जाएं।",
                "recommended_next_step": "तुरंत कंप्लीट ब्लड काउंट (CBC) और डेंगू एनएस1/मलेरिया जांच करवाएं और हाइड्रेशन बनाए रखें।",
                "sources": ["National Vector Borne Disease Control Programme (NVBDCP)", "WHO Dengue Guidelines"]
            }
        return {
            "summary": "Your query indicates features of a vector-borne infection such as Dengue or Malaria, characterized by acute high fever, retro-orbital/joint pain, and potential platelet decline.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Dengue Febrile Syndrome", "confidence": 0.82},
                {"name": "Malaria Parasitemia (Plasmodium vivax / falciparum)", "confidence": 0.70},
                {"name": "Chikungunya Viral Arthralgia", "confidence": 0.55}
            ],
            "possible_concerns": [
                "Thrombocytopenia (acute drop in platelet counts)",
                "Capillary permeability / Plasma leakage syndrome",
                "Hemolytic anemia from malarial schizont rupture"
            ],
            "self_care": [
                "Aggressively hydrate with Oral Rehydration Salts (ORS), fresh coconut water, and clear broths (aim for 3 liters daily).",
                "Maintain absolute bed rest and strictly avoid vigorous physical exertion.",
                "Strictly avoid NSAIDs like Ibuprofen, Aspirin, or Diclofenac as they elevate bleeding hemorrhage risk.",
                "Sleep under insecticide-treated bed nets to halt vector transmission.",
                "Record fluid intake and urine output to monitor adequate renal perfusion."
            ],
            "warning_signs": [
                "Spontaneous mucosal bleeding from gums, nose (epistaxis), or petechial skin spots",
                "Persistent severe abdominal pain or refractory vomiting (>3 episodes within 24 hours)",
                "Platelet counts plummeting below 50,000/mcL or rapid hematocrit rise",
                "Extreme lethargy, restlessness, or postural hypotension"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if you observe active bleeding, black tarry stools, severe abdominal pain, or difficulty staying conscious.",
            "recovery_timeline": "Uncomplicated vector-borne fevers typically resolve within 7 to 10 days with appropriate hydration and monitoring.",
            "specialist_consultation": "If fever does not subside within 3 days (72 hours), consult an Internal Medicine Physician or Infectious Disease Specialist for Complete Blood Count (CBC with Platelets), Dengue NS1 Antigen, and Peripheral Blood Smear for Malaria.",
            "when_to_seek_care": "Consult an Internal Medicine Physician if fever persists beyond 3 days or platelets fall below 100,000.",
            "recommended_next_step": "Undergo an urgent CBC and Dengue/Malaria panel, hydrate intensely with ORS, and monitor for bleeding signs.",
            "sources": ["WHO Guidelines on Dengue & Malaria", "CDC Vector-Borne Disease Protocols"]
        }

    # Typhoid Fever
    if any(k in m for k in ["typhoid", "enteric fever", "टाइफाइड", "मोतीझरा", "मियादी बुखार"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण टाइफाइड (Typhoid / Enteric Fever) से मिलते-जुलते हैं, जो साल्मोनेला बैक्टीरिया के कारण होने वाला आंतों और रक्त का संक्रमण है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "टाइफाइड बुखार (Enteric / Typhoid Fever - Salmonella typhi)", "confidence": 0.85},
                    {"name": "पैराटाइफाइड संक्रमण", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "आंतों की सूजन और बैक्टीरियल संक्रमण",
                    "सीढ़ीनुमा बढ़ता हुआ बुखार (Step-ladder fever)",
                    "भूख में भारी कमी और पेट की गड़बड़ी"
                ],
                "self_care": [
                    "केवल उबला हुआ या फिल्टर किया हुआ शुद्ध पानी ही पिएं।",
                    "हल्का, सुपाच्य और ताजा पका हुआ भोजन लें (जैसे मूंग दाल खिचड़ी, दलिया, उबले आलू, सूप)।",
                    "कच्चे फल, बिना धुली सब्जियां, स्ट्रीट फूड और तैलीय-मसालेदार खाने से पूरी तरह बचें।",
                    "पर्याप्त आराम करें और शरीर को ऊर्जा बहाल करने का समय दें।",
                    "डॉक्टर द्वारा निर्धारित एंटीबायोटिक का पूरा कोर्स समय पर पूरा करें, बीच में न छोड़ें।"
                ],
                "warning_signs": [
                    "पेट में असहनीय तेज दर्द और पेट का कड़ा होना (आंतों में छेद/Perforation का खतरा)",
                    "मल में खून आना या काला मल होना",
                    "बुखार का 104°F तक पहुंचना और मतिभ्रम/प्रलाप (Delirium)"
                ],
                "hospital_guidance": "यदि पेट में अचानक बहुत तेज दर्द हो, मल में खून आए या तेज बुखार में मरीज बहकी-बहकी बातें करने लगे, तो तुरंत इमरजेंसी वार्ड में भर्ती हों।",
                "recovery_timeline": "उचित एंटीबायोटिक उपचार और आहार से टाइफाइड 10 से 14 दिनों में पूरी तरह ठीक हो जाता है।",
                "specialist_consultation": "यदि बुखार 5 से 7 दिनों के एंटीबायोटिक कोर्स के बाद भी ठीक न हो, तो गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist) या जनरल फिजिशियन से परामर्श लें और विडाल (Widal) या ब्लड कल्चर टेस्ट दोबारा कराएं।",
                "when_to_seek_care": "यदि बुखार 3 दिन से अधिक रहे तो तुरंत ब्लड टेस्ट कराएं।",
                "recommended_next_step": "ब्लड कल्चर / विडाल टेस्ट करवाएं, केवल उबला पानी पिएं और फिजिशियन से एंटीबायोटिक प्रिस्क्रिप्शन लें।",
                "sources": ["ICMR Enteric Fever Guidelines", "WHO Typhoid Surveillance"]
            }
        return {
            "summary": "Your query points toward Typhoid (Enteric) Fever, an invasive systemic infection caused by Salmonella enterica serovar Typhi, requiring tailored antibiotic management.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Enteric / Typhoid Fever (Salmonella enterica)", "confidence": 0.85},
                {"name": "Paratyphoid Bacterial Syndrome", "confidence": 0.60}
            ],
            "possible_concerns": [
                "Bacteremic intestinal lymphoid tissue inflammation",
                "Step-ladder incremental febrile pattern and hepatosplenomegaly",
                "Nutritional depletion and gastrointestinal mucosal injury"
            ],
            "self_care": [
                "Drink strictly boiled, filtered, or bottled drinking water.",
                "Consume easily digestible, high-calorie bland meals: rice congee, boiled potatoes, strained broths, and stewed bananas.",
                "Strictly avoid raw unwashed produce, street food, dairy intolerance triggers, and deep-fried items.",
                "Ensure rigorous hand hygiene with soap and water after restroom use and before handling food.",
                "Complete the full prescribed antibiotic duration even if temperature normalizes early."
            ],
            "warning_signs": [
                "Acute board-like abdominal rigidity and guarding (intestinal perforation alert)",
                "Gastrointestinal hemorrhage or melena (dark tarry stools)",
                "Delirium, stupor, or temperature spiking persistently to 104°F"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if sudden severe abdominal pain strikes, blood appears in stools, or persistent high fever triggers delirium.",
            "recovery_timeline": "Typhoid fever typically cures within 10 to 14 days when targeted with culture-sensitive antimicrobial therapy.",
            "specialist_consultation": "If fever does not resolve within 5 to 7 days of treatment, consult an Internal Medicine Physician or Gastroenterologist for Blood Culture, Widal test, or Stool Culture to rule out drug resistance.",
            "when_to_seek_care": "Consult an Internal Medicine Physician if fever persists over 3-4 days.",
            "recommended_next_step": "Obtain blood culture / Typhoid serology, adopt a bland boiled diet, and obtain targeted prescription antibiotics.",
            "sources": ["CDC Typhoid Information", "WHO Guidelines on Enteric Fever"]
        }

    # General Acute Viral Fever / High Temperature
    if any(k in m for k in ["fever", "chills", "pyrexia", "temperature", "shivering", "बुखार", "तापमान", "ठंड लगना", "कंपकंपी"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण तीव्र बुखार (Acute Febrile Illness) और संभावित वायरल या बैक्टीरियल संक्रमण का संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "तीव्र वायरल बुखार (Acute Viral Fever)", "confidence": 0.80},
                    {"name": "मौसमी इन्फ्लुएंजा या श्वसन संक्रमण", "confidence": 0.65},
                    {"name": "जीवाणु जनित प्रारंभिक संक्रमण", "confidence": 0.45}
                ],
                "possible_concerns": [
                    "तीव्र वायरल संक्रमण और प्रतिरक्षा प्रतिक्रिया",
                    "शरीर में डिहाइड्रेशन और इलेक्ट्रोलाइट असंतुलन",
                    "मांसपेशियों में दर्द और सामान्य कमजोरी"
                ],
                "self_care": [
                    "पूर्ण शारीरिक विश्राम करें और किसी भी भारी शारीरिक परिश्रम से बचें।",
                    "निर्जलीकरण (Dehydration) से बचने के लिए ओआरएस (ORS), नारियल पानी, गुनगुना पानी और हल्का सूप पिएं।",
                    "ढीले, सूती और आरामदायक कपड़े पहनें और कमरे का तापमान सामान्य रखें।",
                    "यदि तापमान 100°F से ऊपर जाए तो माथे और गर्दन पर सामान्य पानी की ठंडी पट्टी (Sponge bath) रखें।",
                    "डिजिटल थर्मामीटर से हर 4-6 घंटे में तापमान नापें और उसका रिकॉर्ड रखें।"
                ],
                "warning_signs": [
                    "बुखार का 103°F (39.4°C) से अधिक होना जो सामान्य उपायों से कम न हो",
                    "सांस लेने में कठिनाई या सीने में तेज दर्द",
                    "गर्दन में गंभीर अकड़न और तेज सिरदर्द",
                    "शरीर पर लाल-बैंगनी दाने या रक्तस्राव के निशान"
                ],
                "hospital_guidance": "यदि बुखार 103°F से अधिक हो, गर्दन अकड़ जाए, सांस लेने में तकलीफ हो, या दौरे (Convulsions/Seizures) आएं, तो बिना देरी किए तुरंत नजदीकी अस्पताल के आपातकालीन वार्ड में जाएं।",
                "recovery_timeline": "सामान्य वायरल बुखार उचित देखभाल और आराम से 3 से 5 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि बुखार 3 दिन (72 घंटे) के भीतर ठीक न हो, या लगातार 101°F से ऊपर बना रहे, तो जनरल फिजिशियन (Internal Medicine Physician) से परामर्श लें और सीबीसी (CBC), डेंगू या मलेरिया की रक्त जांच कराएं।",
                "when_to_seek_care": "यदि बुखार 3 दिन से अधिक रहे तो तुरंत डॉक्टर को दिखाएं।",
                "recommended_next_step": "भरपूर तरल पदार्थ लें, आराम करें, तापमान रिकॉर्ड करें और 3 दिन से अधिक रहने पर रक्त जांच कराएं।",
                "sources": ["WHO Clinical Guidance for Febrile Illness", "ICMR Guidelines"]
            }
        return {
            "summary": "Your reported symptoms indicate an acute febrile syndrome, likely secondary to an infectious viral immune challenge.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Viral Febrile Syndrome", "confidence": 0.80},
                {"name": "Upper Respiratory Tract Infection / Seasonal Flu", "confidence": 0.65},
                {"name": "Early Bacterial Inception", "confidence": 0.45}
            ],
            "possible_concerns": [
                "Systemic pyrogenic cytokine release",
                "Intravascular dehydration and electrolyte loss",
                "Associated myalgias, arthralgias, and fatigue"
            ],
            "self_care": [
                "Prioritize complete bed rest and strictly avoid physical strain.",
                "Drink oral rehydration solutions (ORS), clear broths, tender coconut water, and lukewarm water.",
                "Wear loose, breathable cotton clothing and keep ambient room ventilation optimal.",
                "Apply lukewarm water sponge compresses over the forehead, neck, and arms if body temperature peaks.",
                "Monitor and log oral body temperature with a digital thermometer every 4 to 6 hours."
            ],
            "warning_signs": [
                "Temperature exceeding 103°F (39.4°C) refractory to antipyretics",
                "Severe neck stiffness (nuchal rigidity), photophobia, or altered mental clarity",
                "Shortness of breath, chest pain, or persistent vomiting",
                "Petechial (pinpoint red/purple) rash on the skin"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if the fever exceeds 103°F, or is accompanied by difficulty breathing, confusion, severe neck stiffness, seizures, or petechial bleeding spots.",
            "recovery_timeline": "Uncomplicated viral fevers typically resolve within 3 to 5 days with supportive rest and hydration.",
            "specialist_consultation": "If the fever does not resolve or cure within 3 days (72 hours), spikes continuously above 101°F, or is accompanied by severe body aches, consult an Internal Medicine Physician for Complete Blood Count (CBC) and infectious serologies.",
            "when_to_seek_care": "Consult an Internal Medicine Physician if fever persists beyond 3 days.",
            "recommended_next_step": "Rest completely, drink plenty of fluids, track your temperature, and schedule laboratory evaluation if fever exceeds 3 days.",
            "sources": ["WHO Guidelines on Fever Management", "CDC Viral Infection Guidelines"]
        }

    # --------------------------------------------------------------------------
    # GROUP 3: RESPIRATORY & THROAT ILLNESSES
    # --------------------------------------------------------------------------

    # Asthma & Wheezing
    if any(k in m for k in ["asthma", "wheezing", "inhaler", "bronchospasm", "अस्थमा", "दमा", "घरघराहट"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से ब्रोंकियल अस्थमा (Asthma) या ब्रोन्कोस्पाज्म के लक्षण मिलते हैं, जिसमें फेफड़ों की श्वासनली में सूजन और संकुचन के कारण घरघराहट व सांस लेने में कठिनाई होती है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "ब्रोंकियल अस्थमा (Bronchial Asthma - एक्यूट फ्लेयर)", "confidence": 0.88},
                    {"name": "एलर्जिक ब्रोन्काइटिस और ब्रोंकोस्पाज्म", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "श्वासनली में सूजन और बलगम का जमाव",
                    "एलर्जी या ठंडी हवा से वायुमार्ग का संकुचन",
                    "फेफड़ों में वायु प्रवाह में रुकावट"
                ],
                "self_care": [
                    "यदि आपके पास डॉक्टर द्वारा निर्धारित रिलीवर इनहेलर (जैसे Salbutamol) है, तो उसके 2 पफ स्पेसर के साथ तुरंत लें।",
                    "सीधे बैठें (Upright posture); कभी भी पीठ के बल सीधे न लेटें क्योंकि इससे सांस लेना और कठिन हो जाता है।",
                    "धूल, धुआं, पालतू जानवरों के बाल, अगरबत्ती और तेज इत्र/परफ्यूम से दूर रहें।",
                    "गर्म पानी की भाप लें और हल्का गुनगुना पानी पिएं।",
                    "शांत रहें और धीमी, नियंत्रित सांस (Pursed-lip breathing) लें।"
                ],
                "warning_signs": [
                    "इनहेलर लेने के बाद भी सांस न आना या घरघराहट का तेज होना",
                    "सांस की कमी के कारण एक पूरा वाक्य एक सांस में न बोल पाना",
                    "नाखूनों या होंठों का नीला पड़ना (Cyanosis)",
                    "सीने की पसलियों का सांस लेते समय अंदर धंसना"
                ],
                "hospital_guidance": "यदि इनहेलर लेने के 15 मिनट बाद भी सांस लेने में सुधार न हो, होंठ नीले पड़ने लगें या बात करने में असमर्थता हो, तो तुरंत निकटतम अस्पताल के इमरजेंसी विभाग में जाएं।",
                "recovery_timeline": "हल्का अस्थमा का दौरा इनहेलर से 30 से 60 मिनट में शांत हो जाता है; नियमित नियंत्रण में 1 से 2 सप्ताह लगते हैं।",
                "specialist_consultation": "यदि अस्थमा के दौरे सप्ताह में 2 बार से अधिक आ रहे हों, या दवा से नियंत्रण न हो, तो पल्मोनोलॉजिस्ट (Pulmonologist / छाती रोग विशेषज्ञ) से परामर्श लें और स्पायरोमेट्री (PFT) जांच कराएं।",
                "when_to_seek_care": "यदि इनहेलर से आराम न मिले तो तत्काल आपातकालीन अस्पताल जाएं।",
                "recommended_next_step": "प्रिस्क्राइब्ड रिलीवर इनहेलर लें, सीधे बैठें और यदि 15-20 मिनट में सुधार न हो तो पल्मोनोलॉजिस्ट या इमरजेंसी डॉक्टर को दिखाएं।",
                "sources": ["Global Initiative for Asthma (GINA)", "National Heart, Lung, and Blood Institute (NHLBI)"]
            }
        return {
            "summary": "Your symptoms indicate bronchial asthma or bronchospasm exacerbation, causing airway hyperresponsiveness, wheezing, and reversible airflow limitation.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Bronchial Asthma (Acute Exacerbation)", "confidence": 0.88},
                {"name": "Reactive Airway Disease / Allergic Bronchospasm", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Airway smooth muscle constriction and mucosal edema",
                "Mucous plugging of distal bronchioles",
                "Ventilation-perfusion mismatch and dynamic hyperinflation"
            ],
            "self_care": [
                "Administer your prescribed fast-acting bronchodilator inhaler (e.g. Albuterol / Salbutamol, 2 puffs via spacer) immediately.",
                "Sit strictly upright in a supportive chair; leaning slightly forward with arms resting on knees helps respiratory mechanics.",
                "Immediately evacuate environments containing cold air, tobacco smoke, dust mites, or chemical aerosols.",
                "Practice pursed-lip breathing to prevent premature airway collapse during exhalation.",
                "Sip warm water and maintain hydration to loosen bronchial secretions."
            ],
            "warning_signs": [
                "Inability to speak complete sentences in a single breath due to dyspnea",
                "Cyanosis (bluish tint appearing on lips, nailbeds, or perioral skin)",
                "Intercostal retractions (chest wall sinking in during inhalation)",
                "Peak flow meter reading dropping below 50% of personal best"
            ],
            "hospital_guidance": "Go to an emergency hospital room immediately if your bronchodilator inhaler fails to relieve breathlessness within 15 minutes, or if speech becomes fragmented.",
            "recovery_timeline": "Mild asthma flares improve within 30 to 60 minutes after bronchodilator use; airway stabilization takes 1 to 2 weeks of maintenance therapy.",
            "specialist_consultation": "If asthma symptoms recur more than twice a week or disturb nighttime sleep, consult a Pulmonologist for Pulmonary Function Testing (Spirometry) and controller inhaled corticosteroids.",
            "when_to_seek_care": "Consult a Pulmonologist if inhaler requirements increase or daytime symptoms recur weekly.",
            "recommended_next_step": "Take prescribed rescue inhaler, maintain an upright posture, and seek urgent clinical evaluation if wheezing persists.",
            "sources": ["Global Initiative for Asthma (GINA Guidelines)", "American Thoracic Society (ATS)"]
        }

    # Sinusitis & Sinus Headache
    if any(k in m for k in ["sinus", "sinusitis", "facial pressure", "nasal blockage", "साइनस", "साइनसाइटिस", "नाक बंद"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण साइनसाइटिस (Sinusitis) या साइनस की सूजन से संबंधित हैं, जिसमें चेहरे पर भारीपन, माथे और गालों में दबाव और नाक बंद होने की समस्या होती है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट वायरल या बैक्टीरियल साइनसाइटिस (Sinusitis)", "confidence": 0.82},
                    {"name": "एलर्जिक राइनिटिस (Allergic Rhinitis)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "साइनस गुहाओं में बलगम का जमाव और सूजन",
                    "चेहरे और माथे पर दबाव व सिरदर्द",
                    "पोस्ट-नेजल ड्रिप और गले में खराश"
                ],
                "self_care": [
                    "दिन में 2 से 3 बार गर्म पानी की भाप (Steam Inhalation) लें ताकि साइनस का जमाव खुले।",
                    "सेलाइन नेजल स्प्रे (Saline Nasal Spray) का उपयोग करके नाक के मार्ग को साफ करें।",
                    "माथे और आंखों के आसपास गर्म तौलिए से हल्की सिकाई करें।",
                    "भरपूर गर्म पानी, ग्रीन टी या हर्बल काढ़ा पिएं और ठंडी हवा या एसी से बचें।",
                    "सोते समय सिर को 1-2 तकियों से थोड़ा ऊंचा रखें ताकि बलगम आसानी से निकल सके।"
                ],
                "warning_signs": [
                    "आंखों के चारों ओर गंभीर सूजन, लालिमा या दोहरी दृष्टि (Double vision)",
                    "असहनीय तेज सिरदर्द और गर्दन में अकड़न",
                    "लगातार 102°F से अधिक तेज बुखार"
                ],
                "hospital_guidance": "यदि आंख में सूजन, देखने में कठिनाई या चेहरे पर अत्यधिक दर्द के साथ तेज बुखार हो, तो तुरंत अस्पताल में ईएनटी विभाग में दिखाएं।",
                "recovery_timeline": "वायरल साइनसाइटिस सामान्यतः 7 से 10 दिनों में घरेलू उपायों और भाप से ठीक हो जाता है।",
                "specialist_consultation": "यदि साइनस का दर्द और बंद नाक 10 से 14 दिनों के भीतर ठीक न हो, या पीले-हरे रंग का गाढ़ा बलगम लगातार आए, तो ईएनटी विशेषज्ञ (ENT Specialist / Otolaryngologist) से परामर्श लें।",
                "when_to_seek_care": "यदि लक्षण 10 दिन से अधिक रहें तो ईएनटी विशेषज्ञ को दिखाएं।",
                "recommended_next_step": "नियमित गर्म भाप लें, सेलाइन स्प्रे का प्रयोग करें और 10 दिन में सुधार न होने पर ईएनटी डॉक्टर से परामर्श लें।",
                "sources": ["American Academy of Otolaryngology", "ICMR Guidelines on Rhinosinusitis"]
            }
        return {
            "summary": "Your symptoms indicate acute rhinosinusitis, involving inflammation and mucous accumulation within the paranasal sinus cavities.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Rhinosinusitis (Viral / Bacterial)", "confidence": 0.82},
                {"name": "Allergic Rhinosinusitis Flare", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Ostial obstruction and sinus cavity congestion",
                "Facial pressure over maxillary and frontal sinuses",
                "Secondary post-nasal drip and throat irritation"
            ],
            "self_care": [
                "Perform facial steam inhalation for 10 minutes 2 to 3 times daily to promote sinus ostia drainage.",
                "Irrigate nasal passages with sterile isotonic saline nasal sprays or a neti pot.",
                "Apply warm moist compresses across the cheeks, bridge of nose, and forehead.",
                "Maintain vigorous hydration with warm broths, herbal teas, and hot water.",
                "Elevate your head on extra pillows at night to encourage postural sinus drainage."
            ],
            "warning_signs": [
                "Periorbital swelling, erythema, visual changes, or double vision (diplopia)",
                "Severe frontal headache accompanied by high fever or stiff neck",
                "Facial numbness or severe unilateral maxillary tenderness"
            ],
            "hospital_guidance": "Proceed to an emergency medical facility if periorbital eye swelling, vision disturbance, or severe rigid neck stiffness develops.",
            "recovery_timeline": "Viral acute sinusitis typically resolves within 7 to 10 days with regular steam and saline hygiene.",
            "specialist_consultation": "If symptoms do not improve or cure within 10 to 14 days, or if purulent nasal discharge persists with high fever, consult an ENT Specialist (Otolaryngologist) for nasal endoscopy or sinus imaging.",
            "when_to_seek_care": "Consult an ENT Specialist if facial pressure and nasal obstruction persist beyond 10 days.",
            "recommended_next_step": "Practice daily steam inhalation, use saline nasal rinses, and schedule an ENT appointment if unresolved within 10 days.",
            "sources": ["American Academy of Otolaryngology-Head and Neck Surgery (AAO-HNS)", "CDC Sinus Infection Guidance"]
        }

    # Cough / Cold / Sore Throat / Upper Respiratory Infection
    if any(k in m for k in ["cough", "cold", "throat", "sneeze", "phlegm", "mucus", "runny nose", "sore throat", "खांसी", "जुकाम", "गला", "कफ", "छींक", "गले में खराश"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण ऊपरी श्वसन तंत्र के संक्रमण (Upper Respiratory Tract Infection), सामान्य सर्दी-जुकाम या ग्रसनीशोथ (Pharyngitis) के अनुरूप हैं।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "सामान्य सर्दी-जुकाम और फैरिन्जाइटिस (Common Cold / Pharyngitis)", "confidence": 0.85},
                    {"name": "एक्यूट ब्रोंकाइटिस (Acute Bronchitis)", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "गले में सूजन, जलन और खराश",
                    "श्वसन मार्ग में बलगम का जमाव",
                    "वायरल राइनोवायरस या एडेनोवायरस संक्रमण"
                ],
                "self_care": [
                    "दिन में 3 बार गुनगुने पानी में थोड़ा नमक मिलाकर गरारे (Warm salt water gargles) करें।",
                    "शहद और अदरक का रस या तुलसी-काढ़ा दिन में 2 बार लें; यह गले की खराश और खांसी में अत्यंत लाभकारी है।",
                    "दिन में 2 बार गर्म पानी की भाप (Steam inhalation) लें ताकि छाती और नाक का कफ ढीला हो सके।",
                    "ठंडे पानी, आइसक्रीम, कोल्ड ड्रिंक्स और बहुत तैलीय खाद्य पदार्थों से पूरी तरह परहेज करें।",
                    "पर्याप्त आराम करें और दिन भर में कम से कम 2 से 3 लीटर गुनगुना पानी पिएं।"
                ],
                "warning_signs": [
                    "खांसी में खून (Hemoptysis) आना",
                    "सांस लेने में गंभीर कठिनाई या सीने में तेज चुभन वाला दर्द",
                    "बुखार का 102°F से ऊपर जाना जो 3 दिन में कम न हो"
                ],
                "hospital_guidance": "यदि खांसी के साथ खून आए, सांस फूलने लगे या सीने में तेज दर्द हो, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "सामान्य सर्दी-जुकाम और गले की खराश उचित घरेलू देखभाल से 5 से 7 दिनों में पूरी तरह ठीक हो जाती है।",
                "specialist_consultation": "यदि खांसी और गले की समस्या 10 से 14 दिनों (2 सप्ताह) के भीतर ठीक न हो, या खांसी लगातार बढ़ती रहे, तो पल्मोनोलॉजिस्ट (Pulmonologist / फेफड़ा रोग विशेषज्ञ) या ईएनटी डॉक्टर से परामर्श लें और छाती का एक्स-रे (Chest X-Ray) कराएं।",
                "when_to_seek_care": "यदि लक्षण 7-10 दिनों से अधिक रहें या सांस लेने में परेशानी हो तो डॉक्टर से मिलें।",
                "recommended_next_step": "नमक के गुनगुने पानी से गरारे करें, गर्म भाप लें, शहद-अदरक का सेवन करें और 1 सप्ताह में आराम न होने पर डॉक्टर को दिखाएं।",
                "sources": ["WHO Respiratory Infection Guidelines", "CDC Common Cold Advisory"]
            }
        return {
            "summary": "Your symptoms indicate an acute Upper Respiratory Tract Infection (URTI), commonly viral pharyngitis, rhinovirus infection, or mild bronchitis.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Viral Upper Respiratory Tract Infection / Common Cold", "confidence": 0.85},
                {"name": "Acute Pharyngitis / Tracheobronchitis", "confidence": 0.60}
            ],
            "possible_concerns": [
                "Pharyngeal mucosal inflammation and erythema",
                "Bronchial hyperresponsiveness and post-nasal mucus accumulation",
                "Viral rhinovirus / coronavirus / adenovirus replication"
            ],
            "self_care": [
                "Gargle with warm saline water (1/2 teaspoon salt in warm water) for 60 seconds 3 times daily.",
                "Inhale warm steam for 10 minutes twice daily to loosen upper airway secretions and ease congestion.",
                "Consume warm herbal tea infused with honey and ginger to coat and soothe irritated pharyngeal tissues.",
                "Strictly avoid chilled beverages, active or passive smoking, and abrasive dry foods.",
                "Stay well-hydrated with 2 to 3 liters of warm fluids and obtain restorative sleep."
            ],
            "warning_signs": [
                "Hemoptysis (coughing up bright red blood or rust-colored sputum)",
                "Severe dyspnea, stridor, or inability to swallow saliva",
                "Spiking fever (>102°F) persisting past 72 hours"
            ],
            "hospital_guidance": "Visit an emergency hospital immediately if you experience acute difficulty breathing, chest pain, or coughing up blood.",
            "recovery_timeline": "Uncomplicated viral colds and acute coughs typically resolve within 5 to 7 days with supportive rest.",
            "specialist_consultation": "If your cough, throat pain, or sputum production does not cure within 10 to 14 days (or exceeds 2 weeks), consult a Pulmonologist or ENT Specialist for a Chest X-Ray and sputum analysis to rule out bacterial pneumonia or chronic bronchitis.",
            "when_to_seek_care": "Consult a physician if cough or throat irritation persists beyond 10-14 days.",
            "recommended_next_step": "Practice warm salt water gargles, steam inhalation, and hydration; consult a specialist if cough exceeds 2 weeks.",
            "sources": ["CDC Common Cold and Runny Nose", "American College of Chest Physicians (CHEST)"]
        }

    # --------------------------------------------------------------------------
    # GROUP 4: GASTROINTESTINAL & DIGESTIVE DISORDERS
    # --------------------------------------------------------------------------

    # Acidity / GERD / Gastritis / Heartburn
    if any(k in m for k in ["acid", "acidity", "gerd", "reflux", "heartburn", "sour burp", "एसिडिटी", "गैस", "खट्टी डकार", "सीने में जलन", "पेट में जलन"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण एसिडिटी (Acidity), गैस्ट्रोएसोफेगल रिफ्लक्स (GERD) या गैस्ट्राइटिस से संबंधित हैं, जिसमें पेट का एसिड भोजन नली में वापस आता है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "गैस्ट्रोएसोफेगल रिफ्लक्स डिजीज (GERD / Acid Reflux)", "confidence": 0.85},
                    {"name": "एक्यूट गैस्ट्राइटिस और अपच (Gastritis / Dyspepsia)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "पेट के अत्यधिक एसिड से भोजन नली (Esophagus) में जलन",
                    "पेट की अंदरूनी परत में सूजन",
                    "अपच और पेट का फूलना (Bloating)"
                ],
                "self_care": [
                    "एक बार में भारी भोजन करने के बजाय दिन में 4-5 बार थोड़ा-थोड़ा हल्का खाना खाएं।",
                    "अत्यधिक तीखे, मसालेदार, खट्टे, तले हुए खाद्य पदार्थ, चाय, कॉफी और कार्बोनेटेड कोल्ड ड्रिंक से परहेज करें।",
                    "भोजन करने के तुरंत बाद बिस्तर पर न लेटें; भोजन और सोने के बीच कम से कम 2 से 3 घंटे का अंतर रखें।",
                    "ठंडा दूध, नारियल पानी या सौंफ का पानी पिएं; ये पेट के एसिड को प्राकृतिक रूप से शांत करने में मदद करते हैं।",
                    "सोते समय सिर को 6 इंच ऊपर उठाकर रखें ताकि एसिड ऊपर न चढ़े।"
                ],
                "warning_signs": [
                    "भोजन निगलने में गंभीर कठिनाई या दर्द (Dysphagia)",
                    "काले रंग का मल आना या कॉफी के रंग की उल्टी होना (आंतरिक रक्तस्राव का संकेत)",
                    "सीने में असहनीय दर्द जो बाएं हाथ या जबड़े तक फैले (हार्ट अटैक का संदेह)"
                ],
                "hospital_guidance": "यदि सीने की जलन के साथ सांस लेने में तकलीफ हो, पसीना आए या काले रंग का मल आए, तो तुरंत आपातकालीन अस्पताल जाएं।",
                "recovery_timeline": "आहार और जीवनशैली में सुधार करने पर एसिडिटी 3 से 5 दिनों में काफी हद तक शांत हो जाती है।",
                "specialist_consultation": "यदि एसिड रिफ्लक्स और सीने की जलन 1 से 2 सप्ताह में ठीक न हो और एंटासिड लेने के बाद भी बनी रहे, तो गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist / पेट रोग विशेषज्ञ) से परामर्श लें ताकि एंडोस्कोपी (Upper GI Endoscopy) द्वारा जांच की जा सके।",
                "when_to_seek_care": "यदि समस्या 2 सप्ताह से अधिक रहे तो गैस्ट्रोएंटेरोलॉजिस्ट को दिखाएं।",
                "recommended_next_step": "मसालेदार भोजन बंद करें, रात का खाना सोने से 3 घंटे पहले खाएं और 1-2 सप्ताह में ठीक न होने पर गैस्ट्रोएंटेरोलॉजिस्ट से मिलें।",
                "sources": ["American Gastroenterological Association (AGA)", "ICMR Gastro Guidelines"]
            }
        return {
            "summary": "Your reported symptoms indicate Gastroesophageal Reflux Disease (GERD), acute gastritis, or acid peptic dyspepsia.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Gastroesophageal Reflux Disease (GERD)", "confidence": 0.85},
                {"name": "Acute Gastritis / Functional Dyspepsia", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Lower esophageal sphincter transient relaxation allowing gastric acid backflow",
                "Gastric mucosal inflammation and micro-erosion",
                "Delayed gastric emptying and abdominal bloating"
            ],
            "self_care": [
                "Eat smaller, more frequent meals rather than large, heavy sittings.",
                "Eliminate acidic triggers: spicy foods, deep-fried meals, citrus, coffee, alcohol, and carbonated beverages.",
                "Maintain an upright posture for at least 2 to 3 hours following meals; never lie flat immediately after eating.",
                "Sip cold skimmed milk, tender coconut water, or fennel-infused water to buffer stomach acidity.",
                "Elevate the head of your bed by 6 inches using bed risers or an inclined wedge pillow."
            ],
            "warning_signs": [
                "Dysphagia (difficulty or painful swallowing) or sensation of food stuck in the throat",
                "Hematemesis (vomiting blood or coffee-ground emesis) or melena (black tarry stools)",
                "Crushing chest pressure radiating to the left arm or jaw (mimicking cardiac ischemia)"
            ],
            "hospital_guidance": "Seek urgent hospital care if burning is accompanied by chest tightness, sweating, shortness of breath, or vomiting blood.",
            "recovery_timeline": "Dietary modification and supportive acid suppression typically alleviate acute symptoms within 3 to 5 days.",
            "specialist_consultation": "If acid reflux or gastritis symptoms do not cure or resolve within 1 to 2 weeks despite dietary discipline, consult a Gastroenterologist for an Upper GI Endoscopy (EGD) to evaluate for esophagitis, Hiatus Hernia, or H. pylori infection.",
            "when_to_seek_care": "Consult a Gastroenterologist if reflux persists beyond 2 weeks.",
            "recommended_next_step": "Adopt a bland non-acidic diet, avoid late-night meals, and schedule an evaluation with a Gastroenterologist if chronic.",
            "sources": ["American College of Gastroenterology (ACG Guidelines)", "World Gastroenterology Organisation (WGO)"]
        }

    # Diarrhea / Loose Motions / Vomiting / Food Poisoning
    if any(k in m for k in ["diarrhea", "loose motion", "vomit", "food poisoning", "दस्त", "उल्टी", "पतले दस्त", "फूड पॉइजनिंग"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण तीव्र आंत्रशोथ (Acute Gastroenteritis), फूड पॉइजनिंग या पतले दस्त के हैं, जिसमें शरीर से पानी और लवणों की कमी (Dehydration) का सबसे बड़ा जोखिम होता है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट गैस्ट्रोएंटेराइटिस / फूड पॉइजनिंग (Gastroenteritis)", "confidence": 0.85},
                    {"name": "बैक्टीरियल या वायरल आंत संक्रमण (Rotavirus / E. coli)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "गंभीर निर्जलीकरण (Dehydration) और इलेक्ट्रोलाइट्स का नुकसान",
                    "आंतों की परत में सूजन और विषाक्त पदार्थों का प्रभाव",
                    "रक्तचाप में गिरावट और कमजोरी"
                ],
                "self_care": [
                    "हर बार दस्त या उल्टी होने के बाद तुरंत 200 मिली ओआरएस (ORS) का घोल धीरे-धीरे घूंट-घूंट करके पिएं।",
                    "बीआरएटी (BRAT) आहार अपनाएं: केला (Banana), उबले चावल (Rice), सेब की प्यूरी (Applesauce), और टोस्ट।",
                    "छाछ, नारियल पानी और चावल का मांड पिएं; दूध, पनीर, तैलीय खाना और मिठाइयों से पूरी तरह बचें।",
                    "हाथों को साबुन से अच्छी तरह धोएं और केवल स्वच्छ, उबला पानी पिएं।",
                    "बिना डॉक्टर के पर्चे के दस्त रोकने की दवा (जैसे Loperamide) तुरंत न लें क्योंकि यह आंतों में बैक्टीरिया को रोक सकती है।"
                ],
                "warning_signs": [
                    "मल में खून (Dysentery) या अत्यधिक मवाद आना",
                    "पेशाब का बिल्कुल न आना (6-8 घंटे से अधिक) या अत्यधिक गहरा पीला होना",
                    "मुंह का बिल्कुल सूख जाना, आंखें अंदर धंसना और खड़े होने पर चक्कर आना",
                    "लगातार उल्टी होना जिससे पानी भी पेट में न रुके"
                ],
                "hospital_guidance": "यदि मल में खून आए, मरीज बिल्कुल पानी न रोक पा रहा हो, अत्यधिक सुस्त हो जाए या पेशाब बंद हो जाए, तो तुरंत अस्पताल में आईवी ड्रिप (IV Fluids) के लिए जाएं।",
                "recovery_timeline": "साधारण फूड पॉइजनिंग और दस्त ओआरएस और तरल पदार्थों से 2 से 4 दिनों में ठीक हो जाते हैं।",
                "specialist_consultation": "यदि दस्त 3 से 5 दिनों में ठीक न हों, बुखार बना रहे या मल में खून आए, तो गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist) या फिजिशियन से परामर्श लें और स्टूल टेस्ट (Stool Routine & Culture) कराएं।",
                "when_to_seek_care": "यदि दस्त 3 दिन से अधिक रहे या डिहाइड्रेशन के लक्षण हों तो तुरंत डॉक्टर को दिखाएं।",
                "recommended_next_step": "तुरंत ओआरएस घोल पीना शुरू करें, बीआरएटी आहार लें और 48-72 घंटे में आराम न होने पर डॉक्टर से परामर्श लें।",
                "sources": ["WHO Diarrhoeal Disease Management", "CDC Foodborne Illness Guidelines"]
            }
        return {
            "summary": "Your symptoms indicate acute gastroenteritis or food poisoning, characterized by hypermotility, enterotoxin-induced fluid loss, and significant dehydration risk.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Infectious Gastroenteritis / Food Poisoning", "confidence": 0.85},
                {"name": "Enteropathogenic Bacterial or Viral Enteritis", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Hypovolemic dehydration and systemic electrolyte depletion",
                "Intestinal mucosal inflammation and enterotoxin excretion",
                "Post-infectious transient lactase deficiency"
            ],
            "self_care": [
                "Drink 200–250 mL of standard WHO-formula Oral Rehydration Salts (ORS) solution slowly after each loose stool episode.",
                "Adopt the BRAT diet: Bananas, white Rice, Applesauce, and plain dry Toast, adding boiled salted potatoes and thin broths.",
                "Strictly avoid dairy products, caffeinated beverages, deep-fried grease, and hyperosmolar sugary drinks.",
                "Practice rigorous hand disinfection with soap and water after each restroom visit.",
                "Avoid anti-motility drugs (like loperamide) if fever or bloody stools are present as they trap pathogens in the lumen."
            ],
            "warning_signs": [
                "Frank blood or mucus in the stool (dysenteric presentation)",
                "Signs of severe dehydration: Anuria (no urination for >6-8 hours), sunken eyes, extreme dry mouth, postural syncope",
                "Intractable emesis preventing oral hydration retention",
                "High spiking fever above 102°F"
            ],
            "hospital_guidance": "Proceed to an emergency hospital urgently if signs of severe dehydration, blood in stools, or inability to retain any fluids orally develop.",
            "recovery_timeline": "Uncomplicated infectious gastroenteritis typically resolves within 2 to 4 days with vigilant oral rehydration.",
            "specialist_consultation": "If diarrhea, nausea, or abdominal cramping fails to improve within 3 to 5 days, consult a Gastroenterologist or Internal Medicine Physician for a comprehensive Stool Routine & Culture examination.",
            "when_to_seek_care": "Consult an Internal Medicine Physician if diarrhea persists beyond 3 days.",
            "recommended_next_step": "Initiate aggressive ORS rehydration, follow a bland BRAT diet, and seek medical care if symptoms persist past 72 hours.",
            "sources": ["WHO Guidelines on Diarrhoea", "American College of Gastroenterology (ACG)"]
        }

    # Constipation & Piles / Hemorrhoids
    if any(k in m for k in ["constipat", "hard stool", "piles", "hemorrhoid", "fissure", "कब्ज", "बवासीर", "पाइल्स", "कड़ा मल"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण कब्ज (Constipation) या बवासीर/पाइल्स (Hemorrhoids) के संकेत देते हैं, जिसमें मल त्याग में कठिनाई, कठोर मल और गुदा क्षेत्र में दर्द या सूजन होती है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "क्रोनिक या एक्यूट कब्ज (Constipation)", "confidence": 0.85},
                    {"name": "बवासीर / पाइल्स (Internal / External Hemorrhoids)", "confidence": 0.70},
                    {"name": "एनल फिशर (Anal Fissure)", "confidence": 0.55}
                ],
                "possible_concerns": [
                    "आहार में फाइबर और पानी की कमी से मल का सूखना",
                    "मल त्याग के दौरान अत्यधिक जोर लगाने से नसों में सूजन",
                    "गुदा मार्ग में खिंचाव या कट (Fissure)"
                ],
                "self_care": [
                    "आहार में उच्च फाइबर (Fiber) युक्त खाद्य पदार्थ शामिल करें: हरी पत्तेदार सब्जियां, ओट्स, साबुत अनाज, पपीता और अमरूद।",
                    "दिन भर में कम से कम 3 से 4 लीटर पानी और तरल पदार्थ पिएं।",
                    "रात को सोने से पहले गुनगुने दूध में 1-2 चम्मच इसबगोल की भूसी (Psyllium Husk) लें।",
                    "दिन में 2 बार 15 मिनट के लिए गुनगुने पानी के टब में बैठें (Sitz Bath); यह दर्द और सूजन को तुरंत कम करता है।",
                    "शौचालय में अधिक समय तक न बैठें और मल त्याग के समय अत्यधिक जोर लगाने से बचें।"
                ],
                "warning_signs": [
                    "मल के साथ भारी मात्रा में ताजा खून आना",
                    "गुदा क्षेत्र में असहनीय दर्द और कठोर गांठ (Thrombosed Hemorrhoid)",
                    "कब्ज के साथ लगातार उल्टी और पेट का फूलना"
                ],
                "hospital_guidance": "यदि मल त्याग के साथ अत्यधिक खून बहे या असहनीय गांठ और तेज दर्द हो, तो तुरंत अस्पताल में सर्जन या प्रोक्टोलॉजिस्ट से मिलें।",
                "recovery_timeline": "फाइबर, भरपूर पानी और सिट्ज़ बाथ से कब्ज और शुरुआती बवासीर 1 से 2 सप्ताह में काफी सुधर जाते हैं।",
                "specialist_consultation": "यदि कब्ज, दर्द या रक्तस्राव 2 से 3 सप्ताह में ठीक न हो, तो कोलोरेक्टल सर्जन (Colorectal Surgeon / Proctologist) या गैस्ट्रोएंटेरोलॉजिस्ट से एनोस्कोपी जांच के लिए परामर्श लें।",
                "when_to_seek_care": "यदि मल में खून आए या 2 सप्ताह में सुधार न हो तो डॉक्टर को दिखाएं।",
                "recommended_next_step": "इसबगोल भूसी लें, दिन में 3 लीटर पानी पिएं, सिट्ज़ बाथ लें और 2 सप्ताह में ठीक न होने पर विशेषज्ञ डॉक्टर से मिलें।",
                "sources": ["American Society of Colon and Rectal Surgeons (ASCRS)", "ICMR Gastro Guidelines"]
            }
        return {
            "summary": "Your query points to constipation or hemorrhoidal disease (piles), resulting from low dietary fiber, colonic dysmotility, and excessive pelvic straining.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute or Chronic Constipation", "confidence": 0.85},
                {"name": "Internal / External Hemorrhoids (Piles)", "confidence": 0.70},
                {"name": "Anal Fissure from hard stool passage", "confidence": 0.55}
            ],
            "possible_concerns": [
                "Delayed colonic transit time and fecal impaction",
                "Engorgement and thrombosis of hemorrhoidal venous plexuses",
                "Anal mucosal micro-tears resulting in post-defecation burning"
            ],
            "self_care": [
                "Increase daily dietary fiber intake to 25–35 grams: legumes, oats, flaxseeds, prunes, papaya, and leafy vegetables.",
                "Drink 3 to 4 liters of clean water daily to soften stool consistency.",
                "Take 1 to 2 tablespoons of Psyllium Husk (Isabgol) in warm water or milk at bedtime.",
                "Take a warm Sitz bath (sitting in a tub of warm water for 15 minutes) twice daily to relax the internal anal sphincter.",
                "Never delay the urge to defecate and avoid prolonged sitting or straining on the commode."
            ],
            "warning_signs": [
                "Significant, dripping rectal bleeding during bowel movements",
                "Severe, exquisite perianal pain associated with a hard, bluish lump (thrombosed external pile)",
                "Complete absence of bowel movements and flatus accompanied by abdominal distension"
            ],
            "hospital_guidance": "Seek urgent hospital evaluation if rectal bleeding is heavy, or if severe acute perianal pain and firm swelling develop.",
            "recovery_timeline": "Functional constipation and mild hemorrhoids typically improve within 1 to 2 weeks of high-fiber intake and hydration.",
            "specialist_consultation": "If constipation, bleeding, or anal pain does not cure or resolve within 2 to 3 weeks, consult a Colorectal Surgeon (Proctologist) or Gastroenterologist for proctoscopy or colonoscopy.",
            "when_to_seek_care": "Consult a Proctologist or Gastroenterologist if bleeding occurs or constipation persists past 2-3 weeks.",
            "recommended_next_step": "Incorporate psyllium fiber, increase fluid intake, use warm Sitz baths, and schedule a specialist consult if bleeding recurs.",
            "sources": ["American Gastroenterological Association (AGA)", "ASCRS Clinical Practice Guidelines"]
        }

    # Jaundice / Hepatitis / Liver
    if any(k in m for k in ["jaundice", "liver", "hepatitis", "bilirubin", "yellow eyes", "yellow urine", "पीलिया", "लिवर", "हेपेटाइटिस", "बिलीरुबिन"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण पीलिया (Jaundice) या यकृत (Liver) की सूजन/हेपेटाइटिस की ओर संकेत करते हैं, जिसमें रक्त में बिलीरुबिन बढ़ने से आंखें और त्वचा पीली हो जाती हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट वायरल हेपेटाइटिस (Hepatitis A / E / B)", "confidence": 0.82},
                    {"name": "अवरोधक पीलिया (Obstructive Jaundice / Gallstones)", "confidence": 0.65},
                    {"name": "ड्रग-इंड्यूस्ड या एल्कोहलिक हेपेटाइटिस", "confidence": 0.50}
                ],
                "possible_concerns": [
                    "रक्त में बिलीरुबिन का उच्च स्तर (Hyperbilirubinemia)",
                    "लिवर कोशिकाओं में सूजन और एंजाइम (SGOT/SGPT) में वृद्धि",
                    "पाचन और पित्त प्रवाह में रुकावट"
                ],
                "self_care": [
                    "पूर्ण विश्राम करें; लिवर के ठीक होने के लिए शारीरिक आराम अत्यंत आवश्यक है।",
                    "हल्का, उबला हुआ और आसानी से पचने वाला कार्बोहाइड्रेट युक्त भोजन लें (जैसे उबले चावल, दलिया, गन्ने का ताजा स्वच्छ रस, ग्लूकोज पानी)।",
                    "तैलीय, घी, मक्खन, गहरे तले हुए खाद्य पदार्थ और सभी प्रकार के शराब/अल्कोहल से 100% परहेज करें।",
                    "केवल उबला हुआ पानी पिएं और बाहर के कटे फल या असुरक्षित भोजन से बचें।",
                    "बिना डॉक्टर की सलाह के कोई भी गैर-जरूरी दवाइयां या पैरासिटामोल की भारी खुराक न लें।"
                ],
                "warning_signs": [
                    "अत्यधिक गहरा पीला पेशाब और मिट्टी के रंग का सफेद मल (Clay-colored stool)",
                    "पेट के दाहिने ऊपरी हिस्से में तेज दर्द",
                    "मानसिक भ्रम, नींद में उलटफेर या अत्यधिक सुस्ती (Hepatic Encephalopathy)"
                ],
                "hospital_guidance": "यदि पीलिया के साथ अत्यधिक भ्रम, बेहोशी, पेट में पानी भरने जैसी सूजन या लगातार उल्टियां हों, तो तुरंत अस्पताल में भर्ती हों।",
                "recovery_timeline": "वायरल हेपेटाइटिस (A या E) उचित विश्राम और आहार से सामान्यतः 2 से 4 सप्ताह में सुधरता है।",
                "specialist_consultation": "पीलिया के लक्षण दिखते ही गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist / Hepatologist) से परामर्श लें और लिवर फंक्शन टेस्ट (LFT), वायरल मार्कर (Hepatitis Panel) और पेट का अल्ट्रासाउंड (Ultrasound Abdomen) कराएं।",
                "when_to_seek_care": "आंखों में पीलापन दिखते ही तुरंत लिवर टेस्ट (LFT) कराएं।",
                "recommended_next_step": "तुरंत LFT ब्लड टेस्ट और हेपेटाइटिस पैनल कराएं, पूर्ण विश्राम करें और हेपेटोलॉजिस्ट से परामर्श लें।",
                "sources": ["WHO Guidelines on Hepatitis", "Indian National Association for Study of the Liver (INASL)"]
            }
        return {
            "summary": "Your clinical query indicates jaundice (hyperbilirubinemia) or hepatic inflammation (hepatitis), producing scleral icterus and elevated serum transaminases.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Viral Hepatitis (Hepatitis A / E / B)", "confidence": 0.82},
                {"name": "Obstructive Biliary Jaundice (Choledocholithiasis)", "confidence": 0.65},
                {"name": "Drug-Induced Liver Injury (DILI)", "confidence": 0.50}
            ],
            "possible_concerns": [
                "Elevated unconjugated / conjugated bilirubin in circulation",
                "Hepatocellular necrosis with SGPT/SGOT derangement",
                "Impaired hepatic detoxification and synthetic function"
            ],
            "self_care": [
                "Maintain complete physical rest; bed rest directly supports hepatic parenchymal regeneration.",
                "Consume easily assimilable carbohydrate-rich meals: rice gruel, boiled potatoes, fresh sugarcane juice from hygienic sources, and glucose water.",
                "Strictly eliminate dietary fats, oils, butter, and all forms of alcohol.",
                "Drink strictly boiled or certified sterile water to prevent enterically transmitted viral pathogens.",
                "Avoid unnecessary hepatotoxic drugs, including excessive acetaminophen (paracetamol) and unverified supplements."
            ],
            "warning_signs": [
                "Clay-colored (acholic) pale stools with dark tea-colored urine",
                "Right upper quadrant abdominal rigidity and pain",
                "Cognitive slowing, altered sleep-wake cycle, or flapping tremor (asterixis) signaling hepatic encephalopathy"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if altered mental status, extreme drowsiness, severe abdominal swelling, or intractable vomiting arises.",
            "recovery_timeline": "Uncomplicated acute viral hepatitis typically resolves over 2 to 4 weeks with supportive hepatic rest.",
            "specialist_consultation": "Consult a Gastroenterologist or Hepatologist immediately for a Comprehensive Liver Function Test (LFT), Viral Hepatitis Serology (Anti-HAV, HBsAg, Anti-HCV, Anti-HEV), and Abdominal Ultrasound.",
            "when_to_seek_care": "Consult a Hepatologist immediately upon noticing scleral yellowing.",
            "recommended_next_step": "Obtain an immediate Liver Function Test (LFT) and abdominal ultrasound, rest completely, and consult a Hepatologist.",
            "sources": ["American Association for the Study of Liver Diseases (AASLD)", "WHO Hepatitis Surveillance"]
        }

    # --------------------------------------------------------------------------
    # GROUP 5: NEUROLOGICAL & HEADACHES
    # --------------------------------------------------------------------------

    # Migraine & Headaches
    if any(k in m for k in ["headache", "migraine", "temple pain", "head throbbing", "सिरदर्द", "माइग्रेन", "सिर में दर्द", "आधा सीसी"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण माइग्रेन (Migraine) या तेज सिरदर्द के हैं, जो अक्सर सिर के एक तरफ धड़कते हुए दर्द, प्रकाश/ध्वनि से संवेदनशीलता और जी मिचलाने के साथ होता है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "माइग्रेन सिरदर्द (Migraine with/without Aura)", "confidence": 0.85},
                    {"name": "तनाव सिरदर्द (Tension-Type Headache)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "मस्तिष्क की रक्त वाहिकाओं में न्यूरोवैस्कुलर संवेदनशीलता",
                    "ट्रिगेमिनल तंत्रिका की अति-सक्रियता",
                    "नींद की कमी, तनाव या स्क्रीन टाइम का प्रभाव"
                ],
                "self_care": [
                    "एक शांत, पूरी तरह अंधेरे और ठंडे कमरे में आराम से लेटें और आंखें बंद करें।",
                    "माथे और गर्दन के पिछले हिस्से पर ठंडे पानी की पट्टी या आइस पैक (Ice Pack) रखें।",
                    "निर्जलीकरण से बचने के लिए तुरंत 1-2 गिलास गुनगुना पानी पिएं।",
                    "स्मार्टफोन, टीवी, तेज आवाज, परफ्यूम और कंप्यूटर स्क्रीन से तुरंत दूर हो जाएं।",
                    "सिर और गर्दन की मांसपेशियों की उंगलियों से हल्के दबाव के साथ मालिश करें।"
                ],
                "warning_signs": [
                    "जीवन का सबसे तेज, अचानक बिजली कड़कने जैसा सिरदर्द (Thunderclap Headache)",
                    "सिरदर्द के साथ तेज बुखार, गर्दन में अकड़न और उल्टी होना",
                    "दृष्टि का अचानक धुंधला होना, बोलने में लड़खड़ाहट या शरीर के एक तरफ कमजोरी",
                    "सिर पर किसी हालिया चोट के बाद सिरदर्द का बढ़ना"
                ],
                "hospital_guidance": "यदि अचानक बिजली जैसा असहनीय तेज सिरदर्द हो, गर्दन अकड़ जाए या हाथ-पैर में कमजोरी/सुन्नता आए, तो बिना देरी तुरंत इमरजेंसी अस्पताल जाएं।",
                "recovery_timeline": "माइग्रेन का एक्यूट दौरा उचित आराम और अंधेरे कमरे में 4 से 24 घंटों में शांत हो जाता है।",
                "specialist_consultation": "यदि माइग्रेन या सिरदर्द महीने में 3-4 बार से अधिक हो, या 3 से 5 दिनों में ठीक न हो, तो न्यूरोलॉजिस्ट (Neurologist / तंत्रिका रोग विशेषज्ञ) से परामर्श लें ताकि एमआरआई (Brain MRI) या प्रिवेंटिव दवाएं शुरू की जा सकें।",
                "when_to_seek_care": "यदि सिरदर्द हफ्ते में कई बार हो तो न्यूरोलॉजिस्ट को दिखाएं।",
                "recommended_next_step": "अंधेरे कमरे में आराम करें, माथे पर ठंडा पैक लगाएं, पानी पिएं और बार-बार होने पर न्यूरोलॉजिस्ट से मिलें।",
                "sources": ["International Headache Society (IHS)", "American Migraine Foundation"]
            }
        return {
            "summary": "Your clinical query indicates migraine cephalalgia or severe tension headache, involving neurovascular trigeminovascular pathway activation.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Migraine Cephalalgia (with/without aura)", "confidence": 0.85},
                {"name": "Tension-Type Headache (Episodic / Chronic)", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Neurovascular trigeminovascular sensitization and vasodilation",
                "Cortical spreading depression with photophobia and phonophobia",
                "Cervicocranial muscular contraction and sleep debt triggers"
            ],
            "self_care": [
                "Retire immediately to a dark, quiet, climate-controlled room and rest with eyes closed.",
                "Apply a cold gel pack or ice wrapped in a towel across the forehead and suboccipital neck.",
                "Hydrate promptly with 500 mL of room-temperature water or electrolyte fluid.",
                "Strictly eliminate digital screens, fluorescent lighting, and loud acoustics.",
                "Apply gentle circular acupressure to the temporalis muscles and base of the skull."
            ],
            "warning_signs": [
                "Sudden peak-intensity 'Thunderclap' headache reaching maximum severity in seconds",
                "Headache accompanied by high fever, severe neck rigidity, and confusion (meningitis alert)",
                "Focal neurological deficits: unilateral weakness, visual field loss, or speech slurring",
                "New headache onset following blunt cranial trauma"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if you experience a thunderclap headache, stiff neck with fever, or sudden vision loss.",
            "recovery_timeline": "Acute migraine episodes typically subside within 4 to 24 hours with rest in a darkened room.",
            "specialist_consultation": "If headache attacks recur more than 3 to 4 times per month, or fail to resolve within 3 to 5 days, consult a Neurologist for brain neuroimaging (MRI/CT) and preventive prophylactic medication.",
            "when_to_seek_care": "Consult a Neurologist if headaches recur frequently or fail to respond to standard care.",
            "recommended_next_step": "Rest in a dark quiet room, apply cold compresses, drink water, and see a Neurologist if episodes are recurrent.",
            "sources": ["International Headache Society (ICHD-3)", "American Headache Society (AHS)"]
        }

    # --------------------------------------------------------------------------
    # GROUP 6: METABOLIC & CARDIOVASCULAR (CHRONIC MANAGEMENT)
    # --------------------------------------------------------------------------

    # Diabetes / High Blood Sugar
    if any(k in m for k in ["diabet", "sugar", "glucose", "insulin", "मधुमेह", "शुगर", "डायबिटीज", "ग्लूकोज"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से मधुमेह (Diabetes Mellitus) या रक्त शर्करा (Blood Sugar) के असंतुलन के संकेत मिलते हैं, जिसमें अग्न्याशय द्वारा इंसुलिन की कमी या इंसुलिन प्रतिरोध होता है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "टाइप 2 डायबिटीज मेलिटस (Type 2 Diabetes Mellitus)", "confidence": 0.88},
                    {"name": "प्री-डायबिटीज / इंसुलिन रेजिस्टेंस", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "रक्त में ग्लूकोज का उच्च स्तर (Hyperglycemia)",
                    "अत्यधिक प्यास, बार-बार पेशाब और थकान",
                    "दीर्घकालिक हृदय, गुर्दे और आंखों के स्वास्थ्य पर प्रभाव"
                ],
                "self_care": [
                    "ग्लूकोमीटर से अपनी फास्टिंग (Fasting) और खाने के 2 घंटे बाद (PP) की शुगर नियमित मापें और डायरी में लिखें।",
                    "चीनी, गुड़, कोल्ड ड्रिंक्स, मैदा, मिठाई और अत्यधिक आलू/चावल से पूरी तरह परहेज करें।",
                    "आहार में फाइबर बढ़ाएं: मेथी दाना, जामुन, करेला, हरी पत्तेदार सब्जियां, चना और ओट्स शामिल करें।",
                    "प्रतिदिन कम से कम 30 से 45 मिनट तेज गति से पैदल चलें (Brisk Walking)।",
                    "पैरों की स्वच्छता का विशेष ध्यान रखें; किसी भी छोटे घाव या चोट को नजरअंदाज न करें।"
                ],
                "warning_signs": [
                    "रक्त शर्करा का 300 mg/dL से अधिक होना या पेशाब में कीटोन आना (Diabetic Ketoacidosis)",
                    "रक्त शर्करा का 70 mg/dL से कम होना (Hypoglycemia): कंपकंपी, पसीना, भ्रम और चक्कर",
                    "सांस में फलों जैसी गंध (Fruity breath) और अत्यधिक उल्टियां"
                ],
                "hospital_guidance": "यदि शुगर 350 mg/dL से अधिक हो जाए या 60 mg/dL से कम होकर मरीज बेहोश होने लगे, तो तुरंत आपातकालीन अस्पताल जाएं।",
                "recovery_timeline": "मधुमेह एक दीर्घकालिक स्थिति है; नियमित दवा, आहार और व्यायाम से ब्लड शुगर 2 से 4 सप्ताह में स्थिर हो जाती है।",
                "specialist_consultation": "यदि आपकी फास्टिंग शुगर 130 mg/dL या पीपी शुगर 180 mg/dL से अधिक बनी रहे, तो एंडोक्रिनोलॉजिस्ट (Endocrinologist / मधुमेह विशेषज्ञ) या डायबिटोलॉजिस्ट से परामर्श लें और HbA1c टेस्ट कराएं।",
                "when_to_seek_care": "HbA1c जांच और दवा एडजस्टमेंट के लिए एंडोक्रिनोलॉजिस्ट से मिलें।",
                "recommended_next_step": "फास्टिंग और पीपी शुगर नापें, मीठा बंद करें, 40 मिनट पैदल चलें और एंडोक्रिनोलॉजिस्ट से HbA1c जांच के साथ परामर्श लें।",
                "sources": ["American Diabetes Association (ADA Standards of Care)", "ICMR Guidelines for Type 2 Diabetes"]
            }
        return {
            "summary": "Your query relates to Diabetes Mellitus or glycemic dysregulation, involving peripheral insulin resistance or pancreatic beta-cell secretory deficiency.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Type 2 Diabetes Mellitus (Hyperglycemia)", "confidence": 0.88},
                {"name": "Impaired Fasting Glucose / Metabolic Syndrome", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Elevated fasting and postprandial serum glucose concentrations",
                "Osmotic diuresis causing polyuria, polydipsia, and fatigue",
                "Microvascular and macrovascular end-organ complication risks"
            ],
            "self_care": [
                "Log daily blood glucose values: Fasting (target: 80–130 mg/dL) and 2 hours post-meal (target: <180 mg/dL).",
                "Eliminate refined sugars, high-fructose corn syrups, processed starches, pastries, and sweetened beverages.",
                "Adopt a low-glycemic Mediterranean/whole-food diet rich in non-starchy greens, legumes, and lean proteins.",
                "Engage in at least 150 minutes per week of moderate-intensity aerobic exercise (e.g. brisk walking) plus resistance training.",
                "Inspect feet daily for micro-trauma, blisters, or erythema to prevent diabetic foot complications."
            ],
            "warning_signs": [
                "Acute Hypoglycemia (<70 mg/dL): Diaphoresis, tremors, confusion, palpitations (ingest 15g fast carbs immediately)",
                "Severe Hyperglycemia (>300 mg/dL) with Kussmaul rapid breathing and fruity acetone breath odor (DKA alert)",
                "Non-healing foot ulcers with spreading local cellulitis"
            ],
            "hospital_guidance": "Seek urgent emergency hospitalization if blood sugar drops below 55 mg/dL with altered mental status, or exceeds 350 mg/dL with vomiting and confusion.",
            "recovery_timeline": "Chronic metabolic condition; glycemic stabilization typically takes 2 to 4 weeks of structured lifestyle and pharmacotherapy.",
            "specialist_consultation": "If Fasting Glucose remains >130 mg/dL or postprandial >180 mg/dL, consult an Endocrinologist or Diabetologist for Glycated Hemoglobin (HbA1c), Lipid Profile, and urine microalbumin testing.",
            "when_to_seek_care": "Consult an Endocrinologist for HbA1c evaluation and medication titration.",
            "recommended_next_step": "Test fasting and post-meal glucose, record a 3-day log, eliminate sugar, and schedule an Endocrinologist review.",
            "sources": ["American Diabetes Association (ADA Guidelines)", "International Diabetes Federation (IDF)"]
        }

    # Hypertension / High Blood Pressure
    if any(k in m for k in ["hypertension", "blood pressure", "high bp", "bp high", "हाइपरटेंशन", "रक्तचाप", "बीपी"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से उच्च रक्तचाप (Hypertension / High BP) के संकेत मिलते हैं, जिसमें धमनियों की दीवारों पर रक्त का दबाव सामान्य (120/80 mmHg) से अधिक हो जाता है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "प्राथमिक उच्च रक्तचाप (Essential Hypertension)", "confidence": 0.88},
                    {"name": "तनाव जनित क्षणिक उच्च रक्तचाप", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "धमनियों में संकुचन और हृदय पर अतिरिक्त दबाव",
                    "सिर के पिछले हिस्से में भारीपन और चक्कर",
                    "दीर्घकालिक हृदय, मस्तिष्क और गुर्दे पर प्रभाव"
                ],
                "self_care": [
                    "डिजिटल बीपी मॉनिटर से शांत बैठकर 5 मिनट बाद बीपी नापें और उसका रिकॉर्ड रखें।",
                    "भोजन में नमक (Sodium) की मात्रा तुरंत घटाएं; अचार, पापड़, नमकीन और पैकेज्ड फूड से पूरी तरह बचें।",
                    "DASH आहार अपनाएं: ताजे फल, सब्जियां, पोटैशियम युक्त खाद्य पदार्थ (जैसे केला, नारियल पानी) खाएं।",
                    "तनाव कम करने के लिए गहरी सांस लेने के व्यायाम और रोजाना 30 मिनट हल्की सैर करें।",
                    "धूम्रपान, तंबाकू और शराब का सेवन पूरी तरह बंद करें।"
                ],
                "warning_signs": [
                    "रक्तचाप का 180/120 mmHg से ऊपर जाना (Hypertensive Crisis)",
                    "असहनीय सिरदर्द, सीने में दर्द और सांस फूलना",
                    "आंखों के सामने धुंधलापन या नाक से खून बहना"
                ],
                "hospital_guidance": "यदि बीपी 180/120 से अधिक हो और साथ में सीने में दर्द, सांस की तकलीफ या धुंधलापन हो, तो तुरंत आपातकालीन अस्पताल जाएं।",
                "recovery_timeline": "नमक नियंत्रण, जीवनशैली और दवा से उच्च रक्तचाप 1 से 2 सप्ताह में सामान्य स्तर पर नियंत्रित हो जाता है।",
                "specialist_consultation": "यदि आपका रक्तचाप लगातार 140/90 mmHg से अधिक बना रहे, तो कार्डियोलॉजिस्ट (Cardiologist / हृदय रोग विशेषज्ञ) से परामर्श लें और ईसीजी व लिपिड प्रोफाइल टेस्ट कराएं।",
                "when_to_seek_care": "यदि बीपी 140/90 से ऊपर बना रहे तो कार्डियोलॉजिस्ट से मिलें।",
                "recommended_next_step": "बीपी चेक करें, नमक का सेवन कम करें, प्रतिदिन टहलें और कार्डियोलॉजिस्ट से मिलकर नियमित दवा शुरू करें।",
                "sources": ["American Heart Association (AHA Hypertension Guidelines)", "ICMR Guidelines on Hypertension"]
            }
        return {
            "summary": "Your query relates to arterial hypertension, indicating persistent elevation of systemic vascular resistance above the normal 120/80 mmHg threshold.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Primary (Essential) Systemic Hypertension", "confidence": 0.88},
                {"name": "Stress-Induced Reactive Hypertensive Surge", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Elevated peripheral vascular resistance and left ventricular afterload",
                "Occipital morning fullness and lightheadedness",
                "Long-term cerebrovascular, renal, and retinal microvascular risks"
            ],
            "self_care": [
                "Measure seated resting blood pressure twice daily (morning and evening) after 5 minutes of quiet rest.",
                "Restrict dietary sodium intake strictly to under 2,000 mg (less than 1 teaspoon of table salt) daily.",
                "Adopt the DASH diet rich in potassium, magnesium, whole grains, and leafy vegetables.",
                "Engage in 30 minutes of daily moderate aerobic exercise (brisk walking, swimming, or cycling).",
                "Completely eliminate tobacco products and limit caffeine and alcohol consumption."
            ],
            "warning_signs": [
                "Hypertensive Emergency reading exceeding 180/120 mmHg",
                "Severe occipital headache accompanied by blurred vision or epistaxis (nosebleeds)",
                "Acute chest pain, dyspnea, or altered neurological status"
            ],
            "hospital_guidance": "Proceed to an emergency medical room immediately if your blood pressure exceeds 180/120 mmHg or is accompanied by chest tightness, headache, or visual disturbances.",
            "recovery_timeline": "With dietary sodium restriction, stress reduction, and antihypertensive medication, blood pressure typically normalizes within 1 to 2 weeks.",
            "specialist_consultation": "If blood pressure consistently exceeds 140/90 mmHg across multiple readings, consult a Cardiologist for a 12-lead ECG, Echocardiogram, and Renal Function tests.",
            "when_to_seek_care": "Consult a Cardiologist if blood pressure readings remain persistently elevated above 140/90 mmHg.",
            "recommended_next_step": "Record a 5-day blood pressure chart, restrict dietary salt, walk daily, and consult a Cardiologist for tailored medical therapy.",
            "sources": ["American College of Cardiology / AHA Guidelines", "European Society of Cardiology (ESC)"]
        }

    # --------------------------------------------------------------------------
    # GROUP 7: ORTHOPEDIC, BONES & JOINTS
    # --------------------------------------------------------------------------

    # Back Pain / Sciatica / Lumbar
    if any(k in m for k in ["back pain", "spine", "sciatica", "lumbar", "disc", "कमर दर्द", "पीठ दर्द", "रीढ़", "साइटिका"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण पीठ/कमर दर्द (Lumbar Strain) या साइटिका (Sciatica) से संबंधित हैं, जिसमें रीढ़ की मांसपेशियों में खिंचाव या नसों पर दबाव के कारण दर्द होता है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट लम्बर मस्कुलोस्केलेटल स्ट्रेन (Lumbar Strain)", "confidence": 0.85},
                    {"name": "साइटिका / स्लिप डिस्क (Lumbar Radiculopathy / Disc Bulge)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "कमर की मांसपेशियों और लिगामेंट में खिंचाव",
                    "साइटिक नर्व (Sciatic Nerve) पर डिस्क का दबाव",
                    "गलत बैठने की मुद्रा (Poor Posture) और भारी वजन उठाना"
                ],
                "self_care": [
                    "शुरुआती 48 घंटों में दर्द वाले स्थान पर 15-20 मिनट के लिए आइस पैक (बर्फ की सिकाई) लगाएं; इसके बाद गर्म पानी की थैली से सिकाई करें।",
                    "लगातार बिस्तर पर लेटे न रहें; हल्की सैर और धीरे-धीरे चलना मांसपेशियों की अकड़न को कम करता है।",
                    "बैठते समय रीढ़ को सीधा रखें और कमर के पीछे छोटा तकिया (Lumbar Support) लगाएं।",
                    "आगे झुकने, भारी सामान उठाने और अचानक झटके से घूमने से पूरी तरह बचें।",
                    "पैरों को मोड़कर करवट से सोएं और घुटनों के बीच एक तकिया रखें।"
                ],
                "warning_signs": [
                    "पेशाब या शौच पर नियंत्रण खोना (Cauda Equina Syndrome - मेडिकल इमरजेंसी)",
                    "पैर में अचानक सुन्नता, कमजोरी या पैर का पंजा न उठ पाना (Foot Drop)",
                    "दर्द का कूल्हों से होते हुए पैर के अंगूठे तक तीव्र करंट की तरह जाना"
                ],
                "hospital_guidance": "यदि कमर दर्द के साथ पेशाब या मल का नियंत्रण खो जाए, या पैरों में अचानक गंभीर सुन्नता आ जाए, तो तुरंत आपातकालीन न्यूरोसर्जरी/ऑर्थोपेडिक अस्पताल जाएं।",
                "recovery_timeline": "सामान्य मस्कुलर कमर दर्द उचित सिकाई, आराम और पोस्चर से 1 से 2 सप्ताह में काफी ठीक हो जाता है।",
                "specialist_consultation": "यदि दर्द 2 से 3 सप्ताह में ठीक न हो, या पैर में झनझनाहट/सुन्नता बढ़ती रहे, तो स्पाइन स्पेशलिस्ट / ऑर्थोपेडिक सर्जन (Orthopedic Spine Surgeon) से परामर्श लें और लम्बर स्पाइन का एमआरआई (MRI Lumbar Spine) कराएं।",
                "when_to_seek_care": "यदि दर्द 2 सप्ताह से अधिक रहे या पैर में सुन्नता हो तो ऑर्थोपेडिक डॉक्टर को दिखाएं।",
                "recommended_next_step": "गर्म सिकाई करें, भारी वजन न उठाएं, पोस्चर ठीक रखें और 2 सप्ताह में सुधार न होने पर ऑर्थोपेडिक सर्जन से एमआरआई जांच के साथ परामर्श लें।",
                "sources": ["North American Spine Society (NASS)", "American Academy of Orthopaedic Surgeons (AAOS)"]
            }
        return {
            "summary": "Your symptoms indicate acute lumbar musculoskeletal strain or lumbar radiculopathy (sciatica), involving paraspinal muscle spasm or nerve root compression.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Lumbar Musculoskeletal Strain", "confidence": 0.85},
                {"name": "Lumbar Radiculopathy / Intervertebral Disc Protrusion (Sciatica)", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Erector spinae muscle spasm and myofascial strain",
                "L4-L5 or L5-S1 disc herniation compressing the sciatic nerve",
                "Postural mechanical loading and core muscular deconditioning"
            ],
            "self_care": [
                "Apply cold therapy for 15 minutes during the first 48 hours, then switch to gentle heating pads to relieve deep muscular spasms.",
                "Avoid prolonged rigid bed rest; gentle walking prevents stiffness and accelerates spinal revascularization.",
                "Maintain ergonomic seated posture with a lumbar support cushion placed behind the lower back curve.",
                "Avoid forward spinal flexion, sudden twisting, and heavy lifting.",
                "Sleep on your side with a pillow placed between your bent knees to maintain neutral spinal alignment."
            ],
            "warning_signs": [
                "Loss of bowel or bladder control / urinary retention (Cauda Equina Syndrome emergency)",
                "Progressive lower extremity motor weakness or inability to dorsiflex the foot (Foot Drop)",
                "Saddle anesthesia (numbness in the groin, buttocks, and inner thighs)"
            ],
            "hospital_guidance": "Seek immediate emergency spine surgery evaluation if urinary or fecal incontinence, groin numbness, or foot drop occurs.",
            "recovery_timeline": "Uncomplicated lumbar muscular strains typically resolve within 1 to 2 weeks with supportive care and ergonomic correction.",
            "specialist_consultation": "If back pain or radiating leg numbness does not cure or improve within 2 to 3 weeks, consult an Orthopedic Spine Surgeon or Neurologist for an MRI of the Lumbar Spine.",
            "when_to_seek_care": "Consult an Orthopedic Surgeon if pain radiates past the knee or persists beyond 2 weeks.",
            "recommended_next_step": "Apply moist heat, avoid lifting weights, maintain neutral posture, and consult an Orthopedic Surgeon if pain persists beyond 2-3 weeks.",
            "sources": ["North American Spine Society (NASS Guidelines)", "American College of Physicians (ACP)"]
        }

    # Joint / Knee Pain / Arthritis / Sprain
    if any(k in m for k in ["joint", "knee", "arthritis", "sprain", "ligament", "ankle", "जोड़ों का दर्द", "घुटने", "गठिया", "मोच", "सूजन"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण जोड़ों के दर्द, घुटने के ऑस्टियोआर्थराइटिस (Osteoarthritis) या मोच (Ligament Sprain) से संबंधित हैं, जिसमें जोड़ों के कार्टिलेज में घिसाव या खिंचाव होता है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "घुटने का ऑस्टियोआर्थराइटिस (Knee Osteoarthritis)", "confidence": 0.82},
                    {"name": "लिगामेंट खिंचाव / मोच (Sprain / Tendonitis)", "confidence": 0.70},
                    {"name": "गठिया / रूमेटाइड आर्थराइटिस", "confidence": 0.45}
                ],
                "possible_concerns": [
                    "जोड़ों के बीच कार्टिलेज और श्लेष द्रव (Synovial fluid) में कमी",
                    "जोड़ के आसपास सूजन, दर्द और जकड़न",
                    "चलने-फिरने और सीढ़ियां चढ़ने में परेशानी"
                ],
                "self_care": [
                    "मोच के लिए R.I.C.E. फॉर्मूला अपनाएं: विश्राम (Rest), बर्फ की सिकाई (Ice), क्रेप बैंडेज (Compression), और जोड़ को ऊंचा रखना (Elevation)।",
                    "क्रोनिक जोड़ों के दर्द में दिन में 2 बार गर्म पानी की सिकाई या तिल के तेल की हल्की मालिश करें।",
                    "जोड़ों पर अनावश्यक दबाव कम करने के लिए वजन नियंत्रित रखें।",
                    "हल्के व्यायाम जैसे तैराकी, साइकलिंग या सीधे पैर उठाने (Straight Leg Raise) के व्यायाम करें।",
                    "भारतीय शैली के शौचालय में बैठने या पालथी मारकर फर्श पर बैठने से बचें।"
                ],
                "warning_signs": [
                    "जोड़ पर पैर का बिल्कुल न टिक पाना या वजन न उठा पाना",
                    "जोड़ का पूरी तरह मुड़ जाना या विकृत दिखाई देना",
                    "जोड़ में अत्यधिक लालिमा, तेज बुखार और गर्म महसूस होना (Septic Arthritis का संकेत)"
                ],
                "hospital_guidance": "यदि चोट के बाद जोड़ में हड्डी टूटने की आवाज आए, विकृति दिखे या वजन बिल्कुल न उठाया जाए, तो तुरंत अस्पताल में एक्स-रे के लिए जाएं।",
                "recovery_timeline": "हल्की मोच 1 से 2 सप्ताह में ठीक हो जाती है; क्रोनिक आर्थराइटिस उचित फिजियोथेरेपी से 3 से 4 सप्ताह में स्थिर हो जाता है।",
                "specialist_consultation": "यदि जोड़ों का दर्द और सूजन 2 से 3 सप्ताह में ठीक न हो, या चलने में निरंतर कठिनाई हो, तो ऑर्थोपेडिक सर्जन (Orthopedic Surgeon / हड्डी रोग विशेषज्ञ) से परामर्श लें और जोड़ का एक्स-रे (X-Ray) कराएं।",
                "when_to_seek_care": "यदि सूजन 2 सप्ताह से अधिक रहे तो ऑर्थोपेडिक डॉक्टर को दिखाएं।",
                "recommended_next_step": "जोड़ को आराम दें, बर्फ/गर्म सिकाई करें, वजन नियंत्रित रखें और 2 सप्ताह में आराम न होने पर ऑर्थोपेडिक विशेषज्ञ से परामर्श लें।",
                "sources": ["American Academy of Orthopaedic Surgeons (AAOS)", "Arthritis Foundation"]
            }
        return {
            "summary": "Your symptoms indicate localized joint arthralgia, knee osteoarthritis, or acute ligamentous sprain involving articular cartilage wear or soft-tissue strain.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Knee Osteoarthritis / Degenerative Joint Disease", "confidence": 0.82},
                {"name": "Ligamentous Sprain / Tendonitis", "confidence": 0.70},
                {"name": "Inflammatory Arthritis / Synovitis", "confidence": 0.45}
            ],
            "possible_concerns": [
                "Degradation of articular hyaline cartilage and joint space narrowing",
                "Synovial capsular effusion and surrounding soft tissue edema",
                "Mechanical weight-bearing pain and functional limitation"
            ],
            "self_care": [
                "For acute sprains, execute the R.I.C.E. protocol: Rest the joint, Ice for 15-20 min every 3 hours, Compress with an elastic bandage, and Elevate above heart level.",
                "For chronic degenerative joint pain, apply moist heat packs twice daily to relax periarticular structures.",
                "Perform non-impact strengthening exercises: quadriceps sets, straight leg raises, and stationary cycling.",
                "Maintain optimal body weight to decrease mechanical compressive loading on the joint.",
                "Avoid deep squatting, aggressive stairs, and uneven surface walking."
            ],
            "warning_signs": [
                "Inability to bear any weight on the affected limb",
                "Visible gross joint deformity, popping sensation, or mechanical joint locking",
                "Hot, erythematous joint with high systemic fever (Septic Arthritis alert)"
            ],
            "hospital_guidance": "Seek urgent hospital evaluation if acute trauma causes inability to bear weight, joint deformity, or intense localized heat with fever.",
            "recovery_timeline": "Mild ligament sprains typically heal over 1 to 2 weeks; chronic arthritic flares stabilize over 3 to 4 weeks with physical therapy.",
            "specialist_consultation": "If joint pain, swelling, or restricted mobility does not resolve within 2 to 3 weeks, consult an Orthopedic Surgeon or Rheumatologist for weight-bearing Radiographs (X-Rays) or MRI.",
            "when_to_seek_care": "Consult an Orthopedic Surgeon if pain or swelling persists beyond 2-3 weeks.",
            "recommended_next_step": "Apply R.I.C.E. principles, avoid heavy joint loading, and schedule an Orthopedic consultation if symptoms persist past 2 weeks.",
            "sources": ["American College of Rheumatology (ACR Guidelines)", "AAOS Clinical Guidance"]
        }

    # --------------------------------------------------------------------------
    # GROUP 8: DERMATOLOGY & SKIN DISEASES
    # --------------------------------------------------------------------------

    # Ringworm / Fungal / Tinea
    if any(k in m for k in ["ringworm", "tinea", "fungal", "दाद", "फंगल"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण टीनिया / दाद (Ringworm / Tinea Corporis) के हैं, जो त्वचा का एक आम फंगल संक्रमण है जिसमें किनारों पर लाल, गोल उभरे हुए छल्ले और खुजली होती है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "टीनिया कॉर्पोरिस / दाद (Tinea Corporis - Fungal Infection)", "confidence": 0.88},
                    {"name": "टीनिया क्रूरिस (Jock Itch)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "त्वचा की ऊपरी परत में डर्मेटोफाइट कवक की वृद्धि",
                    "गोल चकत्ते और सक्रिय लाल किनारों पर तीव्र खुजली",
                    "पसीने और नमी से संक्रमण का फैलना"
                ],
                "self_care": [
                    "प्रभावित त्वचा को हमेशा पूरी तरह साफ और सूखा रखें; नहाने के बाद साफ तौलिए से थपथपाकर सुखाएं।",
                    "ढीले, सूती और हवादार कपड़े पहनें ताकि पसीना न रुके।",
                    "अपने तौलिए, कपड़े, बिस्तर और साबुन को दूसरों के साथ साझा न करें।",
                    "चकत्तों को नाखूनों से न खुजलाएं क्योंकि इससे संक्रमण शरीर के अन्य हिस्सों में फैल सकता है।",
                    "त्वचा विशेषज्ञ की सलाह से उचित एंटीफंगल क्रीम (जैसे Clotrimazole या Terbinafine) का नियमित उपयोग करें।"
                ],
                "warning_signs": [
                    "चकत्तों से मवाद निकलना या पीली पपड़ी जमना (द्वितीयक बैक्टीरियल संक्रमण)",
                    "संक्रमण का तेजी से पूरे शरीर में फैलना",
                    "तेज दर्द, सूजन और बुखार होना"
                ],
                "hospital_guidance": "यदि फंगल संक्रमण में गंभीर मवाद भर जाए, सूजन बहुत बढ़ जाए या तेज बुखार हो, तो तुरंत अस्पताल में त्वचा रोग विभाग में दिखाएं।",
                "recovery_timeline": "उचित एंटीफंगल उपचार से दाद सामान्यतः 2 से 4 सप्ताह में पूरी तरह ठीक हो जाता है।",
                "specialist_consultation": "यदि दाद 2 से 3 सप्ताह के एंटीफंगल उपयोग के बाद भी ठीक न हो, या दोबारा लौट आए, तो त्वचा विशेषज्ञ (Dermatologist / स्किन स्पेशलिस्ट) से KOH टेस्ट और ओरल एंटीफंगल दवा के लिए परामर्श लें।",
                "when_to_seek_care": "यदि चकत्ते 2 सप्ताह में ठीक न हों तो डर्मेटोलॉजिस्ट को दिखाएं।",
                "recommended_next_step": "क्षेत्र को सूखा रखें, ढीले कपड़े पहनें, एंटीफंगल क्रीम लगाएं और 2 सप्ताह में ठीक न होने पर डर्मेटोलॉजिस्ट से मिलें।",
                "sources": ["Indian Association of Dermatologists (IADVL)", "CDC Fungal Diseases Guidelines"]
            }
        return {
            "summary": "Your query points to Tinea Corporis (Ringworm), a superficial dermatophyte fungal infection presenting with annular erythematous plaques and pruritic active borders.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Tinea Corporis (Ringworm / Cutaneous Dermatophytosis)", "confidence": 0.88},
                {"name": "Tinea Cruris (Fungal Groin Infection)", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Epidermal stratum corneum dermatophyte invasion (Trichophyton / Microsporum)",
                "Centrifugal annular spreading with peripheral active scaling and central clearing",
                "Autoinoculation and fomite transmission risk"
            ],
            "self_care": [
                "Keep the affected skin rigorously clean and completely dry; pat dry with dedicated clean towels.",
                "Wear loose-fitting, breathable cotton clothing to minimize friction and sweat accumulation.",
                "Do not share towels, clothing, bed linens, or athletic gear with others.",
                "Refrain from scratching the lesions to prevent secondary bacterial impetiginization and spreading.",
                "Apply recommended topical antifungals (e.g. Terbinafine 1% or Clotrimazole 1%) covering 2 cm beyond the lesion border."
            ],
            "warning_signs": [
                "Development of purulent honey-colored crusts or folliculitis (secondary bacterial superinfection)",
                "Rapid disseminated spreading across multiple body segments",
                "Severe localized erythema, tenderness, and systemic fever"
            ],
            "hospital_guidance": "Seek urgent hospital evaluation if extensive purulent oozing, severe swelling, or high fever accompanies the skin lesions.",
            "recovery_timeline": "Cutaneous ringworm typically resolves within 2 to 4 weeks of consistent topical antifungal therapy.",
            "specialist_consultation": "If the fungal lesions do not cure or clear within 2 to 3 weeks of topical therapy, consult a Dermatologist for a KOH skin scraping preparation and potential oral antifungal therapy (e.g. Itraconazole).",
            "when_to_seek_care": "Consult a Dermatologist if the annular rash persists beyond 2 weeks.",
            "recommended_next_step": "Keep area dry, apply targeted topical antifungal cream for 2-4 weeks, and consult a Dermatologist if unresponsive.",
            "sources": ["American Academy of Dermatology (AAD)", "CDC Fungal Diseases Guidance"]
        }

    # Skin Rash / Allergy / Eczema / Hives
    if any(k in m for k in ["rash", "itch", "skin allergy", "hives", "urticaria", "eczema", "चकत्ता", "खुजली", "त्वचा", "एलर्जी", "पित्ती", "एक्जिमा"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण त्वचा के चकत्तों, एक्जिमा (Eczema) या एलर्जी/पित्ती (Urticaria) से संबंधित हैं, जिसमें त्वचा पर लाली, दाने और तीव्र खुजली होती है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "कॉन्टैक्ट डर्मेटाइटिस / त्वचा एलर्जी (Contact Dermatitis)", "confidence": 0.82},
                    {"name": "एक्यूट अर्टिकेरिया / पित्ती (Acute Urticaria)", "confidence": 0.70},
                    {"name": "एटॉपिक एक्जिमा (Atopic Eczema)", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "हिस्टामाइन रिलीज और त्वचा में एलर्जी की प्रतिक्रिया",
                    "साबुन, डिटर्जेंट, धूल या खाद्य पदार्थों से संवेदनशीलता",
                    "त्वचा की सुरक्षात्मक परत में सूखापन"
                ],
                "self_care": [
                    "संभावित नए साबुन, लोशन, परफ्यूम, डिटर्जेंट या आभूषणों का संपर्क तुरंत बंद करें।",
                    "खुजली और लाली वाले स्थान पर दिन में 2 बार शुद्ध नारियल तेल, कैलामाइन लोशन या मॉइस्चराइजर लगाएं।",
                    "गुनगुने पानी से नहाएं (बहुत गर्म पानी से न नहाएं) और सौम्य ग्लिसरीन साबुन का उपयोग करें।",
                    "नाखूनों से बिल्कुल न खुजलाएं; ठंडे पानी की पट्टी रखने से खुजली में तुरंत राहत मिलती है।",
                    "ढीले और मुलायम सूती कपड़े पहनें।"
                ],
                "warning_signs": [
                    "सांस लेने में अचानक कठिनाई, गले में घबराहट या सीटी की आवाज (एनाफिलेक्सिस - अति-आपातकाल)",
                    "होंठों, जीभ, चेहरे या पलकों पर अचानक भारी सूजन (Angioedema)",
                    "चकत्तों के साथ तेज बुखार या त्वचा का छिलना"
                ],
                "hospital_guidance": "यदि त्वचा की एलर्जी के साथ सांस फूलने लगे, होंठों या चेहरे पर सूजन आ जाए या चक्कर आने लगे, तो बिना एक सेकंड गंवाए तुरंत नजदीकी आपातकालीन अस्पताल जाएं।",
                "recovery_timeline": "हल्की एलर्जी और पित्ती उचित देखभाल और एंटीहिस्टामाइन से 3 से 7 दिनों में शांत हो जाती है।",
                "specialist_consultation": "यदि त्वचा की खुजली, चकत्ते या एक्जिमा 1 से 2 सप्ताह में ठीक न हों और लगातार बढ़ते रहें, तो त्वचा विशेषज्ञ (Dermatologist / स्किन डॉक्टर) से परामर्श लें।",
                "when_to_seek_care": "यदि चकत्ते 1-2 सप्ताह से अधिक रहें तो डर्मेटोलॉजिस्ट को दिखाएं।",
                "recommended_next_step": "कैलामाइन लोशन लगाएं, नए साबुन-डिटर्जेंट से बचें, ठंडी सिकाई करें और 1 सप्ताह में ठीक न होने पर त्वचा विशेषज्ञ से परामर्श लें।",
                "sources": ["Indian Association of Dermatologists (IADVL)", "American Academy of Dermatology (AAD)"]
            }
        return {
            "summary": "Your symptoms indicate acute cutaneous allergy, contact dermatitis, or urticaria (hives), driven by mast cell histamine degranulation.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Urticaria / Cutaneous Allergic Reaction", "confidence": 0.82},
                {"name": "Contact Dermatitis (Allergic / Irritant)", "confidence": 0.70},
                {"name": "Atopic Dermatitis Flare", "confidence": 0.60}
            ],
            "possible_concerns": [
                "Epidermal and dermal histamine-mediated vascular permeabilization",
                "Sensitization to topical detergents, cosmetics, synthetic dyes, or allergens",
                "Stratum corneum epidermal barrier disruption"
            ],
            "self_care": [
                "Immediately discontinue potential trigger soaps, fragrances, synthetic laundry detergents, and new topicals.",
                "Apply calamine lotion or ceramide-rich fragrance-free barrier creams twice daily to soothe irritated skin.",
                "Bathe in lukewarm water using syndet soap-free cleansers; avoid prolonged hot showers.",
                "Apply cool damp compresses to pruritic areas to blunt itch transmission without scratching.",
                "Wear loose, smooth 100% cotton garments to minimize mechanical friction."
            ],
            "warning_signs": [
                "Signs of Anaphylaxis: Acute dyspnea, wheezing, throat tightness, or stridor",
                "Facial angioedema: Rapid swelling of lips, tongue, periorbital tissues, or uvula",
                "Blistering rash covering >30% body surface area or cutaneous sloughing"
            ],
            "hospital_guidance": "Proceed to an emergency hospital room immediately if facial swelling, lip edema, or breathing difficulty occurs.",
            "recovery_timeline": "Acute allergic urticarial reactions typically subside within 3 to 7 days once triggers are identified and removed.",
            "specialist_consultation": "If skin eruptions, severe pruritus, or eczematous plaques fail to resolve within 1 to 2 weeks, consult a Dermatologist or Allergist for skin patch testing and targeted topical therapy.",
            "when_to_seek_care": "Consult a Dermatologist if rash persists beyond 1-2 weeks.",
            "recommended_next_step": "Apply soothing calamine lotion, avoid suspected allergens, use cool compresses, and consult a Dermatologist if unresolved within 1 week.",
            "sources": ["American Academy of Dermatology (AAD Guidelines)", "World Allergy Organization (WAO)"]
        }

    # --------------------------------------------------------------------------
    # GROUP 9: DENTAL & ENT
    # --------------------------------------------------------------------------

    # Toothache / Dental
    if any(k in m for k in ["tooth", "teeth", "dental", "gum", "cavity", "toothache", "दांत", "मसूड़े", "दाढ़", "दांत दर्द"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण दांत के दर्द (Toothache), कैविटी (Dental Caries) या मसूड़ों के संक्रमण (Pulpitis/Gingivitis) के हैं, जिसमें दांत की नस या मसूड़े में सूजन होती है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "डेंटल कैविटी और पल्पाइटिस (Dental Caries / Acute Pulpitis)", "confidence": 0.88},
                    {"name": "मसूड़ों का संक्रमण / जिंजिवाइटिस (Gingivitis / Periodontitis)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "दांत के इनेमल का टूटना और तंत्रिका तक बैक्टीरिया का पहुंचना",
                    "मसूड़ों में सूजन और रक्तस्राव",
                    "दांत की जड़ में फोड़ा (Periapical Abscess) का जोखिम"
                ],
                "self_care": [
                    "गुनगुने पानी में आधा चम्मच नमक मिलाकर दिन में 3-4 बार हल्के कुल्ले करें।",
                    "दर्द वाले दांत पर थोड़ा सा लौंग का तेल (Clove Oil) रुई के फाहे से लगाएं; यह दर्द को तुरंत सुन्न करने में मदद करता है।",
                    "बहुत ठंडा, बहुत गर्म या अत्यधिक मीठा खाने-पीने से बचें।",
                    "दिन में दो बार नरम ब्रिसल वाले टूथब्रश से धीरे-धीरे ब्रश करें।",
                    "दर्द वाले हिस्से से कठोर चीजें चबाने से बचें।"
                ],
                "warning_signs": [
                    "गाल, जबड़े या गर्दन पर तेजी से फैलती हुई सूजन",
                    "दांत से मवाद का रिसाव और तेज बुखार",
                    "मुंह खोलने या निगलने में गंभीर कठिनाई"
                ],
                "hospital_guidance": "यदि जबड़े या चेहरे पर तेज सूजन आ जाए, आंख तक सूजन पहुंचे या मुंह खोलने में असमर्थता हो, तो तुरंत अस्पताल में मैक्सिलोफेशियल / डेंटल इमरजेंसी में जाएं।",
                "recovery_timeline": "लौंग का तेल और नमक पानी अस्थायी राहत देते हैं; दांत का स्थायी इलाज डेंटिस्ट द्वारा 1 से 2 सिटिंग में होता है।",
                "specialist_consultation": "यदि दांत का दर्द 48 से 72 घंटों (2-3 दिन) में ठीक न हो, तो डेंटिस्ट (Dentist / Endodontist) से परामर्श लें ताकि एक्स-रे (IOPA X-Ray) करके फिलिंग या रूट कैनाल (RCT) उपचार किया जा सके।",
                "when_to_seek_care": "यदि दर्द 2-3 दिन से अधिक रहे तो डेंटिस्ट से मिलें।",
                "recommended_next_step": "नमक पानी से कुल्ला करें, लौंग का तेल लगाएं और स्थायी इलाज के लिए डेंटिस्ट से तुरंत अपॉइंटमेंट लें।",
                "sources": ["Indian Dental Association (IDA)", "American Dental Association (ADA)"]
            }
        return {
            "summary": "Your query points to dental pulpitis, deep caries, or periodontal inflammation involving pulp nerve exposure or periapical tissue irritation.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Dental Caries with Acute Reversible/Irreversible Pulpitis", "confidence": 0.88},
                {"name": "Periodontal Abscess / Gingival Inflammation", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Bacterial invasion of dentinal tubules into the vascular dental pulp",
                "Gingival pocket infection and alveolar bone sensitivity",
                "Periapical abscess formation potential"
            ],
            "self_care": [
                "Rinse the oral cavity with warm saline water (1/2 tsp salt in warm water) for 60 seconds after meals.",
                "Apply a small drop of pure clove oil (eugenol) on a cotton pellet directly to the symptomatic tooth for temporary analgesic effect.",
                "Avoid extreme thermal triggers: ice-cold liquids, steaming hot food, and refined sugars.",
                "Brush teeth gently twice daily using a soft-bristled toothbrush and fluoride toothpaste.",
                "Avoid chewing firm or abrasive food items on the affected side."
            ],
            "warning_signs": [
                "Facial, cheek, or submandibular space swelling (Ludwig's angina risk)",
                "Purulent discharge with persistent high fever",
                "Trismus (severe inability to open the mouth or swallow saliva)"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if facial swelling spreads to the jaw, neck, or eye, or if swallowing becomes obstructed.",
            "recovery_timeline": "Topical remedies offer temporary relief for 24-48 hours; definitive resolution requires clinical dental intervention.",
            "specialist_consultation": "If dental pain does not cure or resolve within 48 to 72 hours, consult a Dentist or Endodontist for a periapical dental radiograph (X-Ray), restorative filling, or Root Canal Therapy (RCT).",
            "when_to_seek_care": "Consult a Dentist within 48-72 hours for diagnostic evaluation.",
            "recommended_next_step": "Perform warm salt water rinses, apply clove oil, and book a consultation with a Dentist for definitive dental treatment.",
            "sources": ["American Dental Association (ADA Guidelines)", "British Dental Association (BDA)"]
        }

    # Eye Infection / Conjunctivitis / Pink Eye
    if any(k in m for k in ["eye", "conjunctiv", "pink eye", "stye", "आंख", "नेत्र", "आंख आना", "आंख में दर्द", "आंख लाल"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण कंजंक्टिवाइटिस (Conjunctivitis / Pink Eye) या आंख के संक्रमण के हैं, जिसमें आंख की झिल्ली में लाली, जलन, पानी आना या चिपचिपा स्राव होता है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट कंजंक्टिवाइटिस (Acute Viral/Bacterial Pink Eye)", "confidence": 0.85},
                    {"name": "एलर्जिक कंजंक्टिवाइटिस या आई स्ट्रेन", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "कंजंक्टिवा झिल्ली में वायरल या बैक्टीरियल सूजन",
                    "आंखों में पानी, खुजली और चिपचिपा स्राव",
                    "संक्रमण का एक आंख से दूसरी आंख में फैलना"
                ],
                "self_care": [
                    "आंखों को साफ उबले हुए ठंडे पानी से दिन में 2-3 बार धीरे-धीरे धोएं।",
                    "आंखों को उंगलियों से बिल्कुल न मलें या रगड़ें नहीं।",
                    "साफ कॉटन पैड को ठंडे पानी में भिगोकर बंद पलकों पर रखें (Cold Compress)।",
                    "कांटेक्ट लेंस का उपयोग तुरंत बंद करें और चश्मा पहनें।",
                    "अपना तौलिया, रुमाल और तकिया अलग रखें ताकि परिवार के अन्य सदस्यों में न फैले।"
                ],
                "warning_signs": [
                    "दृष्टि में अचानक कमी या धुंधलापन (Vision Loss / Blurring)",
                    "आंख में असहनीय तेज दर्द और प्रकाश के प्रति अत्यधिक संवेदनशीलता (Photophobia)",
                    "पुतली पर सफेद या पीला धब्बा दिखाई देना (Corneal Ulcer का संकेत)"
                ],
                "hospital_guidance": "यदि आंख में अत्यधिक तेज दर्द हो, देखने में परेशानी हो या पुतली पर कोई धब्बा दिखे, तो तुरंत नेत्र अस्पताल के आपातकालीन वार्ड में जाएं।",
                "recovery_timeline": "वायरल कंजंक्टिवाइटिस सामान्यतः उचित स्वच्छता और ठंडी सिकाई से 5 से 7 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि आंखों की लाली, दर्द या पीला स्राव 3 से 5 दिनों में ठीक न हो, तो नेत्र विशेषज्ञ (Ophthalmologist / आई स्पेशलिस्ट) से परामर्श लें ताकि एंटीबायोटिक या एंटीएलर्जिक आई ड्रॉप्स शुरू की जा सकें।",
                "when_to_seek_care": "यदि दृष्टि प्रभावित हो या 3-5 दिन में आराम न मिले तो नेत्र रोग विशेषज्ञ से मिलें।",
                "recommended_next_step": "आंखों को न रगड़ें, ठंडी सिकाई करें, चश्मा पहनें और 3-5 दिन में ठीक न होने पर ऑप्थल्मोलॉजिस्ट से परामर्श लें।",
                "sources": ["All India Ophthalmological Society (AIOS)", "American Academy of Ophthalmology (AAO)"]
            }
        return {
            "summary": "Your query indicates acute conjunctivitis (Pink Eye) or ocular surface irritation, involving hyperemic bulbar and palpebral conjunctival inflammation.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Viral / Bacterial Conjunctivitis", "confidence": 0.85},
                {"name": "Allergic Conjunctivitis / Ocular Surface Strain", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Conjunctival vascular injection and chemosis",
                "Serous or mucopurulent ocular discharge",
                "Direct contact transmission between eyes and to close contacts"
            ],
            "self_care": [
                "Cleanse crusty eyelid margins gently using sterile saline and clean disposable cotton pads.",
                "Strictly avoid rubbing or touching the eyes with unwashed fingers.",
                "Apply cold compresses over closed eyelids for 10 minutes to reduce edema and burning.",
                "Discontinue contact lens wear immediately; switch to corrective spectacles.",
                "Do not share pillows, towels, face wash, or eye makeup with others."
            ],
            "warning_signs": [
                "Acute reduction in visual acuity or profound blurring",
                "Severe deep orbital pain and extreme photophobia (corneal involvement / keratitis)",
                "Corneal clouding or visible white infiltrate on the cornea"
            ],
            "hospital_guidance": "Proceed to an emergency eye hospital immediately if vision diminishes, severe pain strikes, or cornea becomes cloudy.",
            "recovery_timeline": "Uncomplicated viral conjunctivitis typically resolves within 5 to 7 days with supportive ocular hygiene.",
            "specialist_consultation": "If conjunctival erythema, purulent discharge, or irritation does not cure within 3 to 5 days, consult an Ophthalmologist for a slit-lamp examination and targeted antibiotic or lubricating ophthalmic drops.",
            "when_to_seek_care": "Consult an Ophthalmologist if eye redness or discharge persists beyond 3-5 days.",
            "recommended_next_step": "Avoid rubbing eyes, use cold compresses, maintain strict hand hygiene, and consult an Ophthalmologist if unresolved.",
            "sources": ["American Academy of Ophthalmology (AAO Preferred Practice Patterns)", "CDC Conjunctivitis Guidance"]
        }

    # --------------------------------------------------------------------------
    # GROUP 10: URINARY & RENAL
    # --------------------------------------------------------------------------

    # UTI / Burning Urination
    if any(k in m for k in ["uti", "urinary tract", "burning urine", "urine burn", "dysuria", "पेशाब में जलन", "मूत्र संक्रमण", "बार बार पेशाब"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण यूरिनरी ट्रैक्ट इन्फेक्शन (UTI) या मूत्रमार्ग के संक्रमण के हैं, जिसमें पेशाब करते समय तेज जलन, बार-बार पेशाब आना और पेट के निचले हिस्से में दर्द होता है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट यूरिनरी ट्रैक्ट इन्फेक्शन (Acute Cystitis / UTI)", "confidence": 0.88},
                    {"name": "मूत्रमार्ग में जलन / डिहाइड्रेशन जनित सांद्रता", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "मूत्राशय या मूत्रमार्ग में ई-कोलाई (E. coli) बैक्टीरिया का संक्रमण",
                    "पेशाब की नली में सूजन और तीव्र जलन",
                    "संक्रमण के गुर्दे (Kidneys) तक फैलने का जोखिम"
                ],
                "self_care": [
                    "दिन भर में कम से कम 3 से 4 लीटर साफ पानी और तरल पदार्थ पिएं ताकि बैक्टीरिया मूत्रमार्ग से बाहर निकल सके।",
                    "नारियल पानी, जौ का पानी और नींबू पानी पिएं; ये पेशाब की अम्लता को कम करने में मदद करते हैं।",
                    "पेशाब आने पर उसे बिल्कुल न रोकें; तुरंत मूत्राशय खाली करें।",
                    "चाय, कॉफी, शराब और तीखे-मसालेदार खाने से परहेज करें क्योंकि ये मूत्राशय में जलन बढ़ाते हैं।",
                    "शौच के बाद हमेशा आगे से पीछे की ओर स्वच्छता रखें।"
                ],
                "warning_signs": [
                    "पेशाब में साफ खून (Hematuria) आना",
                    "पीठ के निचले हिस्से या पसलियों के नीचे तेज दर्द के साथ कंपकंपी वाला बुखार (Pyelonephritis / किडनी संक्रमण)",
                    "पेशाब का बिल्कुल बंद हो जाना या अत्यधिक तेज दर्द"
                ],
                "hospital_guidance": "यदि पेशाब में खून आए, या कंपकंपी के साथ तेज बुखार और पीठ में तेज दर्द हो, तो तुरंत अस्पताल में यूरोलॉजी विभाग में जाएं।",
                "recovery_timeline": "भरपूर पानी और उचित एंटीबायोटिक उपचार से यूटीआई सामान्यतः 3 से 5 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि पेशाब में जलन 3 दिनों के भीतर ठीक न हो, या बार-बार लौटती रहे, तो यूरोलॉजिस्ट (Urologist / मूत्र रोग विशेषज्ञ) या फिजिशियन से परामर्श लें और यूरिन रूटीन व कल्चर टेस्ट (Urine Routine & Culture) कराएं।",
                "when_to_seek_care": "यदि जलन 3 दिन से अधिक रहे या बुखार आए तो तुरंत डॉक्टर को दिखाएं।",
                "recommended_next_step": "दिन में 3-4 लीटर पानी पिएं, यूरिन रूटीन टेस्ट कराएं और डॉक्टर से परामर्श लेकर उचित दवा लें।",
                "sources": ["Indian Association of Urological Surgeons", "American Urological Association (AUA)"]
            }
        return {
            "summary": "Your clinical query indicates a Lower Urinary Tract Infection (Acute Cystitis), driven by uropathogenic bacterial colonization causing dysuria, urgency, and pelvic discomfort.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Uncomplicated Urinary Tract Infection (Cystitis)", "confidence": 0.88},
                {"name": "Urethral Syndrome / Concentrated Acidic Dysuria", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Uropathogenic Escherichia coli mucosal adherence and inflammation",
                "Bladder detrusor hyperreflexia causing urinary frequency and urgency",
                "Ascending infection risk to the upper renal parenchyma (Pyelonephritis)"
            ],
            "self_care": [
                "Vigorously hydrate with 3 to 4 liters of clean water daily to mechanically flush uropathogens from the urinary bladder.",
                "Drink tender coconut water and barley water to neutralize urinary acidity.",
                "Void immediately when the urge arises; never hold urine for prolonged intervals.",
                "Strictly eliminate caffeine, alcohol, citrus, and spicy irritants.",
                "Practice front-to-back perineal hygiene after every voiding or bowel movement."
            ],
            "warning_signs": [
                "Gross hematuria (visible blood or clots in urine)",
                "Flank pain (costovertebral angle tenderness) with high fever and rigors (Upper UTI / Pyelonephritis)",
                "Acute urinary retention or severe suprapubic spasms"
            ],
            "hospital_guidance": "Proceed to an emergency hospital urgently if flank pain, high fever with shaking chills, or visible blood in the urine develops.",
            "recovery_timeline": "Uncomplicated bacterial UTIs typically resolve within 3 to 5 days when treated with targeted antimicrobial therapy and hydration.",
            "specialist_consultation": "If dysuria or urinary frequency fails to resolve within 3 days, consult a Urologist or Nephrologist for a Urine Routine & Microscopic examination and Urine Culture & Sensitivity test.",
            "when_to_seek_care": "Consult a Urologist if burning urination persists beyond 3 days.",
            "recommended_next_step": "Drink 3-4 liters of water, obtain an immediate Urine Routine & Culture test, and consult a physician for targeted antibiotics.",
            "sources": ["American Urological Association (AUA Guidelines)", "European Association of Urology (EAU)"]
        }

    # --------------------------------------------------------------------------
    # GROUP 11: MENTAL HEALTH & SLEEP
    # --------------------------------------------------------------------------

    # Academic Stress & Exam Anxiety
    if any(k in m for k in ["exam", "study", "studies", "studying", "syllabus", "board exam", "test anxiety", "परीक्षा", "पढ़ाई", "पढ़ाई", "इम्तिहान"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से आगामी परीक्षाओं या पढ़ाई से जुड़े तीव्र तनाव (Academic Stress) और चिंता के संकेत मिलते हैं।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "अकादमिक तनाव और परीक्षा की चिंता (Exam & Performance Anxiety)", "confidence": 0.85},
                    {"name": "मानसिक थकान और बर्नआउट (Academic Burnout)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "अकादमिक तनाव और परीक्षा की चिंता (Exam & Performance Anxiety)",
                    "मानसिक थकान और बर्नआउट (Academic Burnout)",
                    "अत्यधिक दबाव से नींद और एकाग्रता में बाधा"
                ],
                "self_care": [
                    "4-7-8 गहरी सांस लेने की तकनीक अपनाएं: 4 सेकंड सांस अंदर लें, 7 सेकंड रोकें, और 8 सेकंड में धीरे-धीरे छोड़ें।",
                    "पोमोडोरो (Pomodoro) तकनीक का उपयोग करें: 25 मिनट पढ़ाई के बाद 5 मिनट का अनिवार्य ब्रेक लें।",
                    "रोजाना 7 से 8 घंटे की पर्याप्त नींद लें; नींद की कमी से याददाश्त और एकाग्रता प्रभावित होती है।",
                    "सोने से 1-2 घंटे पहले कैफीन, चाय, कॉफी और मोबाइल स्क्रीन का अत्यधिक उपयोग बंद करें।",
                    "अपनी पढ़ाई के पाठ्यक्रम को छोटे-छोटे दैनिक लक्ष्यों में बांटें और परिवार या दोस्तों से बातचीत करें।"
                ],
                "warning_signs": [
                    "गंभीर पैनिक अटैक और सीने में दर्द",
                    "सांस फूलना या लगातार चक्कर आना",
                    "स्वयं को नुकसान पहुंचाने या अत्यधिक निराशा के विचार"
                ],
                "hospital_guidance": "यदि घबराहट या पैनिक अटैक के कारण सीने में तेज दर्द, दिल की असामान्य धड़कन, बेहोशी या स्वयं को नुकसान पहुंचाने के विचार आएं, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "उचित अध्ययन योजना, नियमित आराम और तनाव प्रबंधन से यह स्थिति सामान्यतः 1 से 2 सप्ताह में सुधर जाती है।",
                "specialist_consultation": "यदि परीक्षा का तनाव, घबराहट या अनिद्रा 1 से 2 सप्ताह के भीतर ठीक न हो और आपकी दैनिक दिनचर्या को गंभीर रूप से बाधित करे, तो क्लिनिकल साइकोलॉजिस्ट (Clinical Psychologist) या मनोचिकित्सक (Psychiatrist) से परामर्श लें।",
                "when_to_seek_care": "यदि लक्षण 1 से 2 सप्ताह में ठीक न हों तो मनोचिकित्सक या काउंसलर से मिलें।",
                "recommended_next_step": "संतुलित अध्ययन समय-सारिणी बनाएं, नियमित ब्रेक लें, 7 घंटे सोएं और चिंता अधिक होने पर काउंसलर से बात करें।",
                "sources": ["WHO Mental Health Guidelines", "NIMHANS Student Stress Advisory"]
            }
        return {
            "summary": "Your query indicates situational academic stress and performance anxiety related to exams and syllabus demands.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Academic Stress & Performance Anxiety", "confidence": 0.85},
                {"name": "Study-Induced Mental Fatigue & Burnout", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Cognitive overload and performance pressure",
                "Disrupted circadian sleep architecture",
                "Sympathetic nervous system hyperarousal"
            ],
            "self_care": [
                "Practice the 4-7-8 relaxation breathing method: Inhale for 4 seconds, hold for 7 seconds, exhale slowly for 8 seconds.",
                "Implement the Pomodoro technique: study in focused 25-minute intervals followed by a 5-minute stretch or walk break.",
                "Protect 7 to 8 hours of restorative sleep nightly; sleep is physiologically critical for memory retention and focus.",
                "Minimize caffeine, energy drinks, and late-night blue-light screen exposure before bedtime.",
                "Break your syllabus into manageable, bite-sized daily checklists rather than reviewing entire books at once."
            ],
            "warning_signs": [
                "Severe panic attacks with acute hyperventilation, chest tightness, or heart palpitations",
                "Persistent feelings of hopelessness, severe emotional numbness, or self-harm thoughts",
                "Complete inability to function or sleep for consecutive days"
            ],
            "hospital_guidance": "Seek urgent hospital emergency evaluation if severe anxiety precipitates intractable chest tightness, fainting, or thoughts of self-harm.",
            "recovery_timeline": "Situational academic stress typically resolves within 1 to 2 weeks once structured pacing, sleep hygiene, and stress-reduction routines are established.",
            "specialist_consultation": "If severe exam anxiety, debilitating panic, or insomnia does not improve or cure within 1 to 2 weeks, consult a Clinical Psychologist, Psychiatrist, or Mental Health Counselor for structured cognitive therapy.",
            "when_to_seek_care": "Consult a Clinical Psychologist or Psychiatrist if anxiety persists past 1-2 weeks or severely impairs daily activities.",
            "recommended_next_step": "Establish a realistic revision timetable, take structured breaks, practice breathing exercises, and reach out to a counselor if feeling overwhelmed.",
            "sources": ["WHO Mental Health Guidance", "American Psychological Association (APA)"]
        }

    # Insomnia & Sleep Disorders
    if any(k in m for k in ["insomnia", "cannot sleep", "can't sleep", "trouble sleeping", "sleepless", "difficulty sleeping", "waking up repeatedly", "नींद नहीं आ रही", "अनिद्रा", "नींद की समस्या"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से अनिद्रा (Insomnia) या स्लीप हाइजीन की समस्या के संकेत मिलते हैं, जिसमें रात में नींद आने में कठिनाई होती है या बार-बार नींद टूटती है।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "स्लीप हाइजीन असंतुलन (Sleep Hygiene Dysfunction)", "confidence": 0.80},
                    {"name": "अस्थायी अनिद्रा (Acute Stress-Induced Insomnia)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "स्क्रीन और ब्लू लाइट से मेलाटोनिन हार्मोन के स्राव में बाधा",
                    "मानसिक तनाव से मस्तिष्क की अति-सक्रियता",
                    "अनियमित सोने-जागने का चक्र"
                ],
                "self_care": [
                    "प्रतिदिन सोने और जागने का एक निश्चित समय निर्धारित करें, सप्ताहांत (Weekends) पर भी इसका पालन करें।",
                    "सोने से कम से कम 60 मिनट पहले स्मार्टफोन, लैपटॉप और टीवी स्क्रीन का उपयोग पूरी तरह बंद करें।",
                    "सोने के कमरे को शांत, अंधेरा और ठंडा (18-20°C) रखें।",
                    "सोने से 4 से 6 घंटे पहले चाय, कॉफी, कैफीन और भारी गरिष्ठ भोजन से परहेज करें।",
                    "यदि बिस्तर पर जाने के 20 मिनट बाद भी नींद न आए, तो उठकर हल्की रोशनी में कोई शांत पुस्तक पढ़ें जब तक नींद न आने लगे।"
                ],
                "warning_signs": [
                    "नींद में सांस रुकना या घुटने की आवाज आना (Sleep Apnea)",
                    "दिन में अचानक नींद के दौरे पड़ना (Narcolepsy)",
                    "अनिद्रा के साथ भ्रम, अत्यधिक मानसिक व्याकुलता या मतिभ्रम"
                ],
                "hospital_guidance": "यदि अत्यधिक नींद की कमी के कारण तीव्र भ्रम (Delirium), मतिभ्रम या बेहोशी की स्थिति हो, तो तत्काल अस्पताल में चिकित्सा सहायता लें।",
                "recovery_timeline": "नियमित स्लीप रूटीन और स्क्रीन नियंत्रण का पालन करने पर नींद की गुणवत्ता 1 से 2 सप्ताह में सामान्य हो जाती है।",
                "specialist_consultation": "यदि सख्त स्लीप हाइजीन का पालन करने के बाद भी अनिद्रा की समस्या 2 से 3 सप्ताह में ठीक न हो, तो स्लीप स्पेशलिस्ट (Sleep Medicine Specialist) या न्यूरोलॉजिस्ट (Neurologist) से परामर्श लें।",
                "when_to_seek_care": "यदि 2-3 सप्ताह में नींद न सुधरे तो न्यूरोलॉजिस्ट या स्लीप मेडिसिन विशेषज्ञ से परामर्श लें।",
                "recommended_next_step": "सोने से 1 घंटा पहले स्क्रीन बंद करें, कमरे में अंधेरा रखें और 2-3 सप्ताह में आराम न मिलने पर स्लीप स्पेशलिस्ट से मिलें।",
                "sources": ["National Sleep Foundation Guidelines", "American Academy of Sleep Medicine"]
            }
        return {
            "summary": "Your message indicates sleep-onset difficulties or circadian sleep hygiene disruption, impeding restorative slow-wave and REM sleep.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Circadian Sleep Hygiene Dysfunction", "confidence": 0.80},
                {"name": "Acute Stress-Induced Insomnia", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Melatonin secretion suppression from electronic blue-light exposure",
                "Nocturnal hyperarousal and elevated evening cortisol levels",
                "Conditioned bedroom anxiety and fragmented rest"
            ],
            "self_care": [
                "Maintain a rigid wake-up and bedtime schedule seven days a week, including weekends.",
                "Turn off all electronic blue-light screens (smartphones, laptops, TV) at least 60 minutes before bedtime.",
                "Ensure your sleeping area is completely dark, quiet, and temperature-controlled (ideally 18–20°C).",
                "Avoid caffeine, heavy evening meals, and vigorous workouts within 4 to 6 hours of sleeping.",
                "If awake in bed after 20 minutes, get up and engage in a calming, low-light activity until drowsiness naturally returns."
            ],
            "warning_signs": [
                "Nocturnal gasping, choking, or witnessed breathing pauses (Sleep Apnea)",
                "Sudden daytime sleep episodes (Cataplexy / Narcolepsy)",
                "Severe cognitive confusion, daytime hallucinations, or dangerous disorientation"
            ],
            "hospital_guidance": "Seek urgent hospital evaluation if acute sleep deprivation causes profound confusion, visual hallucinations, or sudden episodes of lost consciousness.",
            "recovery_timeline": "Mild to moderate sleep disruptions usually improve within 1 to 2 weeks once consistent sleep hygiene rules are implemented.",
            "specialist_consultation": "If sleep difficulties or nighttime awakenings do not cure or resolve within 2 to 3 weeks despite practicing sleep hygiene, consult a Sleep Medicine Specialist, Neurologist, or Pulmonologist for a clinical evaluation and overnight sleep study (Polysomnography).",
            "when_to_seek_care": "Consult a Sleep Specialist or Neurologist if insomnia persists beyond 2-3 weeks.",
            "recommended_next_step": "Set a fixed wake-up alarm for tomorrow, eliminate screens 1 hour before bed tonight, and keep a simple 7-day sleep journal.",
            "sources": ["American Academy of Sleep Medicine (AASM)", "CDC Sleep and Sleep Disorders Guidelines"]
        }

    # Depression / Anxiety / Mental Health
    if any(k in m for k in ["depress", "sadness", "lonely", "hopeless", "grief", "panic attack", "अवसाद", "उदासी", "घबराहट", "डिप्रेशन"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से मानसिक उदासी, चिंता (Anxiety) या अवसाद (Depression) के संकेत मिलते हैं। मानसिक स्वास्थ्य भी शारीरिक स्वास्थ्य जितना ही महत्वपूर्ण है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "जनरलाइज्ड एंग्जायटी व पैनिक (Generalized Anxiety)", "confidence": 0.80},
                    {"name": "हल्का से मध्यम अवसाद (Depressive Episode)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "मस्तिष्क में न्यूरोट्रांसमीटर (सेरोटोनिन/डोपामाइन) का असंतुलन",
                    "दैनिक गतिविधियों में रुचि की कमी (Anhedonia)",
                    "मानसिक अकेलापन और अत्यधिक चिंता"
                ],
                "self_care": [
                    "अपनी भावनाओं को अपने परिवार के किसी विश्वस्त सदस्य या करीबी मित्र से साझा करें; अकेले न रहें।",
                    "रोजाना सुबह 20-30 मिनट धूप में हल्की सैर करें और गहरी सांस लेने का अभ्यास करें।",
                    "अपनी दिनचर्या को छोटे-छोटे लक्ष्यों में रखें और खुद पर अत्यधिक दबाव न डालें।",
                    "नियमित पौष्टिक भोजन लें और पर्याप्त नींद सुनिश्चित करें।",
                    "यदि मन अत्यधिक व्यथित हो तो राष्ट्रीय मानसिक स्वास्थ्य हेल्पलाइन (KIRAN: 1800-599-0019 या Tele-MANAS: 14416) पर मुफ्त परामर्श लें।"
                ],
                "warning_signs": [
                    "स्वयं को नुकसान पहुंचाने या जीने की इच्छा समाप्त होने के विचार (तुरंत सहायता लें)",
                    "गंभीर पैनिक अटैक जिससे सांस रुकती महसूस हो",
                    "कई दिनों तक पूरी तरह खाना या पानी छोड़ देना"
                ],
                "hospital_guidance": "यदि आपके मन में स्वयं को नुकसान पहुंचाने या आत्महत्या के विचार आ रहे हैं, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं या मानसिक स्वास्थ्य हेल्पलाइन 14416 पर कॉल करें।",
                "recovery_timeline": "उचित मनोवैज्ञानिक परामर्श (CBT), परिवार के सहयोग और देखभाल से मानसिक स्थिति 2 से 4 सप्ताह में सुधरने लगती है।",
                "specialist_consultation": "यदि उदासी, खालीपन या अत्यधिक घबराहट 2 सप्ताह से अधिक समय तक बनी रहे, तो मनोचिकित्सक (Psychiatrist) या क्लिनिकल साइकोलॉजिस्ट (Clinical Psychologist) से व्यक्तिगत परामर्श लें।",
                "when_to_seek_care": "यदि लक्षण 2 सप्ताह से अधिक रहें तो मनोचिकित्सक से मिलें।",
                "recommended_next_step": "किसी करीबी से बात करें, Tele-MANAS (14416) पर कॉल करें और मनोचिकित्सक से परामर्श लें।",
                "sources": ["WHO Mental Health Gap Action Programme (mhGAP)", "Tele-MANAS National Health Portal"]
            }
        return {
            "summary": "Your query reflects emotional distress, depressive symptoms, or generalized anxiety. Mental health is a vital component of total clinical well-being.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Generalized Anxiety / Panic Disorder", "confidence": 0.80},
                {"name": "Major or Reactive Depressive Episode", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Neurochemical neurotransmitter balance (serotonin/norepinephrine)",
                "Persistent anhedonia and executive cognitive fatigue",
                "Social isolation and cognitive distortion cycles"
            ],
            "self_care": [
                "Share your feelings with a trusted friend, family member, or mentor; avoid isolating yourself.",
                "Engage in 20 to 30 minutes of gentle morning outdoor physical activity in natural sunlight.",
                "Structure your daily routine with small, achievable micro-goals without self-judgment.",
                "Maintain steady, nourishing meals and protect your sleep schedule.",
                "Reach out to compassionate support helplines (Tele-MANAS: 14416 or national crisis helplines) for free, confidential guidance."
            ],
            "warning_signs": [
                "Thoughts of suicide, self-harm, or feeling that life is not worth living",
                "Acute panic attacks producing debilitating hyperventilation and depersonalization",
                "Complete refusal of nutrition or severe vegetative symptoms"
            ],
            "hospital_guidance": "Seek immediate emergency hospital medical care or call national crisis hotlines (14416 / 112) if you experience thoughts of self-harm or suicidal ideation.",
            "recovery_timeline": "With structured psychotherapy (CBT), social support, and clinical care, emotional stabilization typically progresses over 2 to 4 weeks.",
            "specialist_consultation": "If feelings of sadness, emotional numbness, or anhedonia persist without curing for more than 2 weeks, consult a Psychiatrist or Clinical Psychologist for formal clinical evaluation and evidence-based psychotherapy.",
            "when_to_seek_care": "Consult a Psychiatrist or Clinical Psychologist if low mood persists beyond 2 weeks.",
            "recommended_next_step": "Talk with a supportive confidant, call a helpline (14416) if in crisis, and schedule a mental health consultation.",
            "sources": ["WHO Mental Health Gap Action Programme (mhGAP)", "American Psychiatric Association (APA)"]
        }

    # --------------------------------------------------------------------------
    # GROUP 12: DYNAMIC ADAPTIVE CLINICAL TRIAGE (For Any Other Unique Disease)
    # --------------------------------------------------------------------------
    # Clean up stopwords
    stopwords = {
        "what", "should", "i", "do", "for", "have", "suffering", "from", "cure", "please", "help",
        "tell", "me", "about", "can", "you", "my", "is", "a", "an", "the", "in", "with", "and", "or",
        "of", "to", "how", "treating", "treatment", "medicine", "symptoms", "disease", "problem",
        "मुझे", "क्या", "करना", "चाहिए", "हो", "गया", "है", "की", "के", "लिए", "दवा", "इलाज", "उपाय"
    }
    raw_tokens = re.findall(r'[a-zA-Z\u0900-\u097F]+', message)
    meaningful = [w for w in raw_tokens if w.lower() not in stopwords and len(w) > 2]
    topic = " ".join(meaningful[:3]) if meaningful else "your condition"

    # Match system specialist dynamically
    m_lower = message.lower()
    if any(k in m_lower for k in ["kidney", "renal", "stone", "गुर्दा", "किडनी", "पथरी"]):
        specialist_en = "Nephrologist or Urologist"
        specialist_hi = "नेफ्रोलॉजिस्ट या यूरोलॉजिस्ट (Nephrologist / Urologist)"
        system_area = "Renal & Urinary Tract"
        timeline_en = "1 to 2 weeks"
        timeline_hi = "1 से 2 सप्ताह"
    elif any(k in m_lower for k in ["thyroid", "hormone", "थायराइड", "हार्मोन"]):
        specialist_en = "Endocrinologist"
        specialist_hi = "एंडोक्रिनोलॉजिस्ट (Endocrinologist)"
        system_area = "Endocrine & Metabolic"
        timeline_en = "2 to 4 weeks"
        timeline_hi = "2 से 4 सप्ताह"
    elif any(k in m_lower for k in ["bone", "fracture", "ligament", "हड्डी", "फ्रैक्चर"]):
        specialist_en = "Orthopedic Surgeon"
        specialist_hi = "ऑर्थोपेडिक सर्जन (Orthopedic Surgeon)"
        system_area = "Musculoskeletal & Skeletal"
        timeline_en = "3 to 6 weeks"
        timeline_hi = "3 से 6 सप्ताह"
    elif any(k in m_lower for k in ["skin", "nail", "hair", "scalp", "त्वचा", "नाखून", "बाल"]):
        specialist_en = "Dermatologist"
        specialist_hi = "त्वचा रोग विशेषज्ञ (Dermatologist)"
        system_area = "Dermatological & Cutaneous"
        timeline_en = "1 to 3 weeks"
        timeline_hi = "1 से 3 सप्ताह"
    elif any(k in m_lower for k in ["child", "baby", "pediatric", "बच्चा", "शिशु"]):
        specialist_en = "Pediatrician"
        specialist_hi = "शिशु एवं बाल रोग विशेषज्ञ (Pediatrician)"
        system_area = "Pediatric Clinical"
        timeline_en = "3 to 5 days"
        timeline_hi = "3 से 5 दिन"
    elif any(k in m_lower for k in ["women", "period", "menstrual", "pregnancy", "महिला", "मासिक धर्म", "गर्भावस्था"]):
        specialist_en = "Gynecologist"
        specialist_hi = "स्त्री एवं प्रसूति रोग विशेषज्ञ (Gynecologist)"
        system_area = "Gynecological & Reproductive"
        timeline_en = "1 to 2 weeks"
        timeline_hi = "1 से 2 सप्ताह"
    else:
        specialist_en = "Internal Medicine Physician"
        specialist_hi = "जनरल फिजिशियन (Internal Medicine Physician)"
        system_area = "General Clinical & Physiological"
        timeline_en = "3 to 5 days"
        timeline_hi = "3 से 5 दिन"

    if is_hi:
        return {
            "summary": f"आपके द्वारा बताए गए विशिष्ट स्वास्थ्य विषय ('{topic}') के आधार पर यह स्थिति-अनुकूल नैदानिक परामर्श है।",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": f"विशिष्ट स्वास्थ्य स्थिति ({topic})", "confidence": 0.75},
                {"name": f"{system_area} से संबंधित नैदानिक असंतुलन", "confidence": 0.50}
            ],
            "possible_concerns": [
                f"लक्षणों की प्रगति और शारीरिक असुविधा ({topic})",
                "शरीर के ऊर्जा स्तर और दैनिक कार्यप्रणाली पर प्रभाव",
                "उचित पोषण, आराम और समय पर चिकित्सीय जांच की आवश्यकता"
            ],
            "self_care": [
                f"पर्याप्त शारीरिक आराम करें और '{topic}' से संबंधित प्रभावित अंग पर अत्यधिक दबाव न डालें।",
                "दिन भर में कम से कम 2 से 3 लीटर स्वच्छ, गुनगुना पानी और आवश्यक इलेक्ट्रोलाइट तरल पदार्थ पिएं।",
                "हल्का, सुपाच्य और ताजा पका हुआ संतुलित भोजन लें; अधिक तैलीय व जंक फूड से परहेज करें।",
                "अपने लक्षणों, तापमान या दर्द की तीव्रता को एक दैनिक डायरी में नोट करें।",
                "बिना डॉक्टर के पर्चे के कोई भी शक्तिशाली एंटीबायोटिक या दर्द निवारक दवा अपने मन से न लें।"
            ],
            "warning_signs": [
                "अचानक तेज असहनीय दर्द या सांस लेने में भारी तकलीफ",
                "102°F से अधिक तेज बुखार जो सामान्य उपायों से कम न हो",
                "बेहोशी, अत्यधिक चक्कर आना या शरीर के किसी अंग का सुन्न पड़ना"
            ],
            "hospital_guidance": "यदि लक्षण अचानक अत्यधिक तीव्र हो जाएं, असहनीय दर्द हो, सांस लेने में तकलीफ हो या बेहोशी आने लगे, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
            "recovery_timeline": f"उचित देखभाल, विश्राम और प्राथमिक उपायों से यह स्थिति सामान्यतः {timeline_hi} में सुधर जाती है।",
            "specialist_consultation": f"यदि ये लक्षण {timeline_hi} के भीतर पूरी तरह ठीक न हों, तो {specialist_hi} से व्यक्तिगत जांच, आवश्यक रक्त जांच व स्कैन के लिए अनिवार्य रूप से परामर्श लें।",
            "when_to_seek_care": f"यदि लक्षण {timeline_hi} में ठीक न हों तो {specialist_hi} से संपर्क करें।",
            "recommended_next_step": f"पर्याप्त विश्राम करें, हाइड्रेटेड रहें और {timeline_hi} में सुधार न दिखने पर {specialist_hi} से परामर्श लें।",
            "sources": ["WHO Public Health Guidance", "ICMR Clinical Protocols"]
        }

    return {
        "summary": f"Based on your query regarding '{topic}', here is tailored, condition-specific clinical guidance and triage.",
        "risk_level": "moderate",
        "emergency": False,
        "possible_conditions": [
            {"name": f"Specific Clinical Presentation ({topic})", "confidence": 0.75},
            {"name": f"Associated {system_area} Variance", "confidence": 0.50}
        ],
        "possible_concerns": [
            f"Symptom progression associated with '{topic}'",
            "Functional physical strain and metabolic equilibrium",
            "Importance of targeted diagnostic laboratory evaluation"
        ],
        "self_care": [
            f"Prioritize restorative rest and avoid excessive physical strain on the affected {system_area.lower()} system.",
            "Maintain optimal hydration by consuming 2 to 3 liters of clean water and electrolyte-balanced fluids daily.",
            "Consume easily digestible, nutrient-dense whole foods and avoid deeply fried or heavy processed meals.",
            "Keep a daily symptom log tracking pain score, temperature, and bodily changes.",
            "Avoid self-medicating with unprescribed strong analgesics or unindicated antibiotics."
        ],
        "warning_signs": [
            "Acute shortness of breath, respiratory distress, or severe chest discomfort",
            "High spiking fever (>102°F) or intractable unmanageable pain",
            "Sudden neurological deficit, disorientation, confusion, or syncope (fainting)"
        ],
        "hospital_guidance": "Proceed to an emergency hospital or urgent care clinic immediately if you experience acute shortness of breath, chest pain, high uncontrollable fever, or sudden loss of consciousness.",
        "recovery_timeline": f"Symptomatic improvement typically progresses within {timeline_en} with supportive self-care and rest.",
        "specialist_consultation": f"If symptoms do not cure or resolve within {timeline_en}, consult a {specialist_en} for an in-person physical examination and diagnostic laboratory testing.",
        "when_to_seek_care": f"Consult a {specialist_en} if symptoms persist beyond {timeline_en}.",
        "recommended_next_step": f"Rest adequately, maintain hydration, record your symptoms, and schedule an appointment with a {specialist_en} if not cured within {timeline_en}.",
        "sources": ["WHO Public Health Guidelines", "CDC Clinical Guidance"]
    }


# ==============================================================================
# MAIN AI RESPONSE GENERATOR
# ==============================================================================

def generate_ai_response(
    message: str,
    language: str = "en"
) -> dict:
    """
    Generates tailored, condition-specific clinical guidance:
    1. If GEMINI_API_KEY is available, generates high-fidelity multimodal cloud inference.
    2. Seamlessly falls back to AMRIT's local Clinical Knowledge & Triage Engine
       ensuring bulleted self-care, hospital consultation triggers, recovery timelines,
       and specialist referral instructions.
    """
    client = get_gemini_client()

    if client:
        try:
            prompt = f"""
You are AMRIT, an expert clinical AI healthcare consultation assistant.
Analyze the user's specific health inquiry:
Message: {message}
Preferred language: {language}

Provide a comprehensive, disease-specific clinical guidance response formatted strictly as JSON matching this schema:
{{
  "summary": "1-2 sentence specific clinical assessment of the reported condition or disease",
  "possible_conditions": [{{"name": "Condition Name", "confidence": 0.75}}],
  "possible_concerns": ["Condition 1", "Condition 2"],
  "risk_level": "low" | "moderate" | "high",
  "emergency": true | false,
  "self_care": [
    "Specific actionable self-care step 1 in bullet points",
    "Specific actionable self-care step 2 in bullet points",
    "Specific actionable self-care step 3 in bullet points",
    "Specific actionable self-care step 4 in bullet points"
  ],
  "warning_signs": ["Red flag symptom 1", "Red flag symptom 2"],
  "hospital_guidance": "Clear specific instructions on when to go to a hospital emergency room or urgent care clinic for this disease",
  "recovery_timeline": "Specific timeframe in which this disease should improve or cure (e.g. 3 to 5 days, 1 to 2 weeks)",
  "specialist_consultation": "Explicit instruction stating that if the disease does not cure under the required time period (specify period), the patient must consult the specific professional specialist of that disease (e.g. Pulmonologist, Neurologist, Psychiatrist, Dermatologist, Gastroenterologist, etc.) with relevant tests to consider",
  "recommended_next_step": "The immediate safe next step for the user",
  "sources": ["WHO", "CDC"]
}}

CRITICAL RULES:
1. Provide guidance in discrete, actionable bullet points in self_care.
2. Specify exact criteria for when to consult a hospital.
3. Explicitly state the recovery timeframe and which professional specialist of that disease to consult if not cured within that time period.
4. If the message is a greeting or general thank you, respond warmly without diagnosing disease.
5. Respond in {language} language.
6. MANDATORY CLINICAL TRIAGE SAFETY: If the patient reports chest pain, chest discomfort, pain in the chest, left arm pain radiating, cold sweats with shortness of breath, heart attack, cardiac arrest, stroke, or severe acute trauma, you MUST set "risk_level": "high" and "emergency": true. NEVER classify cardiac ischemic presentations as moderate.
"""
            for model_name in FALLBACK_MODELS:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=[prompt],
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json"
                        )
                    )
                    if not response.text:
                        continue
                    parsed = json.loads(response.text)
                    if isinstance(parsed, dict) and "summary" in parsed:
                        try:
                            from services.risk_engine import calculate_clinical_risk
                            c_risk = calculate_clinical_risk(message)
                            if c_risk and c_risk.get("is_emergency"):
                                parsed["emergency"] = True
                                parsed["risk_level"] = "high"
                        except Exception:
                            pass
                        return parsed
                except Exception as model_err:
                    logger.warning("Gemini model %s error in chat: %s", model_name, type(model_err).__name__)
        except Exception as genai_err:
            logger.warning("Gemini chat inference error: %s", type(genai_err).__name__)

    # Seamless high-accuracy fallback to AMRIT's local clinical engine
    return get_clinical_knowledge_response(message=message, language=language)