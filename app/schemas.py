from typing import List, Optional, Literal
from pydantic import BaseModel, Field, model_validator

PoemType = Literal["sonnet", "haiku", "free_verse", "limerick", "ode"]
RhymeScheme = Literal["ABAB", "AABB", "ABBA", "AABBA", "FREE"]


class PoemRequest(BaseModel):
    character: str = Field(..., min_length=2, max_length=200, description="Subject or persona")
    poem_type: PoemType = Field(default="sonnet")
    figures_of_speech: List[str] = Field(default_factory=lambda: ["metaphor"])
    rhyme_scheme: RhymeScheme = Field(default="ABAB")
    tone: str = Field(default="reflective", min_length=2, max_length=60)
    regenerate_nonce: int = Field(default=0, ge=0)

    @model_validator(mode="after")
    def validate_form_constraints(self):
        # Prevent impossible constraints with clear 422 errors
        if self.poem_type == "haiku" and self.rhyme_scheme != "FREE":
            raise ValueError("Haiku uses a 5-7-5 unrhymed structure; please select rhyme_scheme='FREE'.")
        if self.poem_type == "limerick" and self.rhyme_scheme not in ("AABBA", "FREE"):
            raise ValueError("Limericks typically use rhyme_scheme='AABBA' (or 'FREE').")
        # Clean & cap figures of speech
        cleaned = [f.strip().lower()[:40] for f in self.figures_of_speech if f.strip()]
        self.figures_of_speech = cleaned[:6] or ["metaphor"]
        self.character = " ".join(self.character.split())
        self.tone = " ".join(self.tone.split())
        return self


class RegenerateRequest(BaseModel):
    parent_poem_id: str
    feedback: str = Field(default="", max_length=300, description="Guidance for the next draft")
    temperature_bump: float = Field(default=0.15, ge=0.0, le=0.5)


class EditPoemRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    poem: str = Field(..., min_length=1, max_length=8000)


class ExportPdfRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    poem: str = Field(..., min_length=1, max_length=8000)
    character: str = Field(default="Custom Persona", max_length=200)
    poem_type: str = Field(default="free_verse", max_length=40)
    rhyme_scheme: str = Field(default="FREE", max_length=20)
    figures_of_speech: List[str] = Field(default_factory=list)
    tone: str = Field(default="reflective", max_length=60)
    version: int = Field(default=1, ge=1)


class PoemResponse(BaseModel):
    poem_id: str
    version: int
    title: str
    poem: str
    stanzas: int
    word_count: int
    character: str
    poem_type: str
    figures_of_speech: List[str]
    rhyme_scheme: str
    tone: str
    figures_used: List[str]
    warnings: List[str]
    source: str
    created_at: str
