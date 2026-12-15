"""Structured output schema — mirrors cms_full lib/services/ai_service.dart."""

SITE_TASK_RESPONSE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "progress_percent": {"type": "NUMBER"},
        "summary": {"type": "STRING"},
        "observations": {"type": "ARRAY", "items": {"type": "STRING"}},
        "safety_findings": {"type": "ARRAY", "items": {"type": "STRING"}},
        "safety_severity": {"type": "STRING"},
        "people_total": {"type": "INTEGER"},
        "people_with_ppe": {"type": "INTEGER"},
        "equipment": {"type": "ARRAY", "items": {"type": "STRING"}},
        "risk_level": {"type": "STRING"},
        "confidence": {"type": "INTEGER"},
        "image_quality": {"type": "STRING"},
        "recommendations": {"type": "ARRAY", "items": {"type": "STRING"}},
        "quantities": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "item": {"type": "STRING"},
                    "number": {"type": "STRING"},
                    "size": {"type": "STRING"},
                    "material": {"type": "STRING"},
                    "quantity": {"type": "STRING"},
                    "unit": {"type": "STRING"},
                },
                "required": ["item", "number", "size", "material", "quantity", "unit"],
            },
        },
        "images": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "index": {"type": "INTEGER"},
                    "description": {"type": "STRING"},
                    "observations": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "safety_findings": {"type": "ARRAY", "items": {"type": "STRING"}},
                    "risk_level": {"type": "STRING"},
                    "visible_progress_percent": {"type": "NUMBER"},
                },
                "required": [
                    "index",
                    "description",
                    "observations",
                    "safety_findings",
                    "risk_level",
                    "visible_progress_percent",
                ],
            },
        },
    },
    "required": [
        "progress_percent",
        "summary",
        "observations",
        "safety_findings",
        "safety_severity",
        "people_total",
        "people_with_ppe",
        "equipment",
        "risk_level",
        "confidence",
        "image_quality",
        "recommendations",
        "quantities",
        "images",
    ],
}


def build_site_task_prompt(
    *,
    task_name: str,
    task_description: str,
    previous_progress: float,
    project_name: str,
    image_count: int,
) -> str:
    project = project_name or "solar power project"
    return f"""
You are an experienced solar-plant construction site engineer reviewing site photos.
Project: {project}
Task being reported: "{task_name}"
Task scope: {task_description}
Progress already recorded for this task: {round(previous_progress)}%
Photos attached: {image_count}

Judge ONLY what is visible. Do not invent details.
Return JSON matching the response schema (progress_percent, summary, quantities with item/number/size/material/quantity/unit, images per photo, etc.).
""".strip()