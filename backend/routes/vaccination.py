from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional

from database.connection import get_db
from database.models import Vaccination
from schemas.vaccination import VaccinationCreate
from auth.dependencies import get_current_user


router = APIRouter(
    prefix="/api/v1/vaccinations",
    tags=["Vaccinations"]
)

RECOMMENDED_VACCINES = [
    # Infants (0-12 Months)
    {
        "id": "rec-infant-1",
        "vaccine_name": "BCG (Bacillus Calmette-Guérin)",
        "age_group": "Infants (0-12 Months)",
        "timing": "At Birth (within 48 hours)",
        "prevents": "Tuberculosis (TB) and tubercular meningitis",
        "dose": "Single dose (0.1 ml)",
        "priority": "Mandatory",
        "description": "Essential newborn immunization administered intradermally to protect infants against severe pediatric tuberculosis."
    },
    {
        "id": "rec-infant-2",
        "vaccine_name": "Hepatitis B (Birth Dose)",
        "age_group": "Infants (0-12 Months)",
        "timing": "At Birth (within 24 hours)",
        "prevents": "Perinatal Hepatitis B viral infection & chronic liver damage",
        "dose": "Single birth dose (0.5 ml)",
        "priority": "Mandatory",
        "description": "Crucial within 24 hours of delivery to prevent mother-to-child transmission of Hepatitis B."
    },
    {
        "id": "rec-infant-3",
        "vaccine_name": "Oral Polio Vaccine (OPV 0)",
        "age_group": "Infants (0-12 Months)",
        "timing": "At Birth",
        "prevents": "Poliomyelitis (Infantile Paralysis)",
        "dose": "2 drops oral",
        "priority": "Mandatory",
        "description": "Zero dose polio drops given at birth before discharge from maternity center."
    },
    {
        "id": "rec-infant-4",
        "vaccine_name": "Pentavalent Vaccine (DTP + Hep B + Hib)",
        "age_group": "Infants (0-12 Months)",
        "timing": "6, 10, and 14 Weeks",
        "prevents": "Diphtheria, Pertussis (Whooping cough), Tetanus, Hepatitis B, and Haemophilus Influenzae type B",
        "dose": "3 primary doses (0.5 ml intramuscular)",
        "priority": "Mandatory",
        "description": "5-in-1 combination vaccine providing broad defense against life-threatening pediatric infections."
    },
    {
        "id": "rec-infant-5",
        "vaccine_name": "Rotavirus Vaccine (RVV)",
        "age_group": "Infants (0-12 Months)",
        "timing": "6, 10, and 14 Weeks",
        "prevents": "Severe rotaviral diarrhea and lethal dehydration",
        "dose": "3 oral doses (5 drops)",
        "priority": "Mandatory",
        "description": "Oral drops preventing acute rotavirus diarrhea in infants and young children."
    },
    {
        "id": "rec-infant-6",
        "vaccine_name": "Pneumococcal Conjugate Vaccine (PCV)",
        "age_group": "Infants (0-12 Months)",
        "timing": "6 Weeks, 14 Weeks & Booster at 9 Months",
        "prevents": "Pneumococcal pneumonia, bacteremia, and meningitis",
        "dose": "2 primary doses + 1 booster (0.5 ml)",
        "priority": "Mandatory",
        "description": "Shields infants against Streptococcus pneumoniae respiratory disease and sepsis."
    },
    {
        "id": "rec-infant-7",
        "vaccine_name": "Measles & Rubella (MR - Dose 1)",
        "age_group": "Infants (0-12 Months)",
        "timing": "9 to 12 Months",
        "prevents": "Measles and Congenital Rubella Syndrome",
        "dose": "First primary dose (0.5 ml subcutaneous)",
        "priority": "Mandatory",
        "description": "Critical immunization administered between 9-12 months for herd immunity against measles."
    },

    # Children (1-6 Years)
    {
        "id": "rec-child-1",
        "vaccine_name": "Measles & Rubella (MR - Dose 2)",
        "age_group": "Children (1-6 Years)",
        "timing": "16 to 24 Months",
        "prevents": "Measles, mumps, and rubella secondary breakthrough",
        "dose": "Second dose (0.5 ml)",
        "priority": "Mandatory",
        "description": "Reinforces lasting immune protection against measles and congenital rubella defects."
    },
    {
        "id": "rec-child-2",
        "vaccine_name": "DPT Booster 1",
        "age_group": "Children (1-6 Years)",
        "timing": "16 to 24 Months",
        "prevents": "Diphtheria, Pertussis, and Tetanus",
        "dose": "Booster dose (0.5 ml)",
        "priority": "Mandatory",
        "description": "First toddler booster to maintain high protective antitoxin titers."
    },
    {
        "id": "rec-child-3",
        "vaccine_name": "DPT Booster 2",
        "age_group": "Children (1-6 Years)",
        "timing": "5 to 6 Years",
        "prevents": "Diphtheria, Pertussis, and Tetanus",
        "dose": "Second booster dose (0.5 ml)",
        "priority": "Mandatory",
        "description": "Pre-school booster protecting children entering classroom environments."
    },
    {
        "id": "rec-child-4",
        "vaccine_name": "Varicella (Chickenpox)",
        "age_group": "Children (1-6 Years)",
        "timing": "15 Months & 4 to 6 Years",
        "prevents": "Varicella zoster (Chickenpox) and complications",
        "dose": "2 doses",
        "priority": "Recommended",
        "description": "Protects against childhood chickenpox and subsequent shingles risk in later life."
    },

    # Adolescents (7-18 Years)
    {
        "id": "rec-adol-1",
        "vaccine_name": "Td (Tetanus & adult Diphtheria)",
        "age_group": "Adolescents (7-18 Years)",
        "timing": "10 Years & 16 Years",
        "prevents": "Tetanus and adult Diphtheria",
        "dose": "0.5 ml intramuscular",
        "priority": "Mandatory",
        "description": "Adolescent milestone boosters maintaining anti-tetanus immunity."
    },
    {
        "id": "rec-adol-2",
        "vaccine_name": "HPV (Human Papillomavirus)",
        "age_group": "Adolescents (7-18 Years)",
        "timing": "9 to 14 Years (2 Doses, 0 and 6 months)",
        "prevents": "Cervical cancer, anal cancer, genital warts, and HPV-associated malignancies",
        "dose": "2-dose schedule (6 months apart)",
        "priority": "High Priority",
        "description": "Highly effective preventative vaccine against oncogenic HPV types, recommended by WHO."
    },

    # Adults (19-49 Years)
    {
        "id": "rec-adult-1",
        "vaccine_name": "Annual Seasonal Influenza (Flu)",
        "age_group": "Adults (19-49 Years)",
        "timing": "Annually (before winter/monsoon)",
        "prevents": "Seasonal Influenza A and B viral pneumonia",
        "dose": "Annual single dose (0.5 ml)",
        "priority": "Recommended",
        "description": "Updated quadrivalent seasonal vaccine lowering risk of flu hospitalizations and work absenteeism."
    },
    {
        "id": "rec-adult-2",
        "vaccine_name": "Td / Tdap Booster",
        "age_group": "Adults (19-49 Years)",
        "timing": "Every 10 Years",
        "prevents": "Tetanus, Diphtheria, and Pertussis (Whooping cough)",
        "dose": "Decennial booster (0.5 ml)",
        "priority": "Mandatory",
        "description": "Adult decennial booster ensuring continuous immunity against contaminated injury tetanus."
    },
    {
        "id": "rec-adult-3",
        "vaccine_name": "Hepatitis B Adult Catch-up",
        "age_group": "Adults (19-49 Years)",
        "timing": "3 Doses (0, 1, 6 months) if not previously vaccinated",
        "prevents": "Chronic Hepatitis B, cirrhosis, and hepatocellular carcinoma",
        "dose": "3-dose series (1.0 ml)",
        "priority": "Recommended",
        "description": "Indicated for healthcare workers, travelers, and adults without prior childhood vaccination."
    },

    # Seniors (50+ Years)
    {
        "id": "rec-senior-1",
        "vaccine_name": "Shingrix (Herpes Zoster / Shingles)",
        "age_group": "Seniors (50+ Years)",
        "timing": "Age 50+ (2 Doses, 2-6 months apart)",
        "prevents": "Shingles and postherpetic severe neuralgia",
        "dose": "2 doses (0.5 ml intramuscular)",
        "priority": "High Priority",
        "description": "Over 90% efficacious recombinant vaccine preventing debilitating nerve pain and shingles rash."
    },
    {
        "id": "rec-senior-2",
        "vaccine_name": "Pneumococcal Polysaccharide (PCV20 / PPSV23)",
        "age_group": "Seniors (50+ Years)",
        "timing": "Age 65+ (or 50+ with chronic conditions)",
        "prevents": "Invasive pneumococcal disease and bacterial pneumonia",
        "dose": "Single dose",
        "priority": "High Priority",
        "description": "Substantially reduces hospitalization risk from severe bacterial pneumonia in seniors."
    },
    {
        "id": "rec-senior-3",
        "vaccine_name": "High-Dose Influenza Vaccine",
        "age_group": "Seniors (50+ Years)",
        "timing": "Annually for Adults 65+",
        "prevents": "Severe influenza complications and cardiac exacerbations",
        "dose": "Annual single dose",
        "priority": "Recommended",
        "description": "Formulated with 4x antigen concentration to elicit robust antibodies in older immune systems."
    },
    {
        "id": "rec-senior-4",
        "vaccine_name": "RSV Vaccine (Arexvy / Abrysvo)",
        "age_group": "Seniors (50+ Years)",
        "timing": "Age 60+ (single dose)",
        "prevents": "Respiratory Syncytial Virus lower respiratory tract illness",
        "dose": "Single dose",
        "priority": "Recommended",
        "description": "Protects older adults and those with COPD, asthma, or heart conditions against acute RSV pneumonia."
    },

    # Maternal / Pregnancy
    {
        "id": "rec-mat-1",
        "vaccine_name": "Tdap / Td (Maternal Immunization)",
        "age_group": "Pregnancy",
        "timing": "During each pregnancy (ideally 27-36 weeks)",
        "prevents": "Neonatal tetanus and infant pertussis",
        "dose": "1 dose per pregnancy",
        "priority": "Mandatory",
        "description": "Transfers maternal antibodies across the placenta to protect the newborn during the first months of life."
    }
]


@router.get("/recommendations")
def get_recommended_vaccines(age_group: Optional[str] = None):
    """
    Returns verified WHO/UIP recommended vaccination schedules by age group.
    """
    if age_group and age_group.lower() != "all":
        query = age_group.lower()
        return [
            v for v in RECOMMENDED_VACCINES
            if query in v["age_group"].lower()
        ]

    return RECOMMENDED_VACCINES


@router.post("/")
def create_vaccination(
    data: VaccinationCreate,
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    vaccine = Vaccination(
        user_id=current_user,
        vaccine_name=data.vaccine_name,
        vaccination_date=data.vaccination_date,
        status=data.status,
        next_due=data.next_due
    )

    db.add(vaccine)
    db.commit()
    db.refresh(vaccine)

    return vaccine


@router.get("/")
def get_vaccinations(
    db: Session = Depends(get_db),
    current_user: int = Depends(get_current_user)
):
    vaccinations = (
        db.query(Vaccination)
        .filter(Vaccination.user_id == current_user)
        .all()
    )

    return vaccinations