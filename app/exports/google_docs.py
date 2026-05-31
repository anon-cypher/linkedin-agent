"""Google Docs export (optional — requires service account or OAuth setup)."""

from __future__ import annotations

import json
from typing import Any

from app.config import Settings
from app.state.state import AgentState


def export_bundle_to_google_doc(state: AgentState, settings: Settings) -> dict[str, Any]:
    """Append a text snapshot to an existing Doc when credentials and doc id are set."""

    if not settings.google_credentials_path or not settings.google_document_id:
        return {"skipped": True, "reason": "GOOGLE_CREDENTIALS_PATH or GOOGLE_DOCUMENT_ID unset"}

    from pathlib import Path

    cred_path = Path(settings.google_credentials_path)
    if not cred_path.is_file():
        return {"skipped": True, "reason": f"credentials file missing: {cred_path}"}

    try:
        from google.oauth2 import service_account
        from googleapiclient.discovery import build
    except ImportError:
        return {"skipped": True, "reason": "google-api-python-client not available"}

    try:
        scopes = ["https://www.googleapis.com/auth/documents"]
        creds = service_account.Credentials.from_service_account_file(str(cred_path), scopes=scopes)
        service = build("docs", "v1", credentials=creds, cache_discovery=False)
        body = {
            "requests": [
                {
                    "insertText": {
                        "location": {"index": 1},
                        "text": _format_bundle(state),
                    }
                }
            ]
        }
        service.documents().batchUpdate(documentId=settings.google_document_id, body=body).execute()
        return {"document_id": settings.google_document_id, "skipped": False}
    except Exception as exc:  # noqa: BLE001 — surface export failures without crashing workflow
        return {"skipped": True, "error": str(exc)}


def _format_bundle(state: AgentState) -> str:
    lines = [
        "=== LinkedIn Agent Export ===",
        f"Topic: {state['topic']}",
        "",
        "Posts:",
        json.dumps(state["linkedin_posts"], indent=2)[:15000],
        "",
        "Carousel:",
        json.dumps(state["carousel_slides"], indent=2)[:8000],
        "",
        "Review:",
        json.dumps(
            {"score": state["review_score"], "feedback": state["review_feedback"]},
            indent=2,
        ),
        "\n",
    ]
    return "\n".join(lines)
