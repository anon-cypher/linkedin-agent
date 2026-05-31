"""Single structured-response envelope for one pipeline step (one deep agent)."""

from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, model_validator

from app.schemas.carousel import CarouselOutput
from app.schemas.posts import WriterOutput
from app.schemas.research import ResearchOutput
from app.schemas.review import ReviewOutput
from app.schemas.trend import TrendOutput

PipelineStep = Literal["trend", "research", "writer", "carousel", "reviewer"]

_STEPS: tuple[PipelineStep, ...] = ("trend", "research", "writer", "carousel", "reviewer")


class PipelineTurnOutput(BaseModel):
    """Exactly one branch must be set — matches the ACTIVE STEP in the user message."""

    model_config = ConfigDict(extra="forbid")

    trend: TrendOutput | None = None
    research: ResearchOutput | None = None
    writer: WriterOutput | None = None
    carousel: CarouselOutput | None = None
    reviewer: ReviewOutput | None = None

    @model_validator(mode="after")
    def _exactly_one_branch(self) -> Self:
        filled = [s for s in _STEPS if getattr(self, s) is not None]
        if len(filled) != 1:
            raise ValueError(
                f"structured output must set exactly one of {_STEPS}; got {filled or 'none'}"
            )
        return self
