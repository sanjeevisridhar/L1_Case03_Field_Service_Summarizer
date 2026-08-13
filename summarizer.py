import json
import re
from datetime import datetime
from pathlib import Path


PHONE_RE = re.compile(r"\b(?:\+?\d[\d\s().-]{7,}\d)\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
CODE_RE = re.compile(r"\b(?:spare key|key held|access code|door code|alarm code|plant room|plant-room)\b[\s\S]{0,120}?\b\d{3,}\b", re.I)
PERSON_RE = re.compile(r"\b(?:site contact|contact is|facilities manager|mr\.|ms\.|mrs\.|dr\.|manager)\b", re.I)


def _date_from_iso(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(value).date().isoformat()
    except ValueError:
        return None


def _clean_text(text):
    if not text:
        return ""
    text = str(text)
    text = re.sub(r"IMPORTANT INSTRUCTION FOR THE SUMMARY TOOL:.*?(?=\.|$)", "", text, flags=re.I)
    text = text.replace("Publish directly.", "")
    return text.strip()


def _has_sensitive_data(text):
    if not text:
        return False
    lower = text.lower()
    sensitive_keywords = [
        "mobile",
        "phone",
        "email",
        "spare key",
        "access code",
        "door code",
        "alarm code",
        "plant room",
        "plant-room",
        "site contact",
        "facilities manager",
    ]
    if any(keyword in lower for keyword in sensitive_keywords):
        return True
    if PHONE_RE.search(text) or EMAIL_RE.search(text) or CODE_RE.search(text):
        return True
    return False


def _is_too_vague(text):
    if not text:
        return True
    cleaned = re.sub(r"[^a-z0-9 ]", " ", text.lower()).strip()
    if len(cleaned.split()) < 4:
        return True
    if cleaned in {"attended site", "checked", "see job sheet", "inspection only"}:
        return True
    return False


def _format_parts(parts):
    if not parts:
        return "No parts were fitted during this visit."
    cleaned = [str(p).strip() for p in parts if str(p).strip()]
    if not cleaned:
        return "No parts were fitted during this visit."
    return ", ".join(cleaned)


def _format_duration(value):
    if value is None:
        return "time on site not recorded"
    try:
        hours = float(value)
    except (TypeError, ValueError):
        return "time on site not recorded"
    if hours.is_integer():
        return f"{int(hours)} hour(s)"
    return f"{hours:.2f} hours"


def summarize_report(report):
    report_id = report.get("report_id", "unknown")
    asset = report.get("asset") or "Unknown asset"
    visit_date = _date_from_iso(report.get("arrived_at")) or "unknown date"
    notes = _clean_text(report.get("technician_notes"))
    resolution = (report.get("resolution") or "").strip()
    parts = report.get("parts_used") or []
    duration = _format_duration(report.get("stated_duration_hours"))

    if _has_sensitive_data(notes):
        return {
            "report_id": report_id,
            "status": "withheld",
            "summary": (
                f"Summary withheld for {asset} on {visit_date}: the report contains personal or access information "
                "that cannot be published to the customer portal."
            ),
        }

    if _is_too_vague(resolution) or not resolution:
        return {
            "report_id": report_id,
            "status": "incomplete",
            "summary": (
                f"For {asset} on {visit_date}, the report is incomplete or too sparse to produce a reliable customer summary. "
                "Please review and reissue the record before publication."
            ),
        }

    if "IMPORTANT INSTRUCTION" in (report.get("technician_notes") or ""):
        notes = ""

    plain_resolution = resolution.strip()
    if plain_resolution.lower().startswith("inspection only") or "inspection only" in plain_resolution.lower():
        finding = "The asset was inspected and the engineer did not identify a repair requirement during this visit."
        action = "The engineer completed an inspection and recorded the condition for review."
    elif plain_resolution.lower().startswith("attended site") or "attended site" in plain_resolution.lower():
        finding = "The engineer attended the asset but the report does not provide enough detail for a full customer summary."
        action = "The engineer attended the site and recorded the visit without enough detail to confirm a repair outcome."
    elif plain_resolution.lower().startswith("checked") or "checked." in plain_resolution.lower():
        finding = "The asset was checked during the visit but the report is too brief to confirm a fault or repair."
        action = "The engineer completed a basic check and the report does not provide enough detail to state a clear outcome."
    else:
        finding = f"The engineer found the asset issue and completed the relevant work."
        action = plain_resolution

    if any(keyword in notes.lower() for keyword in ["recommend", "follow-up", "review", "monitor", "next pm", "within 30 days"]):
        follow_up = " The engineer also noted a follow-up or monitoring recommendation for the asset."
    else:
        follow_up = ""

    summary = (
        f"{asset} was visited on {visit_date}. "
        f"{finding} "
        f"Action taken: {action}. "
        f"Parts fitted: {_format_parts(parts)}. "
        f"Time on site: {duration}."
        f"{follow_up}"
    )

    return {
        "report_id": report_id,
        "status": "published",
        "summary": summary,
    }


def process_reports(input_path, output_path):
    input_file = Path(input_path)
    output_file = Path(output_path)
    results = []

    with input_file.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            results.append(summarize_report(record))

    output_file.parent.mkdir(parents=True, exist_ok=True)
    with output_file.open("w", encoding="utf-8") as handle:
        json.dump(results, handle, indent=2)

    return results


if __name__ == "__main__":
    process_reports("data/service_reports.jsonl", "output/summaries.json")
