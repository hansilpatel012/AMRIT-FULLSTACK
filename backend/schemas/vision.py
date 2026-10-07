from pydantic import BaseModel


class VisionResponse(BaseModel):
    observation: str
    possible_concerns: list[str]
    risk_level: str
    recommended_next_step: str
    needs_professional_help: bool
    disclaimer: str