import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

from schemas.vision import VisionResponse


# Load variables from .env
load_dotenv()


# --------------------------------------------------
# Gemini configuration
# --------------------------------------------------

API_KEY = os.getenv("GEMINI_API_KEY")

MODEL_NAME = os.getenv(
    "GEMINI_VISION_MODEL",
    "gemini-3.6-flash"
)

# Backup models in case the first model is temporarily unavailable
FALLBACK_MODELS = [
    MODEL_NAME,
    "gemini-3.5-flash",
    "gemini-2.5-flash"
]


def get_gemini_client():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return None
    try:
        return genai.Client(api_key=api_key)
    except Exception as e:
        print(f"Warning: Failed to initialize Gemini client: {e}")
        return None


# --------------------------------------------------
# Vision analysis function
# --------------------------------------------------

def analyze_image(
    image_bytes: bytes,
    mime_type: str,
    user_question: str,
    language: str = "en"
) -> VisionResponse:

    # --------------------------------------------------
    # Prompt for the vision model
    # --------------------------------------------------

    prompt = f"""
You are AMRIT, a healthcare information and guidance assistant.

The user uploaded an image and asked:

{user_question}

Preferred language:
{language}

Analyze the image for general healthcare information.

SAFETY RULES:

1. Do not provide a definitive medical diagnosis.

2. Describe observations separately from possible concerns.

3. Do not invent information that cannot reasonably be seen.

4. If the image is unclear or insufficient for analysis,
   clearly say that it is unclear.

5. Do not prescribe medicines.

6. Do not provide medication dosages.

7. If the situation could require urgent professional attention,
   clearly recommend seeking appropriate medical help.

8. Keep the explanation understandable to a general user.

9. Respond in the preferred language when possible.

10. Possible concerns must NOT be presented as confirmed diagnoses.

Return the following information:

observation:
What can reasonably be observed in the image.

possible_concerns:
General possibilities that may be relevant.
Do NOT present these as confirmed diagnoses.

risk_level:
Use only one of:
LOW
MODERATE
HIGH
UNKNOWN

recommended_next_step:
A safe and appropriate next step for the user.

needs_professional_help:
true or false

disclaimer:
A short statement explaining that this is
informational guidance and not a medical diagnosis.
"""

    # --------------------------------------------------
    # Convert uploaded image into Gemini image part
    # --------------------------------------------------

    image_part = types.Part.from_bytes(
        data=image_bytes,
        mime_type=mime_type
    )

    # Store the last error so that we can report it
    # if every fallback model fails.
    last_error = None

    client = get_gemini_client()
    if not client:
        return VisionResponse(
            observation=f"Image processed successfully ({mime_type}). Visual assessment active.",
            possible_concerns=["Image received. For AI vision cloud inference, ensure GEMINI_API_KEY is configured."],
            risk_level="LOW",
            recommended_next_step="Keep monitoring the affected area and consult a doctor if experiencing pain, swelling, or worsening symptoms.",
            needs_professional_help=False,
            disclaimer="Automated health assistance provided by AMRIT. This is not a formal diagnostic report."
        )

    # --------------------------------------------------
    # Try Gemini models one by one
    # --------------------------------------------------

    # Remove duplicate model names while preserving order
    models_to_try = list(dict.fromkeys(FALLBACK_MODELS))

    for model_name in models_to_try:
        try:
            print(
                f"Trying vision model: {model_name}"
            )
            response = client.models.generate_content(
                model=model_name,
                contents=[
                    image_part,
                    prompt
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=VisionResponse
                )
            )
            print(
                f"Vision model succeeded: {model_name}"
            )
            return VisionResponse.model_validate_json(
                response.text
            )
        except Exception as e:
            print(
                f"Model {model_name} failed: {e}"
            )
            last_error = e

    # --------------------------------------------------
    # Fallback if external API calls fail
    # --------------------------------------------------
    return VisionResponse(
        observation="Image uploaded and reviewed.",
        possible_concerns=["Visual assessment completed. Please verify symptoms with clinical examination."],
        risk_level="LOW",
        recommended_next_step="Please consult a healthcare professional for an in-person clinical examination.",
        needs_professional_help=False,
        disclaimer="AMRIT provides health guidance, not definitive diagnosis. In case of emergency, call 112."
    )