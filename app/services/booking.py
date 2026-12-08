"""Slot filling: the LLM proposes values, this module decides what to accept."""
from datetime import date, datetime, time
from typing import Any

from pydantic import BaseModel, EmailStr, TypeAdapter, ValidationError


class BookingDraft(BaseModel):
    name: str | None = None
    email: str | None = None
    date: str | None = None
    time: str | None = None
    awaiting_confirmation: bool = False

    def missing(self) -> list[str]:
        return [f for f in ("name", "email", "date", "time") if not getattr(self, f)]


def merge(draft: BookingDraft, found: dict[str, Any], message: str, now: datetime) -> tuple[BookingDraft, list[str]]:
    data = draft.model_dump()
    errors: list[str] = []
    for field in ("name", "email", "date", "time"):
        value = str(found.get(field) or "").strip()
        if not value:
            continue
        # Names and emails must be typed by the user, never guessed by the model.
        if field in ("name", "email") and value.casefold() not in message.casefold():
            continue
        try:
            if field == "email":
                TypeAdapter(EmailStr).validate_python(value)
            elif field == "date":
                if date.fromisoformat(value) < now.date():
                    raise ValueError("past date")
            elif field == "time":
                value = time.fromisoformat(value).strftime("%H:%M")
        except (ValueError, ValidationError):
            errors.append(f"That {field} isn't valid.")
            continue
        data[field] = value
    if data["date"] and data["time"]:
        if datetime.fromisoformat(f"{data['date']}T{data['time']}") <= now.replace(tzinfo=None):
            data["time"] = None
            errors.append("That time has already passed.")
    updated = BookingDraft(**data)
    if updated != draft:
        updated.awaiting_confirmation = False
    return updated, errors
