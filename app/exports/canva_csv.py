"""Write carousel blueprint to CSV (pandas)."""

from pathlib import Path

import pandas as pd


def write_carousel_csv(slides: list[dict], path: Path) -> None:
    rows: list[dict] = []
    for i, slide in enumerate(slides):
        rows.append(
            {
                "Slide_Number": i + 1,
                "Headline": slide.get("headline", ""),
                "Description": slide.get("description", ""),
                "CTA": slide.get("cta", ""),
            }
        )
    pd.DataFrame(rows).to_csv(path, index=False)
