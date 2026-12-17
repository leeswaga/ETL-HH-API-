import sys
import os
from datetime import timezone

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

import pytest
from etl.transform import parse_published_at, clean_html, normalize_salary, deduplicate


def test_published_at_is_normalized_to_utc():
    value = "2026-10-28T12:30:00+0400"
    result = parse_published_at(value)
    assert result.tzinfo == timezone.utc
    assert result.isoformat() == "2026-10-28T08:30:00+00:00"


def test_invalid_published_at_is_rejected():
    with pytest.raises(ValueError):
        parse_published_at("not-a-date")


def test_empty_published_at_is_rejected():
    with pytest.raises(ValueError):
        parse_published_at("")


def test_clean_html_strips_tags():
    assert clean_html("<p>Hello <b>world</b></p>") == "Hello world"


def test_clean_html_handles_none():
    assert clean_html(None) is None


def test_clean_html_decodes_entities():
    assert clean_html("A &amp; B") == "A & B"


def test_normalize_salary_empty():
    assert normalize_salary(None) == (None, None, None, None)


def test_normalize_salary_full():
    salary = {"from": 100000, "to": 150000, "currency": "RUR", "gross": True}
    result = normalize_salary(salary)
    assert result == (100000, 150000, "RUR", True)


def test_deduplicate_keeps_last():
    records = [
        {"vacancy_id": 1, "name": "old"},
        {"vacancy_id": 1, "name": "new"},
        {"vacancy_id": 2, "name": "other"},
    ]
    result = deduplicate(records)
    assert len(result) == 2
    assert next(r for r in result if r["vacancy_id"] == 1)["name"] == "new"