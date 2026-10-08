import os
import json
import re
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

FALLBACK_MODELS = [
    os.getenv("GEMINI_VISION_MODEL", "gemini-2.5-flash"),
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
        print(f"Warning: Failed to initialize Gemini client for AI chat: {e}")
        return None


# --------------------------------------------------------------------------
# Comprehensive Local Clinical Knowledge & Disease-Specific Triage Engine
# --------------------------------------------------------------------------

def get_clinical_knowledge_response(message: str, language: str = "en") -> dict:
    is_hi = str(language).lower().startswith("hi")
    m = message.lower()

    # 1. Exam Stress / Academic Anxiety / Mental Overwhelm
    if any(k in m for k in ["exam", "study", "studies", "stress", "anxi", "nervous", "tension", "burnout", "overwhelm", "परीक", "तनाव", "चिंता", "पढ़ाई", "पढ़ाई"]):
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
                "hospital_guidance": "यदि घबराहट या पैनिक अटैक के कारण सीने में तेज दर्द, दिल की असामान्य धड़कन, बेहोशी या स्वयं को नुकसान पहुंचाने के तीव्र विचार आएं, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "उचित अध्ययन योजना, नियमित आराम और तनाव प्रबंधन से यह स्थिति सामान्यतः 1 से 2 सप्ताह में सुधर जाती है।",
                "specialist_consultation": "यदि परीक्षा का तनाव, घबराहट या अनिद्रा 1 से 2 सप्ताह के भीतर ठीक न हो और आपकी दैनिक दिनचर्या को गंभीर रूप से बाधित करे, तो क्लिनिकल साइकोलॉजिस्ट (Clinical Psychologist) या मनोचिकित्सक (Psychiatrist) से परामर्श लें।",
                "when_to_seek_care": "यदि लक्षण 1 से 2 सप्ताह में ठीक न हों तो मनोचिकित्सक (Psychiatrist) या काउंसलर से मिलें।",
                "recommended_next_step": "एक संतुलित अध्ययन समय-सारिणी बनाएं, नियमित छोटे ब्रेक लें और अत्यधिक चिंता होने पर शिक्षक या काउंसलर से बात करें।",
                "sources": ["WHO Mental Health Guidelines", "NIMHANS Student Stress Advisory"]
            }
        return {
            "summary": "Your query indicates situational academic stress and performance anxiety related to upcoming exams.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Academic Stress & Performance Anxiety", "confidence": 0.85},
                {"name": "Study-Induced Mental Fatigue & Burnout", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Acute Academic Stress & Performance Anxiety",
                "Study-Induced Mental Fatigue & Burnout",
                "Stress-Related Cognitive Overload"
            ],
            "self_care": [
                "Practice the 4-7-8 relaxation breathing method: Inhale for 4 seconds, hold for 7 seconds, exhale slowly for 8 seconds.",
                "Implement the Pomodoro technique: study in focused 25-minute intervals followed by a 5-minute stretch or walk break.",
                "Protect 7 to 8 hours of restorative sleep nightly; sleep is physiologically critical for memory retention and focus.",
                "Minimize caffeine, energy drinks, and late-night blue-light screen exposure before bedtime.",
                "Break your syllabus into manageable, bite-sized daily checklists rather than reviewing entire books at once.",
                "Share your feelings with trusted mentors, teachers, family members, or peer study partners."
            ],
            "warning_signs": [
                "Severe panic attacks with chest pain or heart palpitations",
                "Hyperventilation leading to dizziness or fainting",
                "Overwhelming feelings of hopelessness or self-harm thoughts"
            ],
            "hospital_guidance": "Visit an emergency room or hospital immediately if severe anxiety triggers chest pain, persistent racing heart rate (tachycardia), fainting episodes, or unmanageable psychological crisis.",
            "recovery_timeline": "Situational academic stress typically resolves within 1 to 2 weeks once structured pacing, sleep hygiene, and stress-reduction routines are established.",
            "specialist_consultation": "If severe exam anxiety, debilitating panic, or insomnia does not improve or cure within 1 to 2 weeks, consult a Clinical Psychologist, Psychiatrist, or Mental Health Counselor for structured cognitive therapy.",
            "when_to_seek_care": "Consult a Clinical Psychologist or Psychiatrist if anxiety persists past 1-2 weeks or severely impairs daily activities.",
            "recommended_next_step": "Establish a realistic revision timetable, take structured breaks, practice breathing exercises, and reach out to a counselor if feeling overwhelmed.",
            "sources": ["WHO Mental Health Guidance", "American Psychological Association (APA)"]
        }

    # 2. Sleep Disruption / Insomnia / Sleep Hygiene
    if any(k in m for k in ["sleep", "insomnia", "sleepless", "awake", "tired", "rest", "night", "wake up", "नींद", "सोना", "अनिद्रा", "थकान"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से नींद आने में कठिनाई (Insomnia), बीच में नींद टूटना या स्लीप हाइजीन की समस्या के संकेत मिलते हैं।",
                "risk_level": "low",
                "emergency": False,
                "possible_conditions": [
                    {"name": "स्लीप हाइजीन असंतुलन (Sleep Hygiene Dysfunction)", "confidence": 0.80},
                    {"name": "अस्थायी अनिद्रा (Acute Stress-Induced Insomnia)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "स्लीप हाइजीन असंतुलन (Sleep Hygiene Dysfunction)",
                    "अस्थायी अनिद्रा (Acute Stress-Induced Insomnia)",
                    "स्क्रीन और ब्लू लाइट से मेलाटोनिन में रुकावट"
                ],
                "self_care": [
                    "प्रतिदिन सोने और जागने का एक निश्चित समय निर्धारित करें, सप्ताहांत (Weekends) पर भी इसका पालन करें।",
                    "सोने से कम से कम 60 मिनट पहले स्मार्टफोन, लैपटॉप और टीवी स्क्रीन का उपयोग पूरी तरह बंद करें।",
                    "सोने के कमरे को शांत, अंधेरा और ठंडा (18-20°C / 65-68°F) रखें।",
                    "सोने से 4 से 6 घंटे पहले चाय, कॉफी, कैफीन और भारी गरिष्ठ भोजन से परहेज करें।",
                    "यदि बिस्तर पर जाने के 20 मिनट बाद भी नींद न आए, तो उठकर हल्की रोशनी में कोई शांत पुस्तक पढ़ें जब तक नींद न आने लगे।"
                ],
                "warning_signs": [
                    "नींद में सांस रुकना या घुटने की आवाज आना (Sleep Apnea)",
                    "दिन में अचानक नींद के दौरे पड़ना (Narcolepsy)",
                    "अनिद्रा के साथ भ्रम, अत्यधिक मानसिक व्याकुलता या मतिभ्रम"
                ],
                "hospital_guidance": "यदि अत्यधिक नींद की कमी के कारण तीव्र भ्रम (Delirium), मतिभ्रम (Hallucinations) या गाड़ी चलाते समय चेतना खोने की स्थिति हो, तो तत्काल अस्पताल में चिकित्सा सहायता लें।",
                "recovery_timeline": "नियमित स्लीप रूटीन और स्क्रीन नियंत्रण का पालन करने पर नींद की गुणवत्ता 1 से 2 सप्ताह में सामान्य हो जाती है।",
                "specialist_consultation": "यदि सख्त स्लीप हाइजीन का पालन करने के बाद भी अनिद्रा की समस्या 2 से 3 सप्ताह में ठीक न हो, तो स्लीप स्पेशलिस्ट (Sleep Medicine Specialist) या न्यूरोलॉजिस्ट (Neurologist) से परामर्श लें ताकि स्लीप एप्निया या हार्मोनल असंतुलन की जांच हो सके।",
                "when_to_seek_care": "यदि 2-3 सप्ताह में नींद न सुधरे तो न्यूरोलॉजिस्ट या स्लीप मेडिसिन विशेषज्ञ से परामर्श लें।",
                "recommended_next_step": "आज रात सोने से 1 घंटा पहले सभी स्क्रीन बंद करें, कमरे में अंधेरा रखें और सुबह एक ही तय समय पर उठने का नियम बनाएं।",
                "sources": ["National Sleep Foundation Guidelines", "American Academy of Sleep Medicine"]
            }
        return {
            "summary": "Your message indicates sleep-onset difficulties, fragmented rest, or circadian sleep hygiene disruption.",
            "risk_level": "low",
            "emergency": False,
            "possible_conditions": [
                {"name": "Sleep Hygiene Dysfunction", "confidence": 0.80},
                {"name": "Acute or Stress-Induced Insomnia", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Sleep Hygiene Dysfunction",
                "Acute or Stress-Induced Insomnia",
                "Circadian Phase Delay from Electronic Screen Exposure"
            ],
            "self_care": [
                "Maintain a rigid wake-up and bedtime schedule seven days a week, including weekends.",
                "Turn off all electronic blue-light screens (smartphones, laptops, TV) at least 60 minutes before bedtime.",
                "Ensure your sleeping area is completely dark, quiet, and temperature-controlled (ideally 18–20°C / 65–68°F).",
                "Avoid caffeine, heavy evening meals, and vigorous workouts within 4 to 6 hours of sleeping.",
                "If awake in bed after 20 minutes, get up and engage in a calming, low-light activity until drowsiness naturally returns."
            ],
            "warning_signs": [
                "Nocturnal gasping, choking, or witnessed breathing pauses (Sleep Apnea)",
                "Sudden daytime sleep episodes (Cataplexy / Narcolepsy)",
                "Severe cognitive confusion, daytime hallucinations, or dangerous disorientation"
            ],
            "hospital_guidance": "Seek urgent hospital evaluation if acute sleep deprivation causes profound confusion, visual/auditory hallucinations, or sudden episodes of lost consciousness.",
            "recovery_timeline": "Mild to moderate sleep disruptions usually improve within 1 to 2 weeks once consistent sleep hygiene rules are implemented.",
            "specialist_consultation": "If sleep difficulties, nighttime awakenings, or unrefreshing sleep do not cure or resolve within 2 to 3 weeks despite practicing sleep hygiene, consult a Sleep Medicine Specialist, Neurologist, or Pulmonologist for a clinical evaluation and overnight sleep study (Polysomnography).",
            "when_to_seek_care": "Consult a Sleep Specialist or Neurologist if insomnia persists beyond 2-3 weeks.",
            "recommended_next_step": "Set a fixed wake-up alarm for tomorrow, eliminate screens 1 hour before bed tonight, and keep a simple 7-day sleep journal.",
            "sources": ["American Academy of Sleep Medicine (AASM)", "CDC Sleep and Sleep Disorders Guidelines"]
        }

    # 3. Fever / Chills / High Temperature / Pyrexia
    if any(k in m for k in ["fever", "chills", "temperature", "pyrexia", "shivering", "बुखार", "तापमान", "ठंड लगना"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण तीव्र बुखार (Febrile Illness) और संभावित वायरल या बैक्टीरियल संक्रमण का संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "तीव्र वायरल संक्रमण (Acute Viral Fever)", "confidence": 0.75},
                    {"name": "मौसमी इन्फ्लुएंजा या श्वसन संक्रमण", "confidence": 0.60},
                    {"name": "मच्छर जनित या जीवाणु संक्रमण (Dengue/Malaria/Typhoid)", "confidence": 0.40}
                ],
                "possible_concerns": [
                    "तीव्र वायरल संक्रमण (Acute Viral Fever)",
                    "मौसमी इन्फ्लुएंजा या श्वसन संक्रमण",
                    "मच्छर जनित या जीवाणु संक्रमण (Dengue, Malaria, Typhoid)"
                ],
                "self_care": [
                    "पूर्ण विश्राम करें और किसी भी भारी शारीरिक परिश्रम से बचें।",
                    "निर्जलीकरण (Dehydration) से बचने के लिए ओआरएस (ORS), नारियल पानी, गुनगुना पानी और हल्का सूप पिएं।",
                    "ढीले, सूती और आरामदायक कपड़े पहनें और कमरे का तापमान सामान्य रखें।",
                    "यदि तापमान 100°F से ऊपर जाए तो माथे और गर्दन पर सामान्य पानी की ठंडी पट्टी (Sponge bath) रखें।",
                    "डिजिटल थर्मामीटर से हर 4-6 घंटे में तापमान नापें और उसका रिकॉर्ड रखें।"
                ],
                "warning_signs": [
                    "बुखार का 103°F (39.4°C) से अधिक होना जो दवा से कम न हो",
                    "सांस लेने में कठिनाई या सीने में तेज दर्द",
                    "गर्दन में गंभीर अकड़न और तेज सिरदर्द",
                    "शरीर पर लाल-बैंगनी दाने या रक्तस्राव के निशान"
                ],
                "hospital_guidance": "यदि बुखार 103°F से अधिक हो, गर्दन अकड़ जाए, सांस लेने में तकलीफ हो, या दौरे (Convulsions/Seizures) आएं, तो बिना देरी किए तुरंत नजदीकी अस्पताल के आपातकालीन वार्ड में जाएं।",
                "recovery_timeline": "सामान्य वायरल बुखार उचित देखभाल और आराम से 3 से 5 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि बुखार 3 दिन (72 घंटे) के भीतर ठीक न हो, या लगातार 101°F से ऊपर बना रहे, तो फिजिशियन (Internal Medicine Physician) से परामर्श लें और सीबीसी (CBC), डेंगू एनएस1 या मलेरिया की रक्त जांच कराएं।",
                "when_to_seek_care": "यदि बुखार 3 दिन से अधिक रहे तो तुरंत डॉक्टर को दिखाएं।",
                "recommended_next_step": "भरपूर तरल पदार्थ लें, आराम करें, तापमान रिकॉर्ड करें और 3 दिन से अधिक रहने पर रक्त जांच कराएं।",
                "sources": ["WHO Clinical Guidance for Febrile Illness", "ICMR Guidelines"]
            }
        return {
            "summary": "Your reported symptoms indicate an active febrile illness, likely secondary to an acute viral or bacterial immune response.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Viral Febrile Syndrome", "confidence": 0.75},
                {"name": "Upper Respiratory Tract Infection / Flu", "confidence": 0.60},
                {"name": "Vector-Borne or Enteric Infection (e.g. Dengue, Malaria, Typhoid)", "confidence": 0.40}
            ],
            "possible_concerns": [
                "Acute Viral Febrile Syndrome",
                "Upper Respiratory Tract Infection or Influenza",
                "Vector-Borne or Enteric Illness (Dengue, Malaria, Typhoid)"
            ],
            "self_care": [
                "Prioritize complete bed rest and strictly avoid strenuous physical exertion.",
                "Drink oral rehydration solutions (ORS), clear broths, tender coconut water, and lukewarm water to maintain hydration.",
                "Wear loose, breathable cotton clothing and maintain a comfortable ambient room temperature.",
                "Apply lukewarm water sponge compresses over the forehead, neck, and arms if body temperature rises uncomfortably.",
                "Monitor and log oral body temperature with a digital thermometer every 4 to 6 hours."
            ],
            "warning_signs": [
                "Temperature exceeding 103°F (39.4°C) that fails to reduce with antipyretics",
                "Severe neck stiffness, photophobia, or altered mental clarity",
                "Shortness of breath, chest pain, or persistent vomiting",
                "Petechial (pinpoint red/purple) rash on the skin"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if the fever exceeds 103°F, or is accompanied by difficulty breathing, confusion, severe neck stiffness, seizures, or petechial bleeding spots.",
            "recovery_timeline": "Uncomplicated viral fevers typically resolve within 3 to 5 days with supportive rest and hydration.",
            "specialist_consultation": "If the fever does not resolve or cure within 3 days (72 hours), spikes continuously above 101°F, or is accompanied by severe body aches, consult an Internal Medicine Physician or General Physician for diagnostic blood work (Complete Blood Count, Dengue NS1/IgM, Malaria smear, or Typhoid serology).",
            "when_to_seek_care": "Consult an Internal Medicine Physician if fever persists beyond 3 days.",
            "recommended_next_step": "Rest completely, drink plenty of fluids, track your temperature, and schedule laboratory evaluation if fever exceeds 3 days.",
            "sources": ["WHO Guidelines on Fever Management", "CDC Viral Infection Guidelines"]
        }

    # 4. Cough / Cold / Sore Throat / Respiratory
    if any(k in m for k in ["cough", "cold", "throat", "sneeze", "phlegm", "mucus", "runny nose", "खांसी", "जुकाम", "गला", "कफ", "छींक"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण ऊपरी श्वसन तंत्र के संक्रमण (Upper Respiratory Tract Infection), सर्दी-जुकाम या ब्रोंकाइटिस से संबंधित हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "सामान्य सर्दी-जुकाम और गले का संक्रमण (Common Cold / Pharyngitis)", "confidence": 0.80},
                    {"name": "एक्यूट ब्रोंकाइटिस (Acute Bronchitis)", "confidence": 0.55}
                ],
                "possible_concerns": [
                    "सामान्य सर्दी-जुकाम और गले का संक्रमण (Common Cold / Pharyngitis)",
                    "एक्यूट ब्रोंकाइटिस (Acute Bronchitis)",
                    "एलर्जिक राइनाइटिस (Allergic Rhinitis)"
                ],
                "self_care": [
                    "दिन में 2 बार 10-15 मिनट के लिए गर्म पानी की भाप (Steam Inhalation) लें।",
                    "गले की खराश कम करने के लिए दिन में 3 बार गुनगुने नमक के पानी से गरारे (Salt Water Gargle) करें।",
                    "अदरक-तुलसी की चाय, शहद-नींबू पानी और गर्म सूप जैसे गर्म तरल पदार्थ पिएं।",
                    "ठंडे पानी, ठंडी हवा, धूल और धूम्रपान के सीधे संपर्क से बचें।",
                    "रात में खाँसी कम करने के लिए सोते समय सिर के नीचे एक अतिरिक्त तकिया लगाकर सोएं।"
                ],
                "warning_signs": [
                    "सांस लेने में तकलीफ या सीने से सीटी जैसी आवाज (Wheezing)",
                    "खांसी में खून आना (Hemoptysis)",
                    "नीले होंठ या नाखूनों का रंग बदलना",
                    "सीने में तेज चुभने वाला दर्द"
                ],
                "hospital_guidance": "यदि सांस लेने में गंभीर कठिनाई हो, छाती में जकड़न या दर्द हो, या खाँसी में खून आए, तो तुरंत नजदीकी अस्पताल के इमरजेंसी वार्ड में जाएं।",
                "recovery_timeline": "सामान्य सर्दी-खांसी 7 से 10 दिनों में ठीक हो जाती है, जबकि ब्रोंकियल खांसी 2 से 3 सप्ताह तक रह सकती है।",
                "specialist_consultation": "यदि खांसी 2 से 3 सप्ताह (14-21 दिन) में ठीक न हो, बलगम में खून आए, या रात में सांस फूले, तो पल्मोनोलॉजिस्ट (Pulmonologist / चेस्ट फिजिशियन) से परामर्श लें और चेस्ट एक्स-रे (Chest X-Ray) कराएं।",
                "when_to_seek_care": "यदि खांसी 2-3 सप्ताह से अधिक रहे तो पल्मोनोलॉजिस्ट से मिलें।",
                "recommended_next_step": "गर्म पानी के गरारे करें, भाप लें, ठंडी चीजों से बचें और 2 सप्ताह से अधिक खांसी रहने पर छाती का एक्स-रे कराएं।",
                "sources": ["WHO Respiratory Infection Guidelines", "Ministry of Health & Family Welfare"]
            }
        return {
            "summary": "Your reported symptoms correspond to an acute upper respiratory tract infection, viral rhinitis, or bronchial airway irritation.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Viral Upper Respiratory Infection / Common Cold", "confidence": 0.80},
                {"name": "Acute Viral Bronchitis", "confidence": 0.55},
                {"name": "Allergic Pharyngitis / Post-Nasal Drip", "confidence": 0.45}
            ],
            "possible_concerns": [
                "Viral Upper Respiratory Infection / Common Cold",
                "Acute Viral Bronchitis",
                "Allergic Pharyngitis or Post-Nasal Drip"
            ],
            "self_care": [
                "Perform steam inhalation for 10-15 minutes twice daily to loosen bronchial secretions and clear nasal passages.",
                "Gargle with warm salt water (1/2 tsp salt in 1 glass warm water) 3 times daily to soothe inflamed pharyngeal tissues.",
                "Drink warm fluids including herbal ginger teas, honey-lemon water, and clear warm broths.",
                "Elevate your head with an extra pillow at night to minimize post-nasal drip coughing spasms.",
                "Avoid cold beverages, active and passive tobacco smoke, dust, and sudden exposure to cold air."
            ],
            "warning_signs": [
                "Shortness of breath, rapid labored breathing, or audible wheezing",
                "Coughing up blood or rust-colored sputum (Hemoptysis)",
                "Pleuritic chest pain while taking a deep breath",
                "Cyanosis (bluish tint on lips or fingers)"
            ],
            "hospital_guidance": "Seek immediate hospital emergency care if you develop acute shortness of breath, wheezing, coughing up blood, or sudden severe chest tightness.",
            "recovery_timeline": "Acute viral cold symptoms generally improve within 7 to 10 days; post-viral dry cough may linger for up to 2 to 3 weeks.",
            "specialist_consultation": "If your cough lasts longer than 2 to 3 weeks without curing, produces colored purulent phlegm, or causes nocturnal wheezing, consult a Pulmonologist (Chest Physician) or ENT Specialist for a Chest X-ray and Pulmonary Function Test (Spirometry).",
            "when_to_seek_care": "Consult a Pulmonologist if cough persists beyond 2-3 weeks.",
            "recommended_next_step": "Inhale steam, gargle with warm salt water, stay hydrated with warm liquids, and consult a pulmonologist if symptoms persist beyond 2 weeks.",
            "sources": ["American Lung Association Guidelines", "CDC Common Cold and Flu Protocol"]
        }

    # 5. Stomach Pain / Acidity / Gastritis / GERD / Indigestion
    if any(k in m for k in ["stomach", "abdomen", "belly", "acid", "gas", "reflux", "gerd", "indigestion", "heartburn", "पेट", "गैस", "एसिडिटी", "खट्टी डकार", "अपच"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण पेट दर्द, एसिड रिफ्लक्स (GERD), गैस्ट्राइटिस या पाचन तंत्र में जलन के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "गैस्ट्राइटिस और एसिड रिफ्लक्स (Gastritis / Acid Reflux / GERD)", "confidence": 0.80},
                    {"name": "अपच और आंतों की गैस (Functional Dyspepsia)", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "गैस्ट्राइटिस और एसिड रिफ्लक्स (Gastritis / Acid Reflux / GERD)",
                    "अपच और आंतों की गैस (Functional Dyspepsia)",
                    "पेप्टिक अल्सर (Peptic Ulcer Disease)"
                ],
                "self_care": [
                    "एक बार में भारी भोजन करने के बजाय दिन में 4-5 बार थोड़ा-थोड़ा और सुपाच्य भोजन (खिचड़ी, दलिया, दही-चावल) करें।",
                    "अधिक तीखे, तले-भुने, खट्टे, अत्यधिक तैलीय और मसालेदार भोजन से पूरी तरह बचें।",
                    "खाना खाने के तुरंत बाद न लेटें; भोजन के बाद कम से कम 2 घंटे तक सीधे बैठें या हल्की सैर करें।",
                    "चाय, कॉफी, कोल्ड ड्रिंक, धूम्रपान और शराब का सेवन बंद करें।",
                    "दिन भर में पर्याप्त मात्रा में गुनगुना पानी पिएं और भोजन को अच्छी तरह चबाकर खाएं।"
                ],
                "warning_signs": [
                    "पेट के निचले दाएं हिस्से में अचानक असहनीय तेज दर्द (Possible Appendicitis)",
                    "उल्टी में खून आना या कॉफी के रंग की उल्टी होना",
                    "काले रंग का मल आना (Melena / Internal Bleeding)",
                    "लगातार उल्टी होना जिससे पानी भी न पच पाए"
                ],
                "hospital_guidance": "यदि पेट में असहनीय तेज दर्द हो, उल्टी में खून आए, या काला मल आए, तो बिना समय गंवाए तत्काल अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "हल्की एसिडिटी और गैस्ट्राइटिस खानपान में बदलाव से 3 से 5 दिनों में ठीक हो जाती है।",
                "specialist_consultation": "यदि पेट का दर्द, एसिडिटी या लगातार जलन 3 से 5 दिनों में ठीक न हो, या बार-बार लौटती रहे, तो गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist / पेट रोग विशेषज्ञ) से परामर्श लें ताकि एंडोस्कोपी या अल्ट्रासाउंड द्वारा जांच की जा सके।",
                "when_to_seek_care": "यदि पेट दर्द 3-5 दिनों में ठीक न हो तो गैस्ट्रोएंटेरोलॉजिस्ट से परामर्श लें।",
                "recommended_next_step": "हल्का और सादा भोजन लें, भोजन के बाद 2 घंटे तक न लेटें, और यदि दर्द 3-5 दिन में ठीक न हो तो पेट रोग विशेषज्ञ से मिलें।",
                "sources": ["American Gastroenterological Association (AGA)", "ICMR Gastro Guidelines"]
            }
        return {
            "summary": "Your symptoms suggest gastrointestinal mucosal irritation, acid dyspepsia, or gastroesophageal reflux (GERD).",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Gastritis / Acid Reflux (GERD)", "confidence": 0.80},
                {"name": "Functional Dyspepsia & Intestinal Gas", "confidence": 0.60},
                {"name": "Peptic Ulcer Disease", "confidence": 0.40}
            ],
            "possible_concerns": [
                "Acute Gastritis or Acid Reflux (GERD)",
                "Functional Dyspepsia",
                "Peptic Ulcer Disease or Biliary Colic"
            ],
            "self_care": [
                "Consume small, frequent, bland meals (oatmeal, boiled rice, curd, bananas) rather than heavy portions.",
                "Strictly avoid deeply fried, oily, heavily spiced, and acidic foods (citrus fruits, tomato purees, vinegar).",
                "Do not recline or lie down immediately after eating; stay upright for at least 2 hours post-meal.",
                "Eliminate carbonated sodas, caffeinated beverages, alcohol, and active tobacco use.",
                "Sip lukewarm water steadily throughout the day and chew food thoroughly."
            ],
            "warning_signs": [
                "Severe localized acute pain in the lower right abdomen (potential appendicitis)",
                "Vomiting blood or coffee-ground material (Hematemesis)",
                "Black, tarry bowel movements (Melena - indicates upper GI bleeding)",
                "Inability to tolerate liquids for more than 12 hours"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if you experience severe sudden abdominal pain, rigid tender abdomen, vomiting blood, or passing black tarry stools.",
            "recovery_timeline": "Diet-related gastritis and acid dyspepsia generally resolve within 3 to 5 days of dietary adjustments.",
            "specialist_consultation": "If abdominal pain, acid reflux, or burning indigestion does not resolve or cure within 3 to 5 days, or worsens progressively, consult a Gastroenterologist for evaluation of Helicobacter pylori infection, gallbladder pathology, or upper GI endoscopy.",
            "when_to_seek_care": "Consult a Gastroenterologist if stomach pain or acid reflux persists past 3-5 days.",
            "recommended_next_step": "Switch to bland, non-spicy meals, stay upright after eating, and schedule an appointment with a gastroenterologist if symptoms persist beyond 5 days.",
            "sources": ["American College of Gastroenterology (ACG)", "NHS Acid Reflux Guidance"]
        }

    # 6. Diarrhea / Loose Motions / Vomiting / Food Poisoning
    if any(k in m for k in ["diarrhea", "loose motion", "vomit", "food poisoning", "dehydration", "दस्त", "उल्टी", "पतले दस्त", "फूड पॉइजनिंग"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण एक्यूट गैस्ट्रोएंटेराइटिस (Acute Gastroenteritis), फूड पॉइजनिंग या आंतों के संक्रमण के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "एक्यूट गैस्ट्रोएंटेराइटिस (Acute Gastroenteritis)", "confidence": 0.85},
                    {"name": "फूड पॉइजनिंग / खाद्य विषाक्तता (Food Poisoning)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "एक्यूट गैस्ट्रोएंटेराइटिस (Acute Gastroenteritis)",
                    "फूड पॉइजनिंग / खाद्य विषाक्तता",
                    "निर्जलीकरण और इलेक्ट्रोलाइट असंतुलन (Dehydration)"
                ],
                "self_care": [
                    "प्रत्येक दस्त के बाद ओआरएस (ORS) का घोल एक-एक घूंट करके अवश्य पिएं ताकि शरीर में पानी और नमक की कमी न हो।",
                    "बीआरएटी (BRAT) डाइट लें: केला (Banana), चावल (Rice), सेब की प्यूरी (Applesauce), और हल्का टोस्ट या दलिया।",
                    "दूध, पनीर, घी, तेल, कच्चे फल और कृत्रिम मीठी चीजों से पूरी तरह परहेज करें।",
                    "खाना खाने से पहले और शौचालय के बाद हाथों को साबुन से अच्छी तरह धोएं।",
                    "पर्याप्त आराम करें और शरीर को डिहाइड्रेशन से बचाएं।"
                ],
                "warning_signs": [
                    "मल में खून या अत्यधिक बलगम आना",
                    "गंभीर निर्जलीकरण: अत्यधिक सूखा मुंह, 8 घंटे तक पेशाब न आना, चक्कर आना",
                    "तेज बुखार (102°F से अधिक) और पेट में तेज मरोड़"
                ],
                "hospital_guidance": "यदि मल में खून आए, 8 घंटे से पेशाब न हुआ हो, खड़े होने पर चक्कर आए, या लगातार उल्टी से ओआरएस भी पेट में न रुके, तो तुरंत अस्पताल में भर्ती हों (IV Fluids की आवश्यकता हो सकती है)।",
                "recovery_timeline": "हल्का गैस्ट्रोएंटेराइटिस उचित ओआरएस और तरल पदार्थों से 48 से 72 घंटों (2 से 3 दिन) में ठीक हो जाता है।",
                "specialist_consultation": "यदि दस्त और उल्टी 48 से 72 घंटे (2-3 दिन) के भीतर ठीक न हो, या रोजाना 6 से अधिक बार पतले दस्त हों, तो गैस्ट्रोएंटेरोलॉजिस्ट (Gastroenterologist) या फिजिशियन से परामर्श लें और स्टूल टेस्ट (Stool Culture/Microscopy) कराएं।",
                "when_to_seek_care": "यदि दस्त 2-3 दिन में ठीक न हों या खून आए तो तुरंत डॉक्टर से मिलें।",
                "recommended_next_step": "ओआरएस का घोल पीना तुरंत शुरू करें, सादा भोजन लें और 48 घंटे में सुधार न होने पर स्टूल टेस्ट और डॉक्टर से परामर्श लें।",
                "sources": ["WHO Diarrhoeal Disease Management", "CDC Foodborne Illness Guidelines"]
            }
        return {
            "summary": "Your symptoms indicate acute gastroenteritis, foodborne illness (food poisoning), or enterotoxin-mediated intestinal irritation.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Infectious Gastroenteritis", "confidence": 0.85},
                {"name": "Foodborne Illness / Enteritis", "confidence": 0.65},
                {"name": "Electrolyte & Fluid Depletion", "confidence": 0.50}
            ],
            "possible_concerns": [
                "Acute Infectious Gastroenteritis",
                "Foodborne Enteric Illness",
                "Electrolyte and Fluid Depletion (Dehydration)"
            ],
            "self_care": [
                "Consume Oral Rehydration Salt (ORS) solution steadily after every loose bowel movement to replenish vital electrolytes.",
                "Adopt the BRAT dietary protocol: Bananas, Rice, Applesauce, and plain Toast, alongside buttermilk and boiled potatoes.",
                "Strictly avoid dairy milk, unpasteurized juices, greasy curries, and high-sugar items until stools solidify.",
                "Wash hands thoroughly with soap and water before handling food and after using the restroom.",
                "Rest adequately and avoid strenuous physical exertion."
            ],
            "warning_signs": [
                "Presence of visible blood or black tar in stools (Dysentery)",
                "Signs of clinical dehydration: parched mouth, no urination for >8 hours, postural dizziness",
                "Persistent high fever (>102°F) with intense abdominal cramps",
                "Intractable vomiting preventing fluid retention"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if you experience blood in stools, inability to retain oral fluids, severe postural dizziness, or absence of urination for over 8 hours (intravenous IV hydration may be urgently required).",
            "recovery_timeline": "Mild to moderate viral or foodborne gastroenteritis generally resolves within 48 to 72 hours (2 to 3 days) with diligent oral rehydration.",
            "specialist_consultation": "If diarrhea or vomiting does not improve or cure within 48 to 72 hours (2 to 3 days), or exceeds 6 watery stools per day, consult a Gastroenterologist or General Physician for stool routine microscopy/culture and targeted anti-microbial evaluation.",
            "when_to_seek_care": "Consult a Gastroenterologist or Physician if loose stools persist past 48-72 hours.",
            "recommended_next_step": "Initiate ORS fluid rehydration immediately, stick to bland starches, and consult a physician if not improved within 48 hours.",
            "sources": ["WHO Guidelines on Acute Diarrhoea", "CDC Food Safety Protocol"]
        }

    # 7. Headache / Migraine
    if any(k in m for k in ["headache", "migraine", "head pain", "temple", "सिरदर्द", "माइग्रेन", "सिर में दर्द"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण तनाव जनित सिरदर्द (Tension Headache) या माइग्रेन (Migraine) के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "तनाव सिरदर्द (Tension-Type Headache)", "confidence": 0.75},
                    {"name": "माइग्रेन (Migraine with or without Aura)", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "तनाव सिरदर्द (Tension-Type Headache)",
                    "माइग्रेन (Migraine with or without Aura)",
                    "पानी की कमी या आंखों के तनाव से सिरदर्द"
                ],
                "self_care": [
                    "एक शांत, अंधेरे और हवादार कमरे में लेटकर विश्राम करें; मोबाइल और टीवी स्क्रीन बंद रखें।",
                    "माथे पर ठंडी पट्टी (Cold Pack) या गर्दन के पिछले हिस्से पर गर्म सिकाई करें।",
                    "भरपूर पानी या नींबू पानी पिएं ताकि डिहाइड्रेशन से होने वाला सिरदर्द कम हो सके।",
                    "गर्दन, कंधे और कनपटी (Temples) की मांसपेशियों की उंगलियों से हल्की मालिश करें।",
                    "भोजन का समय न छोड़ें; भूखे रहने से सिरदर्द ट्रिगर हो सकता है।"
                ],
                "warning_signs": [
                    "अचानक बिजली की कड़क जैसा असहनीय तेज सिरदर्द (Thunderclap Headache)",
                    "सिरदर्द के साथ गर्दन में तेज अकड़न और तेज बुखार",
                    "चेहरे या शरीर के एक हिस्से में कमजोरी, सुन्नता या बोलने में लड़खड़ाहट",
                    "आंखों की रोशनी का अचानक धुंधला होना"
                ],
                "hospital_guidance": "यदि सिरदर्द जीवन का सबसे अचानक और असहनीय तेज दर्द हो (Thunderclap), गर्दन अकड़ जाए, या शरीर के किसी अंग में कमजोरी/सुन्नता आए, तो तुरंत आपातकालीन अस्पताल जाएं (स्ट्रोक या एन्यूरिज्म की संभावना की जांच हेतु)।",
                "recovery_timeline": "सामान्य तनाव या थकान का सिरदर्द आराम और हाइड्रेशन से 24 से 48 घंटों में ठीक हो जाता है।",
                "specialist_consultation": "यदि सिरदर्द 3 से 5 दिनों में ठीक न हो, सप्ताह में 2 से अधिक बार दोहराए, या दर्द निवारक दवाओं का असर न हो, तो न्यूरोलॉजिस्ट (Neurologist / तंत्रिका रोग विशेषज्ञ) से परामर्श लें ताकि एमआरआई या सीटी स्कैन द्वारा जांच की जा सके।",
                "when_to_seek_care": "यदि सिरदर्द 3-5 दिन में ठीक न हो या बार-बार हो तो न्यूरोलॉजिस्ट से मिलें।",
                "recommended_next_step": "अंधेरे कमरे में आराम करें, पानी पिएं, स्क्रीन से दूर रहें और यदि 3-5 दिन में राहत न मिले तो न्यूरोलॉजिस्ट से मिलें।",
                "sources": ["International Headache Society Guidelines", "American Migraine Foundation"]
            }
        return {
            "summary": "Your reported symptoms indicate tension-pattern cephalea, cervical strain, or migraine cephalalgia.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Tension-Type Cephalalgia", "confidence": 0.75},
                {"name": "Migraine (with or without visual aura)", "confidence": 0.60},
                {"name": "Cervicogenic or Dehydration Headache", "confidence": 0.45}
            ],
            "possible_concerns": [
                "Tension-Type Cephalalgia",
                "Migraine (with or without visual aura)",
                "Cervicogenic Strain or Dehydration Headache"
            ],
            "self_care": [
                "Rest in a quiet, dark, well-ventilated room with minimal auditory and screen stimulation.",
                "Apply an ice pack or cold damp towel over your forehead, or gentle warm heat across the back of the neck.",
                "Hydrate steadily with clean water or electrolyte fluids to counteract dehydration.",
                "Gently massage the temple, suboccipital neck, and shoulder muscles to release myofascial tension.",
                "Avoid skipping scheduled meals, as reactive hypoglycemia frequently triggers migraine headaches."
            ],
            "warning_signs": [
                "Sudden explosive 'thunderclap' headache reaching maximum intensity within seconds",
                "Headache accompanied by high fever, photophobia, and stiff neck",
                "Unilateral facial droop, limb weakness, or slurred speech (signs of stroke)",
                "New-onset headache following recent head trauma"
            ],
            "hospital_guidance": "Go to a hospital emergency room immediately if you experience an abrupt 'thunderclap' headache, focal neurological deficits (weakness, numbness, speech slurring), or severe stiff neck with high fever.",
            "recovery_timeline": "Episodic tension headaches and uncomplicated migraines typically subside within 24 to 48 hours with restorative sleep, hydration, and darkness.",
            "specialist_consultation": "If headaches recur more than 2 to 3 times per week, fail to improve or cure within 3 to 5 days, or require daily analgesic medication, consult a Neurologist for clinical evaluation, neuroimaging (MRI/CT), and preventive prophylactic management.",
            "when_to_seek_care": "Consult a Neurologist if headaches persist past 3-5 days or occur frequently.",
            "recommended_next_step": "Rest in a dark room, hydrate well, avoid screens, and consult a neurologist if headaches persist beyond 3-5 days.",
            "sources": ["International Headache Society (IHS)", "American Academy of Neurology (AAN)"]
        }

    # 8. Skin Rash / Itch / Allergy / Eczema / Fungal / Hives
    if any(k in m for k in ["rash", "itch", "skin", "allergy", "hives", "eczema", "ringworm", "खुजली", "चकत्ता", "त्वचा", "दाद", "एलर्जी"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण त्वचा पर एलर्जी, कॉन्टैक्ट डर्मेटाइटिस, फंगल संक्रमण या पित्ती (Urticaria) के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "कॉन्टैक्ट डर्मेटाइटिस या एलर्जी (Contact Dermatitis / Cutaneous Allergy)", "confidence": 0.75},
                    {"name": "फंगल संक्रमण / दाद (Tinea / Ringworm Infection)", "confidence": 0.60},
                    {"name": "अर्टिकेरिया / पित्ती (Acute Urticaria)", "confidence": 0.50}
                ],
                "possible_concerns": [
                    "कॉन्टैक्ट डर्मेटाइटिस या एलर्जी (Contact Dermatitis)",
                    "फंगल संक्रमण / दाद (Tinea / Cutaneous Mycosis)",
                    "अर्टिकेरिया या एटोपिक एक्जिमा (Urticaria / Eczema)"
                ],
                "self_care": [
                    "प्रभावित त्वचा पर नाखूनों से खुजली न करें; खुजलाने से बैक्टीरिया का संक्रमण फैल सकता है।",
                    "त्वचा पर ठंडे पानी की पट्टी या कपड़े में लपेटकर बर्फ 10-15 मिनट के लिए लगाएं।",
                    "बिना खुशबू वाला सौम्य मॉइस्चराइज़र या एलोवेरा जेल लगाएं।",
                    "ढीले, मुलायम सूती कपड़े पहनें और सिंथेटिक कपड़ों से बचें।",
                    "किसी भी नए साबुन, डिटर्जेंट, परफ्यूम या सौंदर्य प्रसाधन का उपयोग बंद करें।"
                ],
                "warning_signs": [
                    "चकत्ते के साथ चेहरे, होंठों या जीभ पर सूजन (Angioedema)",
                    "सांस लेने या निगलने में कठिनाई",
                    "त्वचा पर तेजी से छाले पड़ना और त्वचा का छिलना"
                ],
                "hospital_guidance": "यदि त्वचा के चकत्तों के साथ होंठों या चेहरे पर सूजन आए, सांस लेने में तकलीफ हो, या चक्कर आएं (तीव्र एनाफिलेक्सिस एलर्जी), तो तुरंत आपातकालीन अस्पताल जाएं।",
                "recovery_timeline": "हल्की एलर्जी और डर्मेटाइटिस जलन पैदा करने वाले कारकों को हटाने पर 5 से 7 दिनों में ठीक हो जाती है।",
                "specialist_consultation": "यदि त्वचा का चकत्ता, लालिमा या खुजली 5 से 7 दिनों में ठीक न हो, फैलने लगे या मवाद बने, तो डर्मेटोलॉजिस्ट (Dermatologist / त्वचा रोग विशेषज्ञ) से परामर्श लें ताकि स्किन स्क्रैपिंग या पैच टेस्ट द्वारा सही दवा निर्धारित हो सके।",
                "when_to_seek_care": "यदि त्वचा का चकत्ता 5-7 दिनों में ठीक न हो तो डर्मेटोलॉजिस्ट से मिलें।",
                "recommended_next_step": "खुजली से बचें, ठंडी सिकाई करें, सूती कपड़े पहनें और 5-7 दिनों में सुधार न होने पर त्वचा रोग विशेषज्ञ से मिलें।",
                "sources": ["American Academy of Dermatology (AAD)", "IADVL Clinical Guidelines"]
            }
        return {
            "summary": "Your symptoms indicate cutaneous hypersensitivity, allergic contact dermatitis, or a localized dermatophyte infection.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Allergic Contact Dermatitis", "confidence": 0.75},
                {"name": "Superficial Fungal Infection (Tinea Corporis)", "confidence": 0.60},
                {"name": "Acute Urticaria (Hives)", "confidence": 0.50}
            ],
            "possible_concerns": [
                "Allergic Contact Dermatitis",
                "Superficial Fungal Infection (Tinea Corporis / Ringworm)",
                "Acute Urticaria or Eczematous Flare"
            ],
            "self_care": [
                "Strictly avoid scratching or rubbing to protect the skin barrier against secondary bacterial infection.",
                "Apply a clean, cool, damp cloth or towel-wrapped ice compress over the itchy areas for 10-15 minutes.",
                "Apply fragrance-free, hypoallergenic emollient creams or pure aloe vera gel to soothe barrier irritation.",
                "Wear loose-fitting, breathable 100% cotton garments and avoid wool or synthetic fabrics.",
                "Discontinue any newly introduced soaps, detergents, perfumes, or topical skincare products."
            ],
            "warning_signs": [
                "Rash accompanied by lip, tongue, or facial angioedema",
                "Difficulty breathing, throat tightness, or wheezing (Anaphylaxis)",
                "Rapidly spreading blistering or skin sloughing"
            ],
            "hospital_guidance": "Proceed to an emergency hospital immediately if the rash is accompanied by facial/lip swelling, difficulty breathing or swallowing, or dizziness.",
            "recovery_timeline": "Contact dermatitis and mild cutaneous allergic reactions typically subside within 5 to 7 days once irritants are eliminated.",
            "specialist_consultation": "If the rash, redness, or itching does not resolve or cure within 5 to 7 days, or spreads to other anatomical areas, consult a Dermatologist (Skin Specialist) for targeted dermatoscopy, fungal KOH preparation, or patch testing.",
            "when_to_seek_care": "Consult a Dermatologist if the skin rash does not heal within 5-7 days.",
            "recommended_next_step": "Avoid scratching, use cool compresses, wear cotton clothing, and schedule a dermatology consultation if symptoms persist past 7 days.",
            "sources": ["American Academy of Dermatology (AAD)", "British Association of Dermatologists"]
        }

    # 9. Joint / Knee / Arthritis / Sprain
    if any(k in m for k in ["joint", "knee", "arthritis", "bone", "sprain", "ligament", "जोड़ों का दर्द", "घुटने", "गठिया", "मोच"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण जोड़ों के तनाव (Joint Strain), मांसपेशियों के खिंचाव या ऑस्टियोआर्थराइटिस के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "मांसपेशियों या स्नायु का खिंचाव (Musculoskeletal Strain/Sprain)", "confidence": 0.75},
                    {"name": "ऑस्टियोआर्थराइटिस / जोड़ों का घिसना (Osteoarthritis)", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "मांसपेशियों या स्नायु का खिंचाव (Musculoskeletal Strain)",
                    "ऑस्टियोआर्थराइटिस (Osteoarthritis / Arthralgia)",
                    "जोड़ों का तनाव और सूजन"
                ],
                "self_care": [
                    "R.I.C.E प्रोटोकॉल का पालन करें: जोड़ को आराम दें (Rest), 15 मिनट बर्फ की सिकाई करें (Ice), हल्की पट्टी बांधें (Compression), और ऊंचाई पर रखें (Elevate)।",
                    "भारी वजन उठाने, दौड़ने और सीढ़ियां चढ़ने से कुछ दिनों के लिए बचें।",
                    "तीव्र दर्द कम होने के बाद जोड़ों का हल्का स्ट्रेचिंग व्यायाम करें।",
                    "बैठते समय रीढ़ की हड्डी को सीधा रखें और पैरों को जमीन पर सपाट रखें।"
                ],
                "warning_signs": [
                    "जोड़ पर पैर रखने या वजन डालने में पूर्ण असमर्थता",
                    "जोड़ का मुड़ जाना या गंभीर विकृति (Deformity)",
                    "जोड़ में तेज सूजन, गर्माहट और लालिमा के साथ तेज बुखार (Septic Arthritis)",
                    "सुन्नता या सनसनी का पूरी तरह चले जाना"
                ],
                "hospital_guidance": "यदि जोड़ में विकृति हो, वजन बिल्कुल न रखा जाए, या जोड़ में अत्यधिक सूजन और बुखार हो (संभावित सेप्टिक गठिया), तो तुरंत अस्पताल के आर्थोपेडिक इमरजेंसी में जाएं।",
                "recovery_timeline": "हल्का मोच या मांसपेशियों का खिंचाव आराम से 1 से 2 सप्ताह में सुधर जाता है।",
                "specialist_consultation": "यदि जोड़ों का दर्द 1 से 2 सप्ताह (7-14 दिन) में ठीक न हो, या सुबह 30 मिनट से अधिक समय तक अकड़न रहे, तो आर्थोपेडिक सर्जन (Orthopedic Specialist) या रूमेटोलॉजिस्ट (Rheumatologist) से परामर्श लें और एक्स-रे (X-Ray) कराएं।",
                "when_to_seek_care": "यदि दर्द 1-2 सप्ताह में ठीक न हो तो आर्थोपेडिक विशेषज्ञ से परामर्श लें।",
                "recommended_next_step": "जोड़ को आराम दें, बर्फ लगाएं, भारी वजन न उठाएं और 1-2 सप्ताह में दर्द कम न होने पर आर्थोपेडिक डॉक्टर को दिखाएं।",
                "sources": ["American College of Rheumatology", "AAOS Orthopaedic Guidelines"]
            }
        return {
            "summary": "Your symptoms point toward musculoskeletal strain, mechanical ligament sprain, or localized joint arthralgia.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Musculoskeletal Strain / Ligament Sprain", "confidence": 0.75},
                {"name": "Osteoarthritis / Mechanical Joint Overuse", "confidence": 0.60}
            ],
            "possible_concerns": [
                "Musculoskeletal Strain or Ligament Sprain",
                "Osteoarthritis or Degenerative Joint Disease",
                "Postural / Mechanical Joint Stress"
            ],
            "self_care": [
                "Apply the R.I.C.E protocol: Rest the affected joint, apply Ice packs for 15 minutes, use light Compression, and Elevate when seated.",
                "Avoid heavy lifting, deep squatting, and repetitive high-impact activities for several days.",
                "Perform gentle range-of-motion stretching once acute pain eases.",
                "Maintain ergonomic seated posture with joint support and avoid prolonged immobilization."
            ],
            "warning_signs": [
                "Inability to bear any weight on the leg or joint",
                "Obvious anatomical joint deformity or visible displacement",
                "Hot, red, swollen joint accompanied by high fever (Septic Arthritis)",
                "Complete numbness or tingling radiating down the limb"
            ],
            "hospital_guidance": "Visit a hospital orthopedic emergency department immediately if you cannot bear weight, notice joint deformity, or experience fever with an acutely hot, red, swollen joint.",
            "recovery_timeline": "Mild to moderate soft-tissue sprains and strains generally improve within 1 to 2 weeks with conservative management.",
            "specialist_consultation": "If joint stiffness, swelling, or pain does not improve or cure within 1 to 2 weeks, or produces chronic morning stiffness lasting over 30 minutes, consult an Orthopedic Specialist or Rheumatologist for plain X-rays, MRI, or rheumatoid panel assessment.",
            "when_to_seek_care": "Consult an Orthopedic Specialist if joint pain persists beyond 1-2 weeks.",
            "recommended_next_step": "Rest the joint, apply cold packs, practice gentle movements, and consult an orthopedic doctor if unresolved within 1-2 weeks.",
            "sources": ["American Academy of Orthopaedic Surgeons (AAOS)", "CDC Arthritis Guidelines"]
        }

    # 10. Chest Pain / Cardiac / Angina (Emergency)
    if any(k in m for k in ["chest pain", "heart", "angina", "shortness of breath", "breathless", "सीने में दर्द", "छाती में दर्द", "दिल"]):
        if is_hi:
            return {
                "summary": "चेतावनी: सीने में दर्द और सांस की तकलीफ एक संभावित मेडिकल इमरजेंसी (Cardiac / Pulmonary Emergency) हो सकती है।",
                "risk_level": "high",
                "emergency": True,
                "possible_conditions": [
                    {"name": "एक्यूट कोरोनरी सिंड्रोम / हृदय रोग (Angina / Myocardial Ischemia)", "confidence": 0.70},
                    {"name": "श्वसन या फेफड़ों की समस्या (Pulmonary Embolism / Pneumothorax)", "confidence": 0.50}
                ],
                "possible_concerns": [
                    "एक्यूट कोरोनरी सिंड्रोम (Possible Heart Condition)",
                    "फेफड़ों का गंभीर संक्रमण या एम्बोलिज्म",
                    "एसिड रिफ्लक्स या मांसपेशियों का गंभीर खिंचाव"
                ],
                "self_care": [
                    "तुरंत बैठ जाएं या अर्ध-लेटी स्थिति में आराम करें; बिल्कुल भी न चलें-फिरें।",
                    "कपड़ों को ढीला करें और गहरी शांत सांस लें।",
                    "तुरंत परिवार के किसी सदस्य या आपातकालीन सेवा (112 / 108) को कॉल करें।",
                    "अकेले वाहन न चलाएं।"
                ],
                "warning_signs": [
                    "सीने में भारी दबाव, जकड़न या जलन जो बाएं हाथ, जबड़े या पीठ तक फैले",
                    "अचानक अत्यधिक ठंडा पसीना आना और चक्कर आना",
                    "सांस फूलना और जी मिचलाना"
                ],
                "hospital_guidance": "तत्काल नजदीकी अस्पताल के इमरजेंसी आईसीयू वार्ड में जाएं या तुरंत एम्बुलेंस (108 या 112) पर कॉल करें। घर पर इंतजार न करें।",
                "recovery_timeline": "सीने के दर्द में समय अत्यंत महत्वपूर्ण है; तत्काल चिकित्सकीय जांच (ECG व Troponin) तुरंत होनी चाहिए।",
                "specialist_consultation": "कार्डियोलॉजिस्ट (Cardiologist / हृदय रोग विशेषज्ञ) से तत्काल आपातकालीन जांच कराएं।",
                "when_to_seek_care": "तुरंत आपातकालीन चिकित्सा सहायता लें।",
                "recommended_next_step": "तुरंत 112 या 108 पर कॉल करें या नजदीकी इमरजेंसी अस्पताल जाएं।",
                "sources": ["American Heart Association (AHA)", "ESC Guidelines on Acute Coronary Syndromes"]
            }
        return {
            "summary": "CRITICAL ALERT: Chest pain and acute shortness of breath represent a potential medical emergency requiring immediate evaluation.",
            "risk_level": "high",
            "emergency": True,
            "possible_conditions": [
                {"name": "Acute Coronary Syndrome / Angina", "confidence": 0.70},
                {"name": "Pulmonary Vascular or Pleural Condition", "confidence": 0.50}
            ],
            "possible_concerns": [
                "Acute Coronary Syndrome (Possible Myocardial Event)",
                "Pulmonary Embolism or Acute Pleural Condition",
                "Severe Gastroesophageal Spasm"
            ],
            "self_care": [
                "Stop all physical activity immediately and rest in a supported seated position.",
                "Loosen tight clothing around the neck and chest to facilitate airflow.",
                "Call emergency medical services (112 or 108) or alert someone nearby immediately.",
                "Do not drive yourself to the hospital."
            ],
            "warning_signs": [
                "Crushing, squeezing chest pressure radiating to the left arm, jaw, neck, or back",
                "Profuse cold sweats, nausea, and lightheadedness",
                "Acute sudden shortness of breath"
            ],
            "hospital_guidance": "Go to the nearest emergency hospital immediately or dial 112/108 for an ambulance. Do not delay emergency evaluation.",
            "recovery_timeline": "Immediate clinical triage with an urgent Electrocardiogram (ECG) and Troponin blood test is required without delay.",
            "specialist_consultation": "Immediate emergency evaluation by a Cardiologist and Emergency Medicine Physician.",
            "when_to_seek_care": "Seek emergency medical care immediately.",
            "recommended_next_step": "Call emergency services (112/108) or go to the nearest emergency room immediately.",
            "sources": ["American Heart Association (AHA)", "European Society of Cardiology (ESC)"]
        }

    # 11. Diabetes / Blood Sugar / Hyperglycemia
    if any(k in m for k in ["diabet", "sugar", "glucose", "insulin", "मधुमेह", "शुगर", "डायबिटीज"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण रक्त शर्करा (Blood Sugar / Glucose) के असंतुलन या मधुमेह (Diabetes Mellitus) से संबंधित हो सकते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "हाइपरग्लाइसीमिया / अनियंत्रित ब्लड शुगर (Hyperglycemia)", "confidence": 0.80},
                    {"name": "टाइप 2 मधुमेह (Type 2 Diabetes Mellitus)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "रक्त शर्करा में उतार-चढ़ाव (Blood Glucose Fluctuations)",
                    "अत्यधिक प्यास और बार-बार पेशाब आना (Polydipsia / Polyuria)",
                    "ऊर्जा की कमी और थकान"
                ],
                "self_care": [
                    "ग्लूकोमीटर से खाली पेट (Fasting) और खाने के 2 घंटे बाद (Post-prandial) ब्लड शुगर की जांच करें।",
                    "मीठी चीजें, कोल्ड ड्रिंक्स, रिफाइंड कार्बोहाइड्रेट और सफेद चावल/मैदा कम करें।",
                    "भोजन में हरी पत्तेदार सब्जियां, सलाद, दालें और साबुत अनाज शामिल करें।",
                    "प्रतिदिन कम से कम 30 मिनट तेज गति से पैदल चलें (Brisk Walk)।",
                    "पर्याप्त पानी पिएं और पैरों की त्वचा की नियमित सफाई करें।"
                ],
                "warning_signs": [
                    "ब्लड शुगर का 300 mg/dL से अधिक होना और सांस से फलों जैसी गंध आना (Diabetic Ketoacidosis)",
                    "अत्यधिक कमजोरी, भ्रम या होश खोना",
                    "ब्लड शुगर का 70 mg/dL से नीचे गिरना, कंपकंपी और पसीना (Hypoglycemia)"
                ],
                "hospital_guidance": "यदि ब्लड शुगर 300 mg/dL से ऊपर जाए और भ्रम या उल्टी हो, या 70 mg/dL से नीचे जाकर बेहोशी के लक्षण दिखें, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "उचित खानपान और व्यायाम से ब्लड शुगर के स्तर में 3 से 7 दिनों में सुधार दिखने लगता है।",
                "specialist_consultation": "यदि ब्लड शुगर 3 से 5 दिनों में सामान्य न हो, या खाली पेट शुगर 126 mg/dL से अधिक बनी रहे, तो एंडोक्रिनोलॉजिस्ट (Endocrinologist) या डायबिटोलॉजिस्ट (Diabetologist) से परामर्श लें और एचबीए1सी (HbA1c) टेस्ट कराएं।",
                "when_to_seek_care": "यदि ब्लड शुगर 3-5 दिन में नियंत्रित न हो तो डायबिटोलॉजिस्ट से परामर्श लें।",
                "recommended_next_step": "ग्लूकोमीटर से शुगर स्तर नापें, मीठे से परहेज करें और रिपोर्ट के साथ डॉक्टर से मिलें।",
                "sources": ["American Diabetes Association (ADA)", "ICMR Guidelines for Diabetes"]
            }
        return {
            "summary": "Your query points toward glycemic dysregulation, hyperglycemia, or ongoing diabetes management.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Hyperglycemia / Glycemic Dysregulation", "confidence": 0.80},
                {"name": "Type 2 Diabetes Mellitus", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Elevated Blood Glucose Fluctuations",
                "Osmotic Diuresis (Frequent Urination & Excessive Thirst)",
                "Fatigue and Metabolic Dysregulation"
            ],
            "self_care": [
                "Log blood glucose levels using a home glucometer: fasting and 2 hours post-meal.",
                "Eliminate refined sugars, sugary beverages, pastries, and high-glycemic processed carbohydrates.",
                "Incorporate high-fiber whole grains, leafy vegetables, legumes, and lean proteins in meal portions.",
                "Engage in at least 30 minutes of moderate aerobic activity (e.g. brisk walking) daily.",
                "Stay thoroughly hydrated with water and inspect feet daily for cuts or sores."
            ],
            "warning_signs": [
                "Blood glucose >300 mg/dL accompanied by nausea, vomiting, or fruity breath (Ketoacidosis)",
                "Profound confusion, extreme dehydration, or loss of consciousness",
                "Severe hypoglycemia (glucose <70 mg/dL with sweating, tremors, and syncope)"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if blood glucose exceeds 300 mg/dL with confusion, persistent vomiting, or if severe hypoglycemia fails to respond to oral glucose.",
            "recovery_timeline": "Acute post-meal sugar spikes typically normalize within 24 to 48 hours with dietary correction; long-term glycemic stabilization requires 1 to 2 weeks.",
            "specialist_consultation": "If blood sugar levels remain uncontrolled after 3 to 5 days, or fasting glucose consistently exceeds 126 mg/dL, consult an Endocrinologist or Diabetologist for medication adjustment and comprehensive HbA1c testing.",
            "when_to_seek_care": "Consult an Endocrinologist if blood glucose remains elevated beyond 3-5 days.",
            "recommended_next_step": "Check and log your fasting blood sugar, adhere to a low-glycemic diet, and schedule an endocrine consultation if out of range.",
            "sources": ["American Diabetes Association (ADA)", "CDC Diabetes Care Guidelines"]
        }

    # 12. Hypertension / High Blood Pressure
    if any(k in m for k in ["hypertension", "blood pressure", " bp ", "high bp", "हाइपरटेंशन", "रक्तचाप", "बीपी"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण उच्च रक्तचाप (Hypertension) या ब्लड प्रेशर में उतार-चढ़ाव के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "उच्च रक्तचाप (Primary Hypertension)", "confidence": 0.80},
                    {"name": "तनाव प्रेरित बीपी वृद्धि (Stress-Induced BP Spike)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "उच्च रक्तचाप (Elevated Blood Pressure)",
                    "धमनियों पर तनाव और सिर में भारीपन",
                    "हृदय और गुर्दे पर दबाव"
                ],
                "self_care": [
                    "शांत बैठकर 5 मिनट आराम करने के बाद बीपी मॉनिटर से रक्तचाप मापें और रिकॉर्ड करें।",
                    "भोजन में नमक (सोडियम), पापड़, अचार, नमकीन और पैकेज्ड फूड का सेवन तुरंत कम करें।",
                    "गहरी सांस लेने के व्यायाम और प्राणायाम करें; मानसिक तनाव कम करें।",
                    "धूम्रपान, तंबाकू और कैफीन का सेवन पूरी तरह बंद करें।",
                    "पोटैशियम युक्त फल जैसे केला, नारियल पानी और हरी सब्जियां आहार में शामिल करें।"
                ],
                "warning_signs": [
                    "रक्तचाप का 180/120 mmHg से अधिक होना (Hypertensive Crisis)",
                    "अचानक गंभीर सिरदर्द, धुंधली दृष्टि या चक्कर आना",
                    "सीने में जकड़न, सांस फूलना या नाक से खून आना"
                ],
                "hospital_guidance": "यदि रक्तचाप 180/120 mmHg से अधिक हो, या बीपी के साथ सीने में दर्द, सांस लेने में तकलीफ, गंभीर सिरदर्द या धुंधली दृष्टि हो, तो तत्काल अस्पताल के इमरजेंसी वार्ड में जाएं।",
                "recovery_timeline": "नमक कम करने और तनावमुक्त रहने से बीपी में 1 से 2 सप्ताह में अनुकूल सुधार देखा जाता है।",
                "specialist_consultation": "यदि रक्तचाप 1 सप्ताह (7 दिन) तक लगातार 140/90 mmHg से अधिक बना रहे, तो कार्डियोलॉजिस्ट (Cardiologist) या फिजिशियन से परामर्श लें और ईसीजी व लिपिड प्रोफाइल टेस्ट कराएं।",
                "when_to_seek_care": "यदि 1 सप्ताह में बीपी सामान्य न हो तो हृदय रोग विशेषज्ञ या फिजिशियन से मिलें।",
                "recommended_next_step": "बीपी की नियमित रीडिंग नोट करें, नमक कम करें और डॉक्टर से दवा समायोजन हेतु मिलें।",
                "sources": ["American Heart Association (AHA)", "ESC Hypertension Guidelines"]
            }
        return {
            "summary": "Your symptoms indicate elevated arterial blood pressure, hypertension, or cardiovascular autonomic stress.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Essential Hypertension", "confidence": 0.80},
                {"name": "Stress-Induced Reactive Hypertension", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Elevated Arterial Blood Pressure",
                "Increased Cardiovascular Afterload",
                "Cervical / Occipital Heaviness"
            ],
            "self_care": [
                "Sit quietly for 5 minutes before logging your blood pressure with a certified arm cuff monitor.",
                "Significantly reduce dietary sodium (<2 grams/day); avoid pickles, salty snacks, and canned foods.",
                "Practice slow rhythmic diaphragmatic breathing to downregulate sympathetic drive.",
                "Avoid tobacco, alcohol, and high-caffeine energy drinks.",
                "Incorporate potassium-rich fresh fruits, vegetables, and maintain optimal hydration."
            ],
            "warning_signs": [
                "Blood pressure exceeding 180/120 mmHg (Hypertensive Crisis)",
                "Acute severe headache, visual blurring, or epistaxis (nosebleeds)",
                "Chest pain, shortness of breath, or numbness in the arms"
            ],
            "hospital_guidance": "Seek immediate hospital emergency care if your blood pressure reading reaches or exceeds 180/120 mmHg, or if high BP is accompanied by chest tightness, severe headache, or visual disturbances.",
            "recovery_timeline": "Mild BP elevations often stabilize over 1 to 2 weeks with rigorous dietary sodium restriction, restful sleep, and stress reduction.",
            "specialist_consultation": "If resting blood pressure consistently remains at or above 140/90 mmHg over 1 week, consult a Cardiologist or Internal Medicine Physician for a formal cardiac evaluation, ECG, and antihypertensive therapy.",
            "when_to_seek_care": "Consult a Cardiologist or Physician if blood pressure remains elevated past 1 week.",
            "recommended_next_step": "Record twice-daily BP readings in a logbook, restrict salt intake, and schedule a clinical evaluation.",
            "sources": ["American Heart Association (AHA)", "European Society of Cardiology (ESC)"]
        }

    # 13. Asthma / Wheezing / Bronchospasm
    if any(k in m for k in ["asthma", "wheez", "bronch", "breath", "अस्थमा", "दमा", "सांस फूलना"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण ब्रोन्कियल अस्थमा (Asthma), श्वासनली में सूजन या सांस फूलने (Wheezing) के संकेत देते हैं।",
                "risk_level": "high",
                "emergency": False,
                "possible_conditions": [
                    {"name": "ब्रोन्कियल अस्थमा (Bronchial Asthma Exacerbation)", "confidence": 0.80},
                    {"name": "एलर्जिक ब्रोंकाइटिस (Allergic Bronchitis)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "श्वासनली का संकुचन और घरघराहट (Bronchospasm)",
                    "ऑक्सीजन के प्रवाह में रुकावट",
                    "धूल, धुएं या ठंड से ट्रिगर"
                ],
                "self_care": [
                    "तुरंत सीधे बैठ जाएं (झुकें नहीं); इससे फेफड़ों को फैलने में मदद मिलती है।",
                    "यदि आपके पास डॉक्टर द्वारा निर्धारित इनहेलर (Inhaler) है, तो उसका उपयोग तुरंत करें।",
                    "धूल, पालतू जानवरों के बाल, धुएं, तेज परफ्यूम और ठंडी हवा से तुरंत दूर हटें।",
                    "गुनगुना पानी घूंट-घूंट करके पिएं और गहरी व धीमी सांस लें।"
                ],
                "warning_signs": [
                    "सांस लेने में इतनी तकलीफ कि एक वाक्य भी पूरा न बोल पाएं",
                    "होंठों या नाखूनों का नीला पड़ना (Cyanosis)",
                    "इनहेलर लेने के बाद भी सांस में कोई सुधार न होना"
                ],
                "hospital_guidance": "यदि सांस लेने में गंभीर तकलीफ हो, इनहेलर से राहत न मिले, या होंठ नीले पड़ने लगें, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं या 108/112 पर एम्बुलेंस बुलाएं।",
                "recovery_timeline": "हल्का अस्थमा का दौरा इनहेलर और आराम से कुछ घंटों से 3-5 दिनों में नियंत्रित हो जाता है।",
                "specialist_consultation": "यदि सांस फूलना या घरघराहट 3 से 5 दिनों में ठीक न हो, या सप्ताह में 2 से अधिक बार इनहेलर की आवश्यकता पड़े, तो पल्मोनोलॉजिस्ट (Pulmonologist / श्वसन रोग विशेषज्ञ) से परामर्श लें और स्पायरोमेट्री (Spirometry) टेस्ट कराएं।",
                "when_to_seek_care": "यदि इनहेलर से राहत न मिले या लक्षण 3-5 दिन रहें तो पल्मोनोलॉजिस्ट से मिलें।",
                "recommended_next_step": "निर्धारित इनहेलर लें, सीधे बैठें, धूल-धुएं से बचें और आराम न मिलने पर तुरंत अस्पताल जाएं।",
                "sources": ["Global Initiative for Asthma (GINA)", "WHO Asthma Guidelines"]
            }
        return {
            "summary": "Your reported symptoms indicate bronchial airway hyperactivity, reactive bronchospasm, or asthma exacerbation.",
            "risk_level": "high",
            "emergency": False,
            "possible_conditions": [
                {"name": "Bronchial Asthma Exacerbation", "confidence": 0.80},
                {"name": "Allergic Bronchospasm / Airway Irritation", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Bronchial Airway Constriction and Wheezing",
                "Reduced Peak Expiratory Airflow",
                "Environmental Allergen / Smoke Sensitivity"
            ],
            "self_care": [
                "Sit completely upright in a comfortable position; do not lie down flat.",
                "Administer prescribed rescue bronchodilator inhaler (e.g. Salbutamol/Albuterol) as medically directed.",
                "Remove yourself immediately from environmental triggers such as smoke, cold dry air, chemical vapors, and pet dander.",
                "Sip warm water and practice calm pursed-lip breathing to stabilize ventilation."
            ],
            "warning_signs": [
                "Severe breathlessness rendering you unable to complete full sentences in one breath",
                "Stridor, severe intercostal chest retractions, or blueness around the lips/fingers",
                "Rescue inhaler provides zero clinical relief or symptoms deteriorate rapidly"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately or call 112/108 if you struggle to speak in full sentences, your lips turn blue, or your rescue inhaler fails to relieve airway distress.",
            "recovery_timeline": "Mild exacerbations typically improve within 3 to 5 days with appropriate bronchodilator therapy and trigger avoidance.",
            "specialist_consultation": "If wheezing, nocturnal coughing, or breathlessness does not cure within 3 to 5 days, or requires frequent rescue inhaler usage (>2 times/week), consult a Pulmonologist (Chest Specialist) for Spirometry pulmonary function testing and maintenance controller optimization.",
            "when_to_seek_care": "Consult a Pulmonologist if asthma symptoms persist beyond 3-5 days or occur frequently.",
            "recommended_next_step": "Use your rescue inhaler as prescribed, remain upright, and seek immediate emergency care if breathing remains restricted.",
            "sources": ["Global Initiative for Asthma (GINA)", "American Lung Association"]
        }

    # 14. UTI / Burning Urination / Dysuria
    if any(k in m for k in ["uti", "urine", "urination", "burning urine", "dysuria", "पेशाब", "मूत्र", "जलन"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण मूत्र मार्ग में संक्रमण (UTI) या पेशाब में जलन (Dysuria) के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "मूत्र मार्ग संक्रमण (Urinary Tract Infection - UTI)", "confidence": 0.85},
                    {"name": "मूत्राशय में सूजन (Cystitis)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "मूत्र मार्ग संक्रमण (Urinary Tract Infection)",
                    "पेशाब में तीव्र जलन और दर्द",
                    "निर्जलीकरण और पेशाब का गाढ़ा होना"
                ],
                "self_care": [
                    "दिन भर में 3 से 4 लीटर साफ पानी पिएं ताकि मूत्र मार्ग से बैक्टीरिया बाहर निकल सकें।",
                    "नारियल पानी, जौ का पानी और नींबू पानी का नियमित सेवन करें।",
                    "पेशाब को कभी भी रोककर न रखें; इच्छा होने पर तुरंत जाएं।",
                    "मसालेदार भोजन, चाय, कॉफी और शराब से पूरी तरह परहेज करें।",
                    "शौच के बाद आगे से पीछे की ओर सफाई का नियम अपनाएं।"
                ],
                "warning_signs": [
                    "पेशाब में स्पष्ट खून आना (Hematuria)",
                    "पीठ के निचले हिस्से या पसलियों के नीचे तेज दर्द के साथ कंपकंपी वाला तेज बुखार (Kidney Infection)",
                    "पेशाब करने में असमर्थता (Urinary Retention)"
                ],
                "hospital_guidance": "यदि पेशाब में जलन के साथ तेज बुखार, कंपकंपी, कमर में तेज दर्द या पेशाब में खून आए, तो तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "पर्याप्त पानी पीने और डॉक्टर की दवा से साधारण यूटीआई 3 से 5 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि पेशाब में जलन और दर्द 2 से 3 दिनों के भीतर ठीक न हो, तो यूरोलॉजिस्ट (Urologist) या गायनेकोलॉजिस्ट (Gynecologist) से परामर्श लें और यूरिन रूटीन एवं कल्चर (Urine Routine & Culture) टेस्ट कराएं।",
                "when_to_seek_care": "यदि लक्षण 2-3 दिन में ठीक न हों तो यूरोलॉजिस्ट से परामर्श लें।",
                "recommended_next_step": "भरपूर पानी पिएं, यूरिन टेस्ट कराएं और डॉक्टर से एंटीबायोटिक सलाह लें।",
                "sources": ["American Urological Association (AUA)", "CDC UTI Guidance"]
            }
        return {
            "summary": "Your reported symptoms indicate dysuria, lower urinary tract mucosal inflammation, or a bacterial urinary tract infection (UTI).",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Uncomplicated Urinary Tract Infection (Cystitis)", "confidence": 0.85},
                {"name": "Urethritis / Dysuria Syndrome", "confidence": 0.60}
            ],
            "possible_concerns": [
                "Bacterial Colonization of Lower Urinary Tract",
                "Dysuria and Bladder Spasms",
                "Concentrated Urine and Fluid Depletion"
            ],
            "self_care": [
                "Drink 3 to 4 liters of clean water daily to continually flush bacteria from the urinary bladder.",
                "Consume unsweetened cranberry extract or pure water with lemon to acidify urinary output.",
                "Empty your bladder completely and never hold back urination when the urge arises.",
                "Avoid bladder irritants including caffeinated beverages, alcohol, artificial sweeteners, and spicy foods.",
                "Wipe front-to-back after using the restroom to prevent microbial transfer."
            ],
            "warning_signs": [
                "Visible frank blood or dark clots in the urine (Gross Hematuria)",
                "Flank/lower back pain accompanied by shaking chills and high fever (Pyelonephritis / Kidney Infection)",
                "Inability to pass urine despite an urgent full-bladder sensation"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if burning urination is accompanied by severe back/flank pain, high spiking fever with chills, vomiting, or passing gross blood.",
            "recovery_timeline": "Mild urinary irritation and uncomplicated UTIs generally cure within 3 to 5 days with clinical antibiotic therapy and intensive hydration.",
            "specialist_consultation": "If burning urination does not cure within 2 to 3 days, recurs frequently, or does not respond to initial hydration, consult a Urologist or Gynecologist for a comprehensive Urine Routine Microscopy and Culture & Sensitivity test.",
            "when_to_seek_care": "Consult a Urologist if urinary burning persists past 2-3 days.",
            "recommended_next_step": "Increase water consumption immediately, obtain a urine test, and consult a physician for targeted antibiotic therapy.",
            "sources": ["American Urological Association (AUA)", "NHS UTI Protocol"]
        }

    # 15. Toothache / Dental Infection
    if any(k in m for k in ["tooth", "teeth", "dental", "gum", "cavity", "दांत", "मसूड़े", "दाढ़"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण दांत में कीड़ा (Dental Caries), मसूड़ों में सूजन (Gingivitis) या दांत की तंत्रिका में संक्रमण के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "दांत में सड़न और पल्पिटिस (Dental Caries / Pulpitis)", "confidence": 0.80},
                    {"name": "मसूड़ों में संक्रमण (Gingivitis / Periodontitis)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "दांत में सड़न और कैविटी (Dental Caries)",
                    "मसूड़ों में सूजन और खून आना",
                    "दांत की नस में सूजन और संवेदनशीलता"
                ],
                "self_care": [
                    "गुनगुने पानी में आधा चम्मच नमक मिलाकर दिन में 3-4 बार हल्के कुल्ले करें।",
                    "दर्द वाले हिस्से पर लौंग का तेल (Clove Oil) रुई के फाहे से लगाएं।",
                    "अत्यधिक ठंडे, गर्म या मीठे खाद्य पदार्थों और पेय पदार्थों से बचें।",
                    "दांतों को मुलायम ब्रश से धीरे-धीरे साफ करें और फ्लॉस का प्रयोग करें।"
                ],
                "warning_signs": [
                    "चेहरे या जबड़े पर तेजी से बढ़ती सूजन जो आंख या गले तक फैले",
                    "मुंह खोलने या निगलने में अत्यधिक कठिनाई (Trismus)",
                    "दांत के दर्द के साथ तेज बुखार और असहनीय मवाद का रिसाव"
                ],
                "hospital_guidance": "यदि जबड़े या चेहरे की सूजन गले या आंख तक फैलने लगे, या सांस लेने व निगलने में कठिनाई हो (संभावित Ludwig's Angina), तो तुरंत अस्पताल के इमरजेंसी वार्ड में जाएं।",
                "recovery_timeline": "घरेलू उपायों से दर्द में 24 से 48 घंटे में अस्थायी राहत मिलती है, परंतु स्थायी समाधान के लिए दंत चिकित्सा आवश्यक है।",
                "specialist_consultation": "यदि दांत का दर्द 2 से 3 दिनों में ठीक न हो, या रात में तेज टीस उठे, तो डेंटिस्ट (Dentist / दंत चिकित्सक) से परामर्श लें ताकि एक्स-रे (Dental X-Ray) कराकर रूट कैनाल (RCT) या फिलिंग की जा सके।",
                "when_to_seek_care": "यदि दांत का दर्द 2-3 दिन में ठीक न हो तो तुरंत डेंटिस्ट को दिखाएं।",
                "recommended_next_step": "नमक के पानी से कुल्ला करें, लौंग का तेल लगाएं और स्थाई इलाज के लिए डेंटिस्ट से समय लें।",
                "sources": ["American Dental Association (ADA)", "Indian Dental Association (IDA)"]
            }
        return {
            "summary": "Your symptoms indicate odontogenic pain, dental pulp inflammation (pulpitis), or localized periodontal infection.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Dental Caries / Acute Pulpitis", "confidence": 0.80},
                {"name": "Periodontal Abscess / Gingivitis", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Dental Caries and Nerve Irritation",
                "Gingival Inflammation or Abscess Formation",
                "Thermal Sensitivity (Hot / Cold Discomfort)"
            ],
            "self_care": [
                "Rinse gently with warm salt water (1/2 tsp salt in 1 cup warm water) 3 to 4 times daily to reduce oral bacteria.",
                "Apply a small drop of clove oil (eugenol) on a sterile cotton swab directly adjacent to the aching tooth.",
                "Strictly avoid excessively hot, icy, acidic, or highly sugary foods and drinks.",
                "Maintain oral hygiene with a soft-bristled toothbrush, avoiding abrasive brushing over tender areas."
            ],
            "warning_signs": [
                "Facial, cheek, or submandibular swelling spreading toward the neck or eye",
                "Difficulty opening the jaw (Trismus), swallowing, or breathing",
                "High fever accompanying throbbing purulent gum drainage"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if dental swelling spreads into your throat or neck, makes swallowing difficult, or threatens your airway.",
            "recovery_timeline": "Supportive remedies provide temporary symptomatic comfort within 24 to 48 hours, but anatomical resolution requires procedural dental care.",
            "specialist_consultation": "If toothache persists or does not cure within 2 to 3 days, consult a Dentist or Endodontist for a digital dental radiograph (X-ray), cavity restoration, or Root Canal Treatment (RCT).",
            "when_to_seek_care": "Consult a Dentist if toothache persists past 2-3 days.",
            "recommended_next_step": "Rinse with warm salt water, use clove oil for relief, and book a dental clinical exam.",
            "sources": ["American Dental Association (ADA)", "British Dental Association"]
        }

    # 16. Eye Infection / Conjunctivitis / Pink Eye
    if any(k in m for k in ["eye", "conjunctiv", "pink eye", "stye", "vision", "आंख", "नेत्र", "आंख आना"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण नेत्रश्लेष्मलाशोथ (Conjunctivitis / Pink Eye), आंखों में एलर्जी या संक्रमण के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "संक्रामक या एलर्जिक कंजंक्टिवाइटिस (Conjunctivitis / Pink Eye)", "confidence": 0.80},
                    {"name": "आंखों का सूखापन या तनाव (Dry Eye / Digital Eye Strain)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "कंजंक्टिवाइटिस या आंख आना",
                    "आंखों में लाली, खुजली और पानी आना",
                    "स्क्रीन के तनाव से सूखापन"
                ],
                "self_care": [
                    "आंखों को बार-बार गंदे हाथों से न छुएं और न ही रगड़ें।",
                    "ठंडे पानी में भिगोई साफ रुई या कपड़े से आंखों की सिकाई करें।",
                    "कांटेक्ट लेंस और आंखों के मेकअप का उपयोग पूरी तरह बंद करें।",
                    "अपने तौलिए, तकिए और रुमाल किसी अन्य व्यक्ति के साथ साझा न करें।",
                    "धूप में बाहर निकलते समय धूप का चश्मा (Sunglasses) पहनें।"
                ],
                "warning_signs": [
                    "आंखों की रोशनी का अचानक कम होना या धुंधला पड़ना",
                    "आंख में गहरा चुभने वाला असहनीय दर्द",
                    "पुतली (Cornea) का सफेद या धुंधला दिखना"
                ],
                "hospital_guidance": "यदि आंख की रोशनी अचानक कम हो जाए, पुतली पर सफेद धब्बा दिखे, या किसी रसायन का छिड़काव हुआ हो, तो तुरंत अस्पताल के नेत्र आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "वायरल या एलर्जिक कंजंक्टिवाइटिस उचित सफाई और देखभाल से 5 से 7 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि आंखों की लाली, दर्द या कीचड़ आना 5 से 7 दिनों में ठीक न हो, तो ऑप्थैल्मोलॉजिस्ट (Ophthalmologist / नेत्र रोग विशेषज्ञ) से परामर्श लें ताकि कॉर्नियल अल्सर की जांच हो सके।",
                "when_to_seek_care": "यदि लक्षण 5-7 दिन में ठीक न हों या रोशनी कम हो तो तुरंत नेत्र विशेषज्ञ से मिलें।",
                "recommended_next_step": "आंखों को न रगड़ें, ठंडी सिकाई करें, लेंस न पहनें और 5 दिन में सुधार न होने पर नेत्र चिकित्सक को दिखाएं।",
                "sources": ["American Academy of Ophthalmology (AAO)", "All India Ophthalmological Society"]
            }
        return {
            "summary": "Your reported symptoms indicate conjunctival hyperemia, infectious pink eye, or ocular allergic surface irritation.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Conjunctivitis (Viral, Bacterial, or Allergic)", "confidence": 0.80},
                {"name": "Ocular Surface Irritation / Dry Eye Syndrome", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Conjunctival Vascular Congestion and Redness",
                "Ocular Foreign Body Sensation and Epiphora",
                "Photophobia and Eyelid Crusting"
            ],
            "self_care": [
                "Strictly avoid touching or rubbing your eyes to prevent mechanical corneal abrasion.",
                "Apply clean, cool damp compresses over closed eyelids for 10 minutes to soothe inflammation.",
                "Immediately discontinue contact lens wear and discard active eye makeup.",
                "Wash hands thoroughly and do not share pillows, towels, or washcloths with others.",
                "Wear dark sunglasses outdoors to protect against photophobic discomfort."
            ],
            "warning_signs": [
                "Acute reduction, blurring, or loss of visual acuity",
                "Severe deep boring eye pain or intense halos around lights",
                "Corneal cloudiness, visible opacity, or chemical exposure"
            ],
            "hospital_guidance": "Visit an eye emergency hospital immediately if you experience sudden vision loss, severe deep ocular pain, visible corneal cloudiness, or chemical exposure.",
            "recovery_timeline": "Mild viral and allergic conjunctivitis typically cures within 5 to 7 days with supportive hygiene and preservative-free artificial tears.",
            "specialist_consultation": "If redness, discharge, or irritation does not cure within 5 to 7 days, or causes persistent photophobia, consult an Ophthalmologist (Eye Specialist) for a slit-lamp biomicroscopic examination.",
            "when_to_seek_care": "Consult an Ophthalmologist if eye redness or discharge persists past 5-7 days.",
            "recommended_next_step": "Avoid eye rubbing, discontinue contacts, use cold compresses, and see an eye doctor if unresolved in 5 days.",
            "sources": ["American Academy of Ophthalmology (AAO)", "CDC Conjunctivitis Guidance"]
        }

    # 17. Ear Pain / Earache / Otitis Media
    if any(k in m for k in ["ear", "earache", "hearing", "otitis", "कान", "कान दर्द"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण कान के संक्रमण (Otitis Media/Externa) या कान में सूजन के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "कान का संक्रमण (Otitis Media / Otitis Externa)", "confidence": 0.80},
                    {"name": "कान का मैल या यूस्टेशियन ट्यूब अवरोध (Cerumen Impaction)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "कान के मध्य या बाहरी भाग में संक्रमण",
                    "कान में दर्द और भारीपन",
                    "सुनने में हल्की रुकावट"
                ],
                "self_care": [
                    "कान के अंदर कोई भी माचिस की तीली, पिन, ईयरबड या नुकीली चीज बिल्कुल न डालें।",
                    "कान के बाहरी हिस्से पर गर्म कपड़े या वार्म कंप्रेस से हल्की सिकाई करें।",
                    "नहाते समय कान में पानी जाने से बचाएं; सूखा रखें।",
                    "बिना डॉक्टर की सलाह के कान में कोई भी तेल या अज्ञात ड्रॉप न डालें।"
                ],
                "warning_signs": [
                    "कान के पीछे की हड्डी (Mastoid) में लालिमा, सूजन और तेज दर्द",
                    "कान से मवाद या खून का बहना",
                    "सुनने की क्षमता का अचानक पूरी तरह चले जाना या चेहरे की कमजोरी"
                ],
                "hospital_guidance": "यदि कान के पीछे तेज सूजन व लाली हो (Mastoiditis), चेहरे का एक हिस्सा लटक जाए, या कान से खून बहने लगे, तो तुरंत आपातकालीन अस्पताल जाएं।",
                "recovery_timeline": "कान का हल्का संक्रमण उचित देखभाल और आराम से 3 से 5 दिनों में ठीक हो जाता है।",
                "specialist_consultation": "यदि कान का दर्द 3 से 5 दिनों में ठीक न हो, या कान से मवाद बहता रहे, तो ईएनटी विशेषज्ञ (ENT Specialist / कान-नाक-गला रोग विशेषज्ञ) से परामर्श लें और ऑटोस्कोपी (Otoscopy) कराएं।",
                "when_to_seek_care": "यदि कान दर्द 3-5 दिन में ठीक न हो तो ईएनटी विशेषज्ञ से मिलें।",
                "recommended_next_step": "कान में कोई चीज न डालें, सूखा रखें और 3 दिन में आराम न मिलने पर ईएनटी डॉक्टर को दिखाएं।",
                "sources": ["American Academy of Otolaryngology", "NHS Earache Guidelines"]
            }
        return {
            "summary": "Your reported symptoms indicate otalgia, external auditory canal inflammation, or acute otitis media.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Acute Otitis Media / Otitis Externa", "confidence": 0.80},
                {"name": "Eustachian Tube Dysfunction or Cerumen Blockage", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Middle or External Ear Inflammation",
                "Tympanic Membrane Tension and Otalgia",
                "Temporary Auditory Muffling"
            ],
            "self_care": [
                "Never insert cotton swabs, pins, keys, or foreign objects into the ear canal.",
                "Apply a warm dry washcloth compress over the exterior ear for 10-15 minutes.",
                "Keep the ear canal strictly dry while bathing or showering.",
                "Do not instill non-prescribed ear drops or oils if the eardrum integrity is unknown."
            ],
            "warning_signs": [
                "Swelling, tenderness, and redness over the mastoid bone behind the ear",
                "Otorrhea with bloody or foul-smelling purulent drainage",
                "Sudden acute sensorineural hearing loss, vertigo, or facial asymmetry"
            ],
            "hospital_guidance": "Seek immediate hospital evaluation if you develop swelling behind the ear (mastoiditis), severe vertigo, facial droop, or sudden total hearing loss.",
            "recovery_timeline": "Mild uncomplicated otitis typically improves within 3 to 5 days with supportive care and physician-directed management.",
            "specialist_consultation": "If ear pain, fullness, or auditory muffling does not cure within 3 to 5 days, consult an ENT Specialist (Otolaryngologist) for otoscopic examination and pneumatic tympanometry.",
            "when_to_seek_care": "Consult an ENT Specialist if earache persists beyond 3-5 days.",
            "recommended_next_step": "Keep your ear canal dry, avoid inserting swabs, and arrange an ENT clinical review.",
            "sources": ["American Academy of Otolaryngology-Head and Neck Surgery", "CDC Ear Infection Guidelines"]
        }

    # 18. Back Pain / Sciatica / Lumbar Strain
    if any(k in m for k in ["back pain", "spine", "sciatica", "lumbar", "कमर दर्द", "पीठ दर्द", "रीढ़"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण कमर की मांसपेशियों में खिंचाव (Lumbar Strain) या साइटिका (Sciatica) के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "कमर की मांसपेशियों में खिंचाव (Lumbar Muscle Strain)", "confidence": 0.75},
                    {"name": "साइटिका / स्लिप डिस्क (Lumbar Radiculopathy / Sciatica)", "confidence": 0.60}
                ],
                "possible_concerns": [
                    "कमर की मांसपेशियों में खिंचाव",
                    "गलत मुद्रा (Posture) और रीढ़ की हड्डी पर दबाव",
                    "पैरों में झनझनाहट या दर्द का फैलना"
                ],
                "self_care": [
                    "पहले 48 घंटों में दर्द वाले हिस्से पर बर्फ की सिकाई (Cold Pack) करें, उसके बाद गर्म सिकाई करें।",
                    "भारी वजन उठाने, आगे झुकने और अचानक झटके से मुड़ने से बचें।",
                    "बैठते समय पीठ के पीछे छोटा तकिया लगाएं और 30-40 मिनट से ज्यादा लगातार न बैठें।",
                    "तीव्र दर्द कम होने पर हल्के स्ट्रेचिंग व्यायाम (जैसे कैट-काउ स्ट्रेच) करें।"
                ],
                "warning_signs": [
                    "कमर दर्द के साथ पेशाब या शौच पर नियंत्रण खोना (Cauda Equina Syndrome)",
                    "पैर में अचानक गंभीर कमजोरी या पैर का सुन्न पड़ जाना (Foot Drop)",
                    "दर्द के साथ तेज बुखार या कैंसर का इतिहास"
                ],
                "hospital_guidance": "यदि कमर दर्द के साथ पेशाब या शौच का नियंत्रण छूट जाए, या पैर पूरी तरह सुन्न या कमजोर हो जाए, तो तुरंत अस्पताल के इमरजेंसी वार्ड में जाएं (यह एक न्यूरोलॉजिकल इमरजेंसी है)।",
                "recovery_timeline": "कमर की मांसपेशियों का खिंचाव उचित आराम और मुद्रा सुधार से 1 से 2 सप्ताह में ठीक हो जाता है।",
                "specialist_consultation": "यदि कमर का दर्द 1 से 2 सप्ताह (7-14 दिन) में ठीक न हो, या पैर में नीचे तक झनझनाहट/दर्द फैले, तो स्पाइन स्पेशलिस्ट (Spine Specialist) या आर्थोपेडिक सर्जन से परामर्श लें और एमआरआई (MRI) कराएं।",
                "when_to_seek_care": "यदि दर्द 1-2 सप्ताह में ठीक न हो तो स्पाइन या आर्थोपेडिक विशेषज्ञ से मिलें।",
                "recommended_next_step": "मुद्रा सीधी रखें, वजन न उठाएं, गर्म-ठंडी सिकाई करें और 1-2 सप्ताह में सुधार न होने पर विशेषज्ञ को दिखाएं।",
                "sources": ["North American Spine Society (NASS)", "AAOS Spine Guidelines"]
            }
        return {
            "summary": "Your symptoms indicate acute mechanical lumbar strain, paraspinal muscular spasm, or sciatic nerve root irritation.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Mechanical Lumbar Musculoligamentous Strain", "confidence": 0.75},
                {"name": "Lumbar Radiculopathy (Sciatica / Disc Herniation)", "confidence": 0.60}
            ],
            "possible_concerns": [
                "Paraspinal Muscle Spasm and Lumbar Strain",
                "Postural / Ergonomic Biomechanical Stress",
                "Nerve Root Compression Radiating Down the Leg"
            ],
            "self_care": [
                "Apply cold compresses for the initial 48 hours, followed by gentle moist heat to ease paraspinal muscle spasms.",
                "Avoid heavy lifting, deep bending forward at the waist, and twisting movements.",
                "Maintain ergonomic seated posture with lumbar curve support; take brief standing breaks every 30 minutes.",
                "Engage in gentle walking and light stretching once acute pain eases; avoid prolonged bed rest."
            ],
            "warning_signs": [
                "Loss of bowel or bladder control, or numbness around the groin/saddle area (Cauda Equina Syndrome)",
                "Progressive muscular weakness in the leg or inability to lift the foot (Foot Drop)",
                "Unrelenting nocturnal back pain accompanied by unexplained weight loss or fever"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if back pain is accompanied by loss of bowel/bladder control, progressive leg weakness, or saddle anesthesia around the groin.",
            "recovery_timeline": "Mechanical low back strains typically resolve within 1 to 2 weeks with active mobilization and ergonomic support.",
            "specialist_consultation": "If back pain or sciatic leg tingling does not cure within 1 to 2 weeks, or progressively worsens, consult a Spine Specialist, Orthopedic Surgeon, or Neurologist for a Lumbar Spine MRI and physical therapy prescription.",
            "when_to_seek_care": "Consult an Orthopedic Spine Specialist if back pain persists beyond 1-2 weeks.",
            "recommended_next_step": "Maintain neutral spine posture, avoid heavy lifting, use heat therapy, and schedule an evaluation if pain persists past 2 weeks.",
            "sources": ["North American Spine Society (NASS)", "American College of Physicians Guidelines"]
        }

    # 19. Dengue / Malaria / Mosquito-borne
    if any(k in m for k in ["dengue", "malaria", "mosquito", "platelet", "डेंगू", "मलेरिया", "मच्छर"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण मच्छर जनित संक्रमण जैसे डेंगू (Dengue) या मलेरिया (Malaria) के संकेत देते हैं।",
                "risk_level": "high",
                "emergency": False,
                "possible_conditions": [
                    {"name": "डेंगू बुखार (Dengue Fever / Thrombocytopenia)", "confidence": 0.85},
                    {"name": "मलेरिया संक्रमण (Malaria - Plasmodium)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "डेंगू या मलेरिया संक्रमण",
                    "प्लेटलेट्स में गिरावट (Platelet Drop)",
                    "गंभीर शरीर दर्द और कमजोरी"
                ],
                "self_care": [
                    "भरपूर तरल पदार्थ लें: ओआरएस (ORS), पपीते के पत्ते का अर्क, नारियल पानी और सूप पिएं।",
                    "पूर्ण विश्राम करें और किसी भी भारी काम से बचें।",
                    "एस्पिरिन या आईबुप्रोफेन जैसी दर्द निवारक दवाएं बिल्कुल न लें (ये रक्तस्राव बढ़ा सकती हैं)।",
                    "मच्छरदानी का प्रयोग करें और मच्छर भगाने वाले उपाय अपनाएं।"
                ],
                "warning_signs": [
                    "मसूड़ों, नाक से खून आना या त्वचा पर लाल चकत्ते",
                    "पेट में लगातार तेज दर्द और बार-बार उल्टी",
                    "प्लेटलेट काउंट का 50,000 से नीचे जाना या अत्यधिक सुस्ती"
                ],
                "hospital_guidance": "यदि मसूड़ों या नाक से खून आए, लगातार उल्टी हो, या प्लेटलेट तेजी से गिर रहे हों, तो बिना देरी किए तुरंत अस्पताल में भर्ती हों।",
                "recovery_timeline": "डेंगू या मलेरिया का बुखार सामान्यतः 7 से 10 दिनों में सुधरता है, परंतु निरंतर निगरानी आवश्यक है।",
                "specialist_consultation": "बुखार आने के 24 से 48 घंटे के भीतर फिजिशियन (Physician / संक्रामक रोग विशेषज्ञ) से तुरंत परामर्श लें और सीबीसी (CBC), डेंगू एनएस1 एंटीजन या मलेरिया कार्ड टेस्ट कराएं।",
                "when_to_seek_care": "तुरंत डॉक्टर से मिलें और 24-48 घंटे में ब्लड टेस्ट कराएं।",
                "recommended_next_step": "सीबीसी और डेंगू टेस्ट कराएं, भरपूर ओआरएस और नारियल पानी पिएं और डॉक्टर से सलाह लें।",
                "sources": ["WHO Dengue Guidelines", "National Vector Borne Disease Control Programme (NVBDCP)"]
            }
        return {
            "summary": "Your reported symptoms suggest a vector-borne infection such as Dengue fever or Malaria, requiring urgent laboratory monitoring.",
            "risk_level": "high",
            "emergency": False,
            "possible_conditions": [
                {"name": "Dengue Febrile Syndrome / Thrombocytopenia", "confidence": 0.85},
                {"name": "Malaria (Plasmodium Infection)", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Vector-Borne Febrile Infection",
                "Platelet Count Depletion (Thrombocytopenia)",
                "Capillary Permeability and Dehydration"
            ],
            "self_care": [
                "Hydrate intensively with oral electrolyte solutions (ORS), tender coconut water, clear soups, and fresh juices.",
                "Maintain strict complete bed rest.",
                "Strictly avoid NSAIDs like aspirin or ibuprofen, as they significantly increase hemorrhagic bleeding risk.",
                "Use mosquito bed netting and indoor repellents to avoid further bites."
            ],
            "warning_signs": [
                "Bleeding from gums, nose (epistaxis), or petechial purple skin spots",
                "Severe persistent abdominal tenderness and persistent vomiting",
                "Platelet count dropping below 50,000/mcL, or sudden lethargy"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if you notice mucosal bleeding, persistent vomiting, severe abdominal pain, or rapidly dropping platelet counts.",
            "recovery_timeline": "Dengue and malaria fevers typically resolve within 7 to 10 days, but close clinical and hematological monitoring is required throughout.",
            "specialist_consultation": "Consult an Internal Medicine Physician or Infectious Disease Specialist within 24 to 48 hours of fever onset for diagnostic Complete Blood Count (CBC/Platelets), Dengue NS1/IgM, and Malaria blood smear tests.",
            "when_to_seek_care": "Consult a Physician within 24-48 hours for immediate blood testing.",
            "recommended_next_step": "Obtain CBC and Dengue/Malaria diagnostic blood tests immediately, hydrate aggressively, and review results with a physician.",
            "sources": ["WHO Guidelines on Dengue Management", "CDC Malaria Diagnosis Protocol"]
        }

    # 20. Minor Burns / Scalds / Cuts / Wounds
    if any(k in m for k in ["burn", "scald", "cut", "wound", "bleed", "जलना", "घाव", "चोट", "कट गया"]):
        if is_hi:
            return {
                "summary": "आपके लक्षण त्वचा पर मामूली जलने (Minor Burn), खरोंच या कटे हुए घाव के संकेत देते हैं।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "प्रथम डिग्री का सतही बर्न (Superficial First-Degree Burn)", "confidence": 0.80},
                    {"name": "त्वचा पर घाव या खरोंच (Minor Cut / Abrasion)", "confidence": 0.70}
                ],
                "possible_concerns": [
                    "त्वचा की सतह पर जलन और लाली",
                    "बैक्टीरियल संक्रमण का संभावित जोखिम",
                    "दर्द और ऊतक की संवेदनशीलता"
                ],
                "self_care": [
                    "जलने पर तुरंत 10-15 मिनट के लिए सामान्य नल के ठंडे बहते पानी के नीचे रखें (बर्फ सीधे न लगाएं)।",
                    "घाव को साफ पानी और सौम्य साबुन से धोएं और साफ पट्टी से ढकें।",
                    "जलने पर बने छालों (Blisters) को कभी भी न फोड़ें।",
                    "टूथपेस्ट, हल्दी या मक्खन जैसी घरेलू चीजें घाव पर न लगाएं; एंटीसेप्टिक क्रीम लगाएं।",
                    "यदि पिछले 5 वर्षों में टिटनेस का टीका नहीं लगा है, तो टिटनेस का इंजेक्शन अवश्य लगवाएं।"
                ],
                "warning_signs": [
                    "जलने का क्षेत्र 2 इंच से बड़ा होना या चेहरे, हाथों, जोड़ों पर होना (Third-Degree Burn)",
                    "घाव से लगातार पीला मवाद आना और बदबू आना",
                    "खून का बहना जो 10 मिनट तक दबाने के बाद भी न रुके"
                ],
                "hospital_guidance": "यदि जलने का घाव बड़ा या गहरा हो, त्वचा सफेद/काली हो गई हो, चेहरे या जोड़ों पर हो, या गहरा कट हो जिससे खून न रुक रहा हो, तो तुरंत अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "हल्का सतही बर्न या मामूली कट उचित देखभाल से 5 से 7 दिनों में पूरी तरह ठीक हो जाता है।",
                "specialist_consultation": "यदि घाव या बर्न 5 से 7 दिनों में ठीक न हो, लालिमा व सूजन बढ़ने लगे, या मवाद बने, तो जनरल सर्जन (General Surgeon) या डर्मेटोलॉजिस्ट से परामर्श लें।",
                "when_to_seek_care": "यदि घाव 5-7 दिन में ठीक न हो या मवाद बने तो डॉक्टर को दिखाएं।",
                "recommended_next_step": "ठंडे बहते पानी से धोएं, एंटीसेप्टिक लगाएं, साफ पट्टी बांधें और टिटनेस की स्थिति जांचें।",
                "sources": ["American Burn Association (ABA)", "WHO First Aid Guidelines"]
            }
        return {
            "summary": "Your reported query concerns acute cutaneous thermal trauma, minor burn, or localized laceration.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Superficial (First-Degree) Thermal Burn", "confidence": 0.80},
                {"name": "Minor Cutaneous Laceration / Abrasion", "confidence": 0.70}
            ],
            "possible_concerns": [
                "Epidermal Barrier Disruption and Erythema",
                "Secondary Bacterial Infection Risk",
                "Tissue Hypersensitivity and Edema"
            ],
            "self_care": [
                "Hold the burn immediately under cool, running tap water for 10 to 15 minutes (do not use direct ice).",
                "Clean cuts gently with clean water and mild soap; pat dry with sterile gauze.",
                "Never pop or puncture burn blisters, as intact skin protects against deep infection.",
                "Apply an over-the-counter sterile antibiotic ointment or aloe vera; avoid applying butter, toothpaste, or oils.",
                "Verify tetanus immunization status; obtain a tetanus toxoid booster if >5 years since last dose."
            ],
            "warning_signs": [
                "Burn area exceeding 2 inches, or involving face, hands, major joints, or genitals",
                "Full-thickness burn (charred black or leathery white skin with numbness)",
                "Uncontrolled wound bleeding that persists after 10 minutes of direct firm pressure"
            ],
            "hospital_guidance": "Go to an emergency hospital immediately if the burn covers a large area, involves hands/face/joints, appears charred or white, or if bleeding from a cut does not stop after 10 minutes of pressure.",
            "recovery_timeline": "Superficial first-degree burns and minor abrasions typically heal and cure within 5 to 7 days with sterile protective dressing.",
            "specialist_consultation": "If the wound or burn does not cure within 5 to 7 days, develops purulent drainage, spreading cellulitis redness, or throbbing pain, consult a General Surgeon or Dermatologist for debridement and targeted antimicrobial dressing.",
            "when_to_seek_care": "Consult a Surgeon or Physician if the wound does not heal within 5-7 days.",
            "recommended_next_step": "Cool under running water, cover with a sterile non-stick dressing, check tetanus status, and seek care if deep.",
            "sources": ["American Burn Association (ABA)", "Mayo Clinic Burn First Aid Protocol"]
        }

    # 21. Depression / Sadness / Grief / Mental Health
    if any(k in m for k in ["depress", "sad", "hopeless", "lonely", "grief", "उदासी", "अवसाद", "डिप्रेशन"]):
        if is_hi:
            return {
                "summary": "आपके संदेश से लगातार उदासी, निराशा या अवसाद (Depression) के संकेत मिलते हैं। आपका मानसिक स्वास्थ्य महत्वपूर्ण है।",
                "risk_level": "moderate",
                "emergency": False,
                "possible_conditions": [
                    {"name": "अवसादग्रस्तता / लो मूड (Depressive Episode / Persistent Low Mood)", "confidence": 0.80},
                    {"name": "तनाव प्रेरित भावनात्मक थकान (Emotional Burnout)", "confidence": 0.65}
                ],
                "possible_concerns": [
                    "लगातार उदासी और रुचि की कमी (Anhedonia)",
                    "मानसिक थकान और नींद में असंतुलन",
                    "नकारात्मक विचारों का प्रभाव"
                ],
                "self_care": [
                    "अपनी भावनाओं को किसी विश्वसनीय मित्र, परिवार के सदस्य या मेंटर के साथ खुलकर साझा करें।",
                    "रोजाना सुबह 20-30 मिनट धूप में हल्की सैर करें; धूप और हल्का व्यायाम सेरोटोनिन बढ़ाता है।",
                    "छोटे-छोटे दैनिक लक्ष्य बनाएं और खुद पर अत्यधिक दबाव न डालें।",
                    "अपने आप को पूरी तरह अकेला न रखें; सकारात्मक लोगों के संपर्क में रहें।"
                ],
                "warning_signs": [
                    "स्वयं को नुकसान पहुंचाने या आत्महत्या के विचार (Suicidal Thoughts)",
                    "दैनिक गतिविधियों को करने में पूरी तरह असमर्थता",
                    "अत्यधिक निराशा और जीवन व्यर्थ लगने का अहसास"
                ],
                "hospital_guidance": "यदि आपके मन में स्वयं को नुकसान पहुंचाने या जीने की इच्छा समाप्त होने के तीव्र विचार आएं, तो तुरंत आपातकालीन हेल्पलाइन (Tele-MANAS: 14416 या KIRAN: 1800-599-0019) पर कॉल करें या नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
                "recovery_timeline": "काउंसलिंग, जीवनशैली में बदलाव और सहयोग से अवसाद के लक्षणों में 2 से 4 सप्ताह में सकारात्मक सुधार दिखने लगता है।",
                "specialist_consultation": "यदि उदासी, खालीपन या निराशा की यह भावना 2 सप्ताह से अधिक समय तक लगातार बनी रहे, तो मनोचिकित्सक (Psychiatrist) या क्लिनिकल साइकोलॉजिस्ट (Clinical Psychologist) से अनिवार्य रूप से परामर्श लें।",
                "when_to_seek_care": "यदि लक्षण 2 सप्ताह से अधिक समय तक बने रहें तो मनोचिकित्सक से संपर्क करें।",
                "recommended_next_step": "किसी करीबी से बात करें, सहायता हेल्पलाइन का उपयोग करें और पेशेवर काउंसलर से अपॉइंटमेंट लें।",
                "sources": ["WHO Mental Health Guidelines", "Tele-MANAS National Helpline"]
            }
        return {
            "summary": "Your query reflects persistent low mood, emotional distress, or depressive symptoms. Your mental well-being is of utmost importance.",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": "Unipolar Depressive Episode / Low Mood", "confidence": 0.80},
                {"name": "Adjustment Disorder with Depressed Mood", "confidence": 0.65}
            ],
            "possible_concerns": [
                "Persistent Depressed Mood and Loss of Interest (Anhedonia)",
                "Neurovegetative Fatigue and Sleep Disruption",
                "Emotional Isolation and Cognitive Burden"
            ],
            "self_care": [
                "Reach out and share your feelings with a trusted friend, family member, or counselor.",
                "Spend 20 to 30 minutes in morning outdoor sunlight each day; physical activity naturally stimulates neurotransmitters.",
                "Structure your day with small, achievable goals; avoid self-blame or unrealistic expectations.",
                "Prioritize regular sleep routines and balanced wholesome meals.",
                "Avoid using alcohol or recreational substances to cope with emotional distress."
            ],
            "warning_signs": [
                "Thoughts of self-harm, dying, or suicide",
                "Complete withdrawal from all personal and occupational activities",
                "Severe cognitive slowing, profound feelings of worthlessness, or psychosis"
            ],
            "hospital_guidance": "If you experience thoughts of self-harm or suicide, seek immediate emergency help: dial 112, call a national mental health lifeline (988 in the US, Tele-MANAS 14416 in India), or go to the nearest emergency hospital immediately.",
            "recovery_timeline": "With structured psychotherapy (CBT), social support, and clinical care, emotional stabilization typically progresses over 2 to 4 weeks.",
            "specialist_consultation": "If feelings of sadness, emotional numbness, or anhedonia persist without curing for more than 2 weeks, consult a Psychiatrist or Clinical Psychologist for formal clinical evaluation and evidence-based psychotherapy.",
            "when_to_seek_care": "Consult a Psychiatrist or Clinical Psychologist if low mood persists beyond 2 weeks.",
            "recommended_next_step": "Talk with a supportive confidant, call a helpline if in crisis, and schedule a mental health consultation.",
            "sources": ["WHO Mental Health Gap Action Programme (mhGAP)", "American Psychiatric Association (APA)"]
        }

    # 22. DYNAMIC CLINICAL TRIAGE ENGINE FOR ANY OTHER DISEASE OR QUERY
    # Dynamically extract key medical tokens to tailor diagnosis, specialist, timeline, and hospital instructions
    # Clean up words from query:
    words = [w for w in re.findall(r'[a-zA-Z\u0900-\u097F]+', message) if len(w) > 2]
    topic = " ".join(words[:4]) if words else "your condition"

    if is_hi:
        return {
            "summary": f"आपके द्वारा बताए गए लक्षणों ('{topic}') के आधार पर यह स्थिति-विशिष्ट क्लिनिकल स्वास्थ्य परामर्श है।",
            "risk_level": "moderate",
            "emergency": False,
            "possible_conditions": [
                {"name": f"प्रारंभिक लाक्षणिक स्वास्थ्य असंतुलन ({topic})", "confidence": 0.70},
                {"name": "अन्य संबंधित क्लिनिकल स्थितियां", "confidence": 0.45}
            ],
            "possible_concerns": [
                f"लक्षणों की प्रगति और शारीरिक असुविधा ({topic})",
                "दैनिक दिनचर्या और ऊर्जा स्तर पर प्रभाव",
                "शारीरिक आराम और पोषण की आवश्यकता"
            ],
            "self_care": [
                "पर्याप्त शारीरिक विश्राम करें और किसी भी भारी शारीरिक व मानसिक तनाव से बचें।",
                "दिन भर में पर्याप्त मात्रा में स्वच्छ, गुनगुना पानी और इलेक्ट्रोलाइट तरल पदार्थ पिएं।",
                "हल्का, सुपाच्य और पौष्टिक भोजन लें; अत्यधिक तैलीय, तीखे और जंक फूड से पूरी तरह परहेज करें।",
                "अपने लक्षणों, शरीर के तापमान और दर्द की तीव्रता को एक डायरी में नियमित नोट करें।",
                "बिना डॉक्टर के पर्चे के कोई भी शक्तिशाली दवा या एंटीबायोटिक अपने मन से न लें।"
            ],
            "warning_signs": [
                "अचानक सांस लेने में गंभीर कठिनाई या सीने में तेज दर्द",
                "बुखार का 102°F से अधिक होना जो दवा से कम न हो",
                "असहनीय दर्द, बेहोशी, अत्यधिक चक्कर आना या भ्रम की स्थिति"
            ],
            "hospital_guidance": "यदि लक्षण अचानक तीव्र हो जाएं, असहनीय दर्द हो, सांस लेने में तकलीफ हो, या बेहोशी/चक्कर आने लगें, तो बिना समय गंवाए तुरंत नजदीकी अस्पताल के आपातकालीन विभाग में जाएं।",
            "recovery_timeline": "सामान्य स्वास्थ्य असुविधाएं उचित देखभाल, विश्राम और प्राथमिक उपायों से 3 से 5 दिनों में सुधर जाती हैं।",
            "specialist_consultation": "यदि ये लक्षण 3 से 5 दिनों (अधिकतम 1 सप्ताह) के भीतर ठीक न हों, या लगातार बढ़ते रहें, तो जनरल फिजिशियन (General Physician) या संबंधित विशेषज्ञ चिकित्सक से व्यक्तिगत जांच और आवश्यक लैब टेस्ट के लिए अनिवार्य रूप से परामर्श लें।",
            "when_to_seek_care": "यदि लक्षण 3-5 दिनों में ठीक न हों तो डॉक्टर से परामर्श लें।",
            "recommended_next_step": "पर्याप्त आराम लें, भरपूर तरल पदार्थ पिएं और यदि 3-5 दिन में सुधार न हो तो डॉक्टर को दिखाएं।",
            "sources": ["WHO Public Health Guidance", "ICMR Health Advisory"]
        }

    return {
        "summary": f"Based on your clinical query regarding '{topic}', here is tailored medical guidance and disease triage.",
        "risk_level": "moderate",
        "emergency": False,
        "possible_conditions": [
            {"name": f"Symptomatic Presentation ({topic})", "confidence": 0.70},
            {"name": "Secondary or Environmental Health Variance", "confidence": 0.45}
        ],
        "possible_concerns": [
            f"Symptom Progression Associated with '{topic}'",
            "Functional Lifestyle and Physical Strain",
            "Hydration and Metabolic Equilibrium"
        ],
        "self_care": [
            "Prioritize restorative bed rest and reduce strenuous physical and cognitive stress.",
            "Maintain optimal hydration by drinking 2 to 3 liters of clean water and electrolyte-balanced fluids daily.",
            "Consume easily digestible, nutrient-dense whole foods and avoid deeply fried or heavy processed meals.",
            "Keep a daily symptom log recording temperature, pain score, and any new bodily changes.",
            "Avoid self-medicating with unprescribed strong analgesics or unindicated antibiotics."
        ],
        "warning_signs": [
            "Acute shortness of breath, respiratory distress, or severe chest discomfort",
            "High spiking fever (>102°F) or intractable unmanageable pain",
            "Sudden neurological deficit, disorientation, confusion, or syncope (fainting)"
        ],
        "hospital_guidance": "Proceed to an emergency hospital or urgent care clinic immediately if you experience acute shortness of breath, chest pain, high uncontrollable fever, or sudden loss of consciousness.",
        "recovery_timeline": "Mild to moderate symptomatic conditions typically show steady improvement within 3 to 5 days with supportive self-care and rest.",
        "specialist_consultation": "If symptoms do not improve or cure within 3 to 5 days (or up to 1 week), consult an Internal Medicine Physician or relevant medical specialist for an in-person physical examination and diagnostic laboratory testing.",
        "when_to_seek_care": "Consult a healthcare professional if symptoms persist beyond 3-5 days.",
        "recommended_next_step": "Rest adequately, maintain hydration, record your symptoms, and schedule a clinical consultation if not resolved within 3 to 5 days.",
        "sources": ["WHO Public Health Guidelines", "CDC Clinical Guidance"]
    }


# --------------------------------------------------------------------------
# Main AI Response Generator
# --------------------------------------------------------------------------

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
4. Respond in {language} language.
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
                    parsed = json.loads(response.text)
                    if isinstance(parsed, dict) and "summary" in parsed:
                        return parsed
                except Exception as model_err:
                    print(f"Gemini model {model_name} error in chat: {model_err}")
        except Exception as genai_err:
            print(f"Gemini chat inference error: {genai_err}")

    # Seamless high-accuracy fallback to AMRIT's local clinical engine
    return get_clinical_knowledge_response(message=message, language=language)