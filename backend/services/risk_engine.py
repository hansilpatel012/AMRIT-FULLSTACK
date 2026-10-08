"""
AMRIT Clinical Risk Scoring & Triage Engine
Multi-dimensional clinical risk weightage calculation modeled after
Emergency Severity Index (ESI), HEART Score, and NICE Guidelines.
"""

import re
from typing import Dict, Any, List, Tuple


# ==============================================================================
# CLINICAL PATTERN REGISTRY (REGEX & WEIGHTED MATCHING)
# ==============================================================================

# Tier 1: Primary Cardiac Ischemia Patterns (Weight: 85 - 95)
CARDIAC_PRIMARY_PATTERNS = [
    # Explicit terms
    (r"\b(heart\s*attack|cardiac\s*arrest|myocardial\s*infarct\w*|acute\s*coronary|angina(\s*pectoris)?|hart\s*attack|chset\s*pain)\b", 95, "Cardiac: Confirmed myocardial infarction / acute coronary syndrome query"),
    (r"\b(हार्ट\s*अटैक|दिल\s*का\s*दौरा|कार्डियक\s*अरेस्ट)\b", 95, "हृदय: संभावित हार्ट अटैक / दिल का दौरा"),

    # Pain / pressure / tightness / heaviness in/on chest (including 'pain in my chest', 'pain on my left chest', typos 'pai n')
    (r"\b(pain|pai\s*n|pressure|tightness|heaviness|crushing|squeezing|burning|constriction|aching|discomfort|hurts|ache)\b.*?\b(in|on|across|around|of)?\s*(my|the)?\s*(left\s*)?(chest|heart|breastbone|sternum)\b", 88, "Cardiac: Acute chest pain / pressure / tightness / discomfort"),
    (r"\b(left\s*)?(chest|heart|breastbone|sternum)\b.*?\b(pain|pai\s*n|tightness|pressure|heaviness|squeezing|crushing|burning|hurts|ache|discomfort|hurting)\b", 88, "Cardiac: Chest localized ischemic symptoms"),

    # Sensation of pain / heaviness in chest area
    (r"\b(feeling|having|feel|got|have)\b.*?\b(too\s*much\s*)?(pain|pai\s*n|pressure|heaviness|tightness|discomfort|burning)\b.*?\b(in|on|around)\s*(my|the)?\s*(left\s*)?(chest|heart)\b", 90, "Cardiac: Sensation of acute chest pain / heaviness"),

    # Direct Hindi phrases
    (r"\b(सीने|छाती|दिल)\b.*?\b(में\s*)?(बहुत\s*तेज\s*)?(दर्द|दबाव|भारीपन|जकड़न|जलन|पीड़ा|कष्ट)\b", 90, "हृदय: सीने में तीव्र दर्द / भारीपन / जकड़न"),
    (r"\b(दर्द|दबाव|भारीपन|जकड़न|जलन)\b.*?\b(सीने|छाती|दिल)\b", 90, "हृदय: सीने में भारी दबाव / दर्द"),
]

# Tier 2: Radiation Patterns (Weight: 65 - 80)
RADIATION_PATTERNS = [
    (r"\b(radiat\w*|spread\w*|shoot\w*|travel\w*|extending)\b.*?\b(to|into|down)?\s*(my\s*)?(left\s*arm|arm|jaw|neck|shoulder|back|shoulder\s*blades|teeth|throat)\b", 75, "Radiation: Pain radiating to left arm / jaw / neck / shoulder / back"),
    (r"\b(pain|pai\s*n|numbness|tingling|heaviness|ache)\b.*?\b(in|on)\s*(my\s*)?(left\s*arm|left\s*shoulder|jaw|neck|shoulder\s*blades)\b", 70, "Radiation: Left arm / shoulder / jaw discomfort"),
    (r"\b(left\s*arm|left\s*shoulder)\b.*?\b(pain|pai\s*n|hurts|numb|tingling|ache)\b", 70, "Radiation: Left arm/shoulder localized pain"),
    (r"\b(बाएं\s*हाथ|बाएं\s*कंधे|जबड़े|गर्दन|पीठ)\b.*?\b(में\s*)?(दर्द|सुन्न|जलन|फैलाव)\b", 70, "रेडिएशन: बाएं हाथ / कंधे / जबड़े तक फैलता दर्द"),
    (r"\b(दर्द|फैलाव)\b.*?\b(बाएं\s*हाथ|बाएं\s*कंधे|जबड़े|पीठ)\b", 70, "रेडिएशन: दर्द का बाएं हाथ या जबड़े में फैलाव"),
]

# Tier 3: Autonomic / Dyspnea / Hemodynamic Warning Signs (Weight: 55 - 75)
AUTONOMIC_DYSPNEA_PATTERNS = [
    (r"\b(cold|profuse|clammy|excessive|drenching)\s*(sweat\w*|perspir\w*)\b", 65, "Autonomic: Diaphoresis / cold sweats"),
    (r"\b(sweat\w*|perspir\w*)\b.*?\b(and|with)\s*(shortness\s*of\s*breath|breathless|nausea|dizzy|chest|pain)\b", 70, "Autonomic: Diaphoresis combined with dyspnea / pain"),
    (r"\b(shortness\s*of\s*breath|breathless\w*|difficulty\s*breathing|trouble\s*breathing|hard\s*to\s*breathe|cannot\s*breathe|can\'t\s*breathe|gasping|suffocat\w*|dyspnea)\b", 68, "Cardiopulmonary: Acute breathlessness / dyspnea"),
    (r"\b(palpitation\w*|racing\s*heart|irregular\s*heart(beat)?|fluttering\s*in\s*chest|tachycardia)\b", 55, "Arrhythmia: Acute tachycardia / palpitations"),
    (r"\b(syncope|faint\w*|passed\s*out|unconscious|blackout)\b", 75, "Hemodynamic: Syncope / loss of consciousness"),
    (r"\b(dizzy|dizziness|lightheaded\w*|vertigo)\b.*?\b(and|with)\s*(sweat\w*|nausea|chest|pain)\b", 60, "Hemodynamic: Presyncope with autonomic activation"),
    (r"\b(nausea|vomit\w*)\b.*?\b(with|and)\s*(chest|sweat\w*|shortness\s*of\s*breath)\b", 62, "Gastrointestinal/Cardiac: Nausea accompanying ischemic distress"),
    (r"\b(ठंडा\s*पसीना|अत्यधिक\s*पसीना)\b", 65, "ऑटोनॉमिक: ठंडा पसीना (Cold Sweats)"),
    (r"\b(सांस\s*फूलना|सांस\s*लेने\s*में\s*तकलीफ|सांस\s*रुकना|दम\s*घुटना)\b", 68, "श्वसन: सांस फूलना / दम घुटना (Dyspnea)"),
    (r"\b(घबराहट|धड़कन\s*तेज|दिल\s*घबराना)\b", 55, "हृदय: तीव्र घबराहट / धड़कन तेज होना"),
    (r"\b(बेहोश|बेहोशी|चक्कर\s*आना)\b", 70, "संचार: बेहोशी / चक्कर आना (Syncope)"),
]

# Tier 4: Acute Stroke (FAST) Patterns (Weight: 80 - 90)
STROKE_PATTERNS = [
    (r"\b(stroke|brain\s*stroke|cerebrovascular)\b", 88, "FAST: Cerebrovascular stroke presentation"),
    (r"\b(face\s*droop\w*|facial\s*droop\w*|facial\s*weakness|mouth\s*droop\w*)\b", 85, "FAST: Facial droop / asymmetry"),
    (r"\b(slurred\s*speech|cannot\s*speak|trouble\s*speaking|loss\s*of\s*speech|aphasia)\b", 85, "FAST: Slurred speech / aphasia"),
    (r"\b(arm\s*weakness|leg\s*weakness|paralysis|one\s*side\s*(is\s*)?weak|numbness\s*on\s*one\s*side)\b", 85, "FAST: Unilateral limb paresis / paralysis"),
    (r"\b(thunderclap\s*headache|worst\s*headache\s*of\s*(my\s*)?life)\b", 85, "Neurological: Possible subarachnoid hemorrhage"),
    (r"\b(लकवा|पक्षाघात|फेशियल\s*पैरालिसिस|आवाज\s*लड़खड़ाना)\b", 85, "न्यूरोलॉजिकल: पक्षाघात / लकवा (Brain Stroke)"),
]

# Tier 5: Severe Trauma & Hemorrhage Patterns (Weight: 75 - 85)
TRAUMA_PATTERNS = [
    (r"\b(heavy\s*bleed\w*|profuse\s*bleed\w*|bleeding\s*heavily|uncontrolled\s*bleed\w*)\b", 80, "Trauma: Uncontrolled active hemorrhage"),
    (r"\b(cough(ing)?\s*up\s*blood|hemoptysis)\b", 78, "Pulmonary: Massive hemoptysis"),
    (r"\b(vomit(ing)?\s*blood|hematemesis)\b", 80, "Gastrointestinal: Acute hematemesis"),
    (r"\b(anaphylaxis|throat\s*closing|airway\s*swelling)\b", 90, "Immunologic: Anaphylaxis airway emergency"),
    (r"\b(seizure|convulsion\w*|epileptic\s*fit)\b", 78, "Neurological: Active seizure / convulsion"),
    (r"\b(भारी\s*रक्तस्राव|अत्यधिक\s*खून|खून\s*की\s*उल्टी)\b", 80, "आपातकाल: अत्यधिक रक्तस्राव / खून की उल्टी"),
]

# Tier 6: Moderate Clinical Conditions (Weight: 25 - 40)
MODERATE_PATTERNS = [
    (r"\b(high\s*fever|fever\s*over\s*10[1-5]|fever\s*with\s*(chills|rigors|shivering))\b", 32, "Infectious: High fever with chills"),
    (r"\b(severe\s*abdominal\s*pain|acute\s*stomach\s*pain|pain\s*in\s*appendix|kidney\s*stone)\b", 35, "Gastrointestinal/Renal: Severe abdominal tenderness"),
    (r"\b(persistent\s*vomit\w*|vomiting\s*repeatedly|cannot\s*keep\s*fluids\s*down)\b", 30, "Gastrointestinal: Inability to retain fluids"),
    (r"\b(blood\s*in\s*(stool|urine)|black\s*stool|melena)\b", 35, "Internal: Gastrointestinal / urinary bleeding"),
    (r"\b(asthma\s*attack|wheezing|bronchospasm)\b", 38, "Respiratory: Moderate bronchospasm"),
    (r"\b(fracture|broken\s*bone|dislocated)\b", 35, "Orthopedic: Suspected fracture or dislocation"),
    (r"\b(तेज\s*बुखार|पेट\s*में\s*तेज\s*दर्द|हड्डी\s*टूटना)\b", 32, "क्लिनिकल: तेज बुखार / पेट में तीव्र दर्द"),
]


# ==============================================================================
# CLINICAL RISK CALCULATION & WEIGHTAGE ANALYSIS
# ==============================================================================

def calculate_clinical_risk(message: str) -> Dict[str, Any]:
    """
    Performs high-precision clinical risk weightage analysis on incoming text.
    Uses regex pattern scanning, clinical feature vectors, compounding synergy
    multipliers (e.g. for Heart Attack / Stroke presentation), and returns
    comprehensive score metrics (0-100), risk_level (HIGH/MODERATE/LOW),
    and actionable clinical urgency.
    """
    m = (message or "").lower().strip()
    if not m:
        return {
            "risk_score": 0,
            "risk_level": "LOW",
            "is_emergency": False,
            "cardiac_score": 0,
            "respiratory_score": 0,
            "neurological_score": 0,
            "matched_red_flags": [],
            "clinical_rationale": "Empty clinical query; baseline low risk.",
            "cardiac_analysis": {
                "cardiac_score": 0,
                "symptom_count": 0,
                "is_cardiac_emergency": False,
                "synergy_multiplier": 1.0,
                "matched_cardiac_flags": []
            }
        }

    matched_flags: List[Dict[str, Any]] = []

    cardiac_points = 0
    radiation_points = 0
    autonomic_points = 0
    neuro_points = 0
    trauma_points = 0
    moderate_points = 0

    has_primary_cardiac = False
    has_cardiac_radiation = False
    has_cardiac_autonomic = False
    has_stroke = False
    has_critical_trauma = False

    # 1. Primary Cardiac Scanning
    for pat, weight, desc in CARDIAC_PRIMARY_PATTERNS:
        if re.search(pat, m, re.IGNORECASE):
            has_primary_cardiac = True
            cardiac_points = max(cardiac_points, weight)
            matched_flags.append({"weight": weight, "desc": desc, "category": "CARDIAC"})
            break

    # 2. Radiation Scanning
    for pat, weight, desc in RADIATION_PATTERNS:
        if re.search(pat, m, re.IGNORECASE):
            has_cardiac_radiation = True
            radiation_points = max(radiation_points, weight)
            matched_flags.append({"weight": weight, "desc": desc, "category": "RADIATION"})
            break

    # 3. Autonomic / Dyspnea Scanning
    for pat, weight, desc in AUTONOMIC_DYSPNEA_PATTERNS:
        if re.search(pat, m, re.IGNORECASE):
            has_cardiac_autonomic = True
            autonomic_points = max(autonomic_points, weight)
            matched_flags.append({"weight": weight, "desc": desc, "category": "AUTONOMIC"})
            break

    # 4. Stroke (FAST) Scanning
    for pat, weight, desc in STROKE_PATTERNS:
        if re.search(pat, m, re.IGNORECASE):
            has_stroke = True
            neuro_points = max(neuro_points, weight)
            matched_flags.append({"weight": weight, "desc": desc, "category": "STROKE"})
            break

    # 5. Trauma / Hemorrhage Scanning
    for pat, weight, desc in TRAUMA_PATTERNS:
        if re.search(pat, m, re.IGNORECASE):
            has_critical_trauma = True
            trauma_points = max(trauma_points, weight)
            matched_flags.append({"weight": weight, "desc": desc, "category": "TRAUMA"})
            break

    # 6. Moderate Severity Scanning
    for pat, weight, desc in MODERATE_PATTERNS:
        if re.search(pat, m, re.IGNORECASE):
            moderate_points = max(moderate_points, weight)
            matched_flags.append({"weight": weight, "desc": desc, "category": "MODERATE"})

    # --------------------------------------------------------------------------
    # SYNERGY & COMPOUNDING RISK MULTIPLIER (The Heart Attack Rule)
    # --------------------------------------------------------------------------
    cardiac_symptom_count = (1 if has_primary_cardiac else 0) + \
                            (1 if has_cardiac_radiation else 0) + \
                            (1 if has_cardiac_autonomic else 0)

    cardiac_total = cardiac_points
    synergy_mult = 1.0

    if has_primary_cardiac:
        # Base starts at >= 85 for any primary cardiac complaint
        cardiac_total = max(85, cardiac_total)
        # Additive weightage for secondary radiation or dyspnea/sweating
        if has_cardiac_radiation:
            cardiac_total += int(radiation_points * 0.40)
        if has_cardiac_autonomic:
            cardiac_total += int(autonomic_points * 0.40)
    elif has_cardiac_radiation and has_cardiac_autonomic:
        # Classic anginal equivalent: (e.g. left arm pain + cold sweat / breathlessness)
        cardiac_total = max(radiation_points, autonomic_points) + 30
        has_primary_cardiac = True
    elif has_cardiac_radiation:
        cardiac_total = radiation_points
    elif has_cardiac_autonomic:
        cardiac_total = autonomic_points

    # Synergy multipliers for compounding cardiac risk counting
    if cardiac_symptom_count >= 2:
        synergy_mult = 1.35
        cardiac_total = int(cardiac_total * synergy_mult)
    if cardiac_symptom_count >= 3:
        synergy_mult = 1.50
        cardiac_total = int(cardiac_total * synergy_mult)

    cardiac_total = min(100, max(0, cardiac_total))

    # Overall score evaluation
    acute_vectors = [cardiac_total, neuro_points, trauma_points]
    max_acute = max(acute_vectors) if acute_vectors else 0

    if max_acute > 0:
        overall_score = max_acute
    elif moderate_points > 0:
        overall_score = min(48, moderate_points + (len(matched_flags) * 3))
    else:
        overall_score = 10

    overall_score = min(100, max(0, overall_score))

    # --------------------------------------------------------------------------
    # TRIAGE LEVEL ASSIGNMENT
    # --------------------------------------------------------------------------
    rationale = []
    is_cardiac_emer = has_primary_cardiac or cardiac_total >= 70

    if is_cardiac_emer:
        risk_level = "HIGH"
        is_emergency = True
        rationale.append(f"Cardiac emergency detected: acute ischemic cardiovascular symptom cluster identified with elevated risk score ({cardiac_total}/100) and compounding symptom count ({cardiac_symptom_count}). Immediate emergency dispatch / hospitalization required.")
    elif has_stroke or neuro_points >= 65:
        risk_level = "HIGH"
        is_emergency = True
        rationale.append(f"Acute neurological emergency (FAST stroke signs) detected with critical neuro score ({neuro_points}/100). Immediate emergency intervention required.")
    elif has_critical_trauma or trauma_points >= 65:
        risk_level = "HIGH"
        is_emergency = True
        rationale.append(f"Life-threatening trauma, respiratory compromise, or hemorrhage detected with trauma score ({trauma_points}/100).")
    elif overall_score >= 50:
        risk_level = "HIGH"
        is_emergency = True
        rationale.append(f"Multi-symptom compounding risk score ({overall_score}/100) exceeded critical emergency threshold.")
    elif overall_score >= 25 or moderate_points >= 25:
        risk_level = "MODERATE"
        is_emergency = False
        rationale.append("Urgent non-immediate clinical condition requiring medical evaluation within 24-48 hours.")
    else:
        risk_level = "LOW"
        is_emergency = False
        rationale.append("Non-urgent or baseline health consultation suitable for routine outpatient monitoring.")

    cardiac_flags = [f["desc"] for f in matched_flags if f["category"] in ("CARDIAC", "RADIATION", "AUTONOMIC")]

    return {
        "risk_score": overall_score,
        "risk_level": risk_level,
        "is_emergency": is_emergency,
        "cardiac_score": cardiac_total,
        "neurological_score": neuro_points,
        "trauma_score": trauma_points,
        "moderate_score": moderate_points,
        "symptom_count": len(matched_flags),
        "matched_red_flags": [f["desc"] for f in matched_flags],
        "clinical_rationale": " ".join(rationale),
        "cardiac_analysis": {
            "cardiac_score": cardiac_total,
            "symptom_count": cardiac_symptom_count,
            "is_cardiac_emergency": is_cardiac_emer,
            "synergy_multiplier": synergy_mult,
            "matched_cardiac_flags": cardiac_flags
        }
    }
