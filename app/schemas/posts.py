"""Pydantic models for LinkedIn writer output."""

from typing import Literal, Self

from pydantic import BaseModel, Field, model_validator

PostStyle = Literal["listicle", "contrarian", "story", "step_by_step", "future_prediction"]

_EXPECTED_STYLES: frozenset[str] = frozenset(
    {"listicle", "contrarian", "story", "step_by_step", "future_prediction"}
)


class LinkedInVariant(BaseModel):
    style: PostStyle
    hook: str
    body: str
    cta: str


class WriterOutput(BaseModel):
    """Exactly five LinkedIn variants as required by the spec."""

    variants: list[LinkedInVariant] = Field(
        description="Five posts: listicle, contrarian, story, step-by-step, future prediction",
        min_length=5,
        max_length=5,
    )

    @model_validator(mode="after")
    def _styles_cover_requirements(self) -> Self:
        styles = {v.style for v in self.variants}
        if styles != _EXPECTED_STYLES:
            raise ValueError(f"variants must cover exactly {_EXPECTED_STYLES}, got {styles}")
        return self
