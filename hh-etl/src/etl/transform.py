import re
import html
from datetime import datetime, timezone, timedelta

TAG_RE = re.compile(r"<[^>]+>")


def clean_html(value):
    """Удаляет HTML-теги и нормализует пробелы."""
    if value is None:
        return None
    text = TAG_RE.sub(" ", str(value))
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def parse_published_at(value):
    """Приводит дату ISO 8601 со смещением к UTC."""
    if not value:
        raise ValueError("Empty date value")
    try:
        # Формат HH API: 2026-10-28T12:30:00+0400
        if "+" in value[10:]:
            base, tz = value.rsplit("+", 1)
            dt = datetime.strptime(base, "%Y-%m-%dT%H:%M:%S")
            hours = int(tz[:2])
            return dt.replace(tzinfo=timezone.utc) - timedelta(hours=hours)
        return datetime.fromisoformat(value).astimezone(timezone.utc)
    except Exception as e:
        raise ValueError(f"Invalid date format: {value}") from e


def normalize_salary(salary_dict):
    """Извлекает границы зарплаты."""
    if not salary_dict:
        return None, None, None, None
    return (
        salary_dict.get("from"),
        salary_dict.get("to"),
        salary_dict.get("currency"),
        salary_dict.get("gross"),
    )


def deduplicate(records):
    """Удаляет дубликаты по vacancy_id, оставляя последнюю версию."""
    seen = {}
    for rec in records:
        vid = rec.get("vacancy_id")
        if vid:
            seen[vid] = rec
    return list(seen.values())