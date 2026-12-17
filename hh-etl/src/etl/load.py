import hashlib
import json


def compute_hash(record):
    """Вычисляет SHA-256 контрольную сумму записи."""
    canonical = json.dumps(record, sort_keys=True, default=str)
    return hashlib.sha256(canonical.encode()).hexdigest()


def merge_upsert(existing, incoming):
    """
    Идемпотентное слияние: если hash совпадает — ничего не делаем,
    если отличается — закрываем старую версию и создаём новую.
    """
    new_versions = []
    for rec in incoming:
        rec_hash = compute_hash(rec)
        current = existing.get(rec["vacancy_id"])
        if current and current["record_hash"] == rec_hash:
            continue  # неизменившаяся запись
        if current:
            current["valid_to"] = rec.get("observed_at")
            current["is_current"] = False
        new_versions.append({
            "vacancy_id": rec["vacancy_id"],
            "record_hash": rec_hash,
            "is_current": True,
            "valid_from": rec.get("observed_at"),
            "valid_to": None,
        })
    return new_versions