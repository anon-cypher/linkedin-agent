"""Carousel blueprint schema."""

from typing import Self

from pydantic import BaseModel, Field, model_validator


class CarouselSlide(BaseModel):
    headline: str
    description: str
    cta: str


class CarouselOutput(BaseModel):
    slides: list[CarouselSlide] = Field(
        description="Seven to eight Canva-ready slides",
        min_length=7,
        max_length=8,
    )

    @model_validator(mode="after")
    def _slide_count(self) -> Self:
        n = len(self.slides)
        if not 7 <= n <= 8:
            raise ValueError("slides must contain 7 or 8 items")
        return self
