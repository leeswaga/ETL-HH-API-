from datetime import datetime, timedelta
from airflow.decorators import dag, task

DEFAULT_ARGS = {
    "owner": "data-engineering",
    "retries": 3,
    "retry_delay": timedelta(minutes=2),
}

@dag(
    dag_id="hh_vacancies_etl",
    schedule="0 3 * * *",
    start_date=datetime(2026, 1, 1),
    catchup=False,
    default_args=DEFAULT_ARGS,
    max_active_runs=1,
    tags=["hh", "etl"],
)
def hh_vacancies_etl():
    @task
    def make_segments():
        return [{"area": 1, "role": 96, "date": "2026-12-17"}]

    @task
    def extract_search(segment):
        return f"raw/vacancies/search/{segment['date']}/page=000.json"

    @task
    def select_changed(search_objects):
        return [12345678, 87654321]

    @task
    def extract_card(vacancy_id):
        return f"raw/vacancies/cards/{vacancy_id}.json"

    @task
    def transform(card_objects):
        return {"rows": 2, "quarantine": 0}

    @task
    def validate(transformed):
        return transformed

    @task
    def load_staging(validated):
        return "staging loaded"

    @task
    def merge_core(staged):
        return "core merged"

    @task
    def build_mart(merged):
        return "mart built"

    segments = make_segments()
    search_objects = extract_search.expand(segment=segments)
    changed_ids = select_changed(search_objects)
    cards = extract_card.expand(vacancy_id=changed_ids)
    transformed = transform(cards)
    checked = validate(transformed)
    staged = load_staging(checked)
    merged = merge_core(staged)
    build_mart(merged)

hh_vacancies_etl()