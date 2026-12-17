import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from etl.load import compute_hash, merge_upsert


def test_hash_is_deterministic():
    rec = {"vacancy_id": 1, "name": "Python Dev", "area_id": 1}
    assert compute_hash(rec) == compute_hash(rec)


def test_hash_changes_on_content():
    rec1 = {"vacancy_id": 1, "name": "Python Dev"}
    rec2 = {"vacancy_id": 1, "name": "Senior Python Dev"}
    assert compute_hash(rec1) != compute_hash(rec2)


def test_merge_upsert_idempotent():
    """Повторный запуск с теми же данными не создаёт новых версий."""
    existing = {}
    incoming = [{"vacancy_id": 1, "name": "Dev", "observed_at": "2026-12-17"}]

    first_run = merge_upsert(existing, incoming)
    assert len(first_run) == 1

    existing[1] = first_run[0]
    second_run = merge_upsert(existing, incoming)
    assert len(second_run) == 0  # хеш совпал — ничего не создали


def test_merge_upsert_creates_new_version_on_change():
    existing = {
        1: {
            "vacancy_id": 1,
            "record_hash": compute_hash({"vacancy_id": 1, "name": "Dev"}),
            "is_current": True,
            "valid_from": "2026-12-16",
            "valid_to": None,
        }
    }
    incoming = [{"vacancy_id": 1, "name": "Senior Dev", "observed_at": "2026-12-17"}]
    new_versions = merge_upsert(existing, incoming)
    assert len(new_versions) == 1
    assert existing[1]["is_current"] is False