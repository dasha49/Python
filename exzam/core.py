"""Core validation and normalization rules for the incident log."""

from typing import Any


class ValidationError(ValueError):
    """Raised when incident data does not satisfy the business rules."""

    def __init__(self, errors: dict[str, str]):
        self.errors = errors
        super().__init__("Некоректні дані інциденту")


def normalize_incident(data: dict[str, Any]) -> dict[str, Any]:
    """Normalize user input before validation.

    - trims leading/trailing spaces;
    - replaces repeated whitespace with a single space;
    - accepts a comma as a decimal separator for severity.
    """
    normalized = dict(data)

    for field, value in normalized.items():
        if isinstance(value, str):
            value = " ".join(value.strip().split())
            if field == "severity":
                value = value.replace(",", ".")
            normalized[field] = value

    return normalized


def validate_incident(data: Any) -> dict[str, Any]:
    """Validate normalized incident data and return its clean representation."""
    if not isinstance(data, dict):
        raise ValidationError({"body": "Очікується JSON-об'єкт."})

    errors: dict[str, str] = {}

    title = data.get("title")
    description = data.get("description")
    severity = data.get("severity")
    location = data.get("location")

    if not isinstance(title, str) or not title:
        errors["title"] = "Поле title є обов'язковим і має бути текстом."
    elif len(title) > 100:
        errors["title"] = "Поле title не може містити більше 100 символів."

    if not isinstance(description, str) or not description:
        errors["description"] = "Поле description є обов'язковим і має бути текстом."

    if not isinstance(location, str) or not location:
        errors["location"] = "Поле location є обов'язковим і має бути текстом."

    try:
        # bool is a subclass of int in Python, so reject it explicitly.
        if isinstance(severity, bool):
            raise ValueError
        numeric_severity = float(severity)
        if not numeric_severity.is_integer() or not 1 <= numeric_severity <= 5:
            raise ValueError
        severity_value = int(numeric_severity)
    except (TypeError, ValueError):
        errors["severity"] = "Поле severity має бути цілим числом від 1 до 5."
        severity_value = None

    if errors:
        raise ValidationError(errors)

    return {
        "title": title,
        "description": description,
        "severity": severity_value,
        "location": location,
    }
