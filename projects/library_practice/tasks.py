import json
import os
import sqlite3
import sys
from contextlib import closing
from pathlib import Path

import django
from django.db import connection
from django.db.models import Value
from django.db.models.functions import Coalesce

PROJECT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_DIR / "Для запуска"))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import Book, BookSelection

RESULTS_DB = PROJECT_DIR / "results.sqlite3"


def orm_results():
    gorky = list(Book.objects.filter(author="Горький").order_by("id").values("id", "title"))
    earliest = list(
        Book.objects.order_by("publication_year", "id").values("id", "title", "publication_year")[:5]
    )
    stories = list(
        Book.objects.filter(genre="рассказ")
        .annotate(available_copies=Coalesce("bookcopy__available_copies", Value(0)))
        .order_by("id")
        .values("id", "title", "available_copies")
    )
    since_1850 = Book.objects.filter(publication_year__gte=1850).count()
    return [gorky, earliest, stories, since_1850]


def save_selection(earliest):
    selected_ids = sorted(book["id"] for book in earliest[:3])
    if len(selected_ids) < 3:
        raise RuntimeError("В каталоге должно быть минимум три книги для подборки.")

    sql = (PROJECT_DIR / "task5.txt").read_text(encoding="utf-8")
    with connection.cursor() as cursor:
        cursor.execute(sql)
    saved_ids = list(
        BookSelection.objects.filter(book_id__in=selected_ids)
        .order_by("book_id")
        .values_list("book_id", flat=True)
    )
    if saved_ids != selected_ids:
        raise RuntimeError("В личной подборке отсутствуют выбранные книги.")
    return saved_ids


def save_and_show_results(results):
    with closing(sqlite3.connect(RESULTS_DB)) as database, database:
        database.execute(
            "CREATE TABLE IF NOT EXISTS results (task_no INTEGER PRIMARY KEY, result_json TEXT NOT NULL)"
        )
        database.executemany(
            """
            INSERT INTO results (task_no, result_json) VALUES (?, ?)
            ON CONFLICT (task_no) DO UPDATE SET result_json = excluded.result_json
            """,
            [(number, json.dumps(result, ensure_ascii=False)) for number, result in enumerate(results, 1)],
        )

    with closing(sqlite3.connect(RESULTS_DB)) as database:
        for task_no, result_json in database.execute(
            "SELECT task_no, result_json FROM results ORDER BY task_no"
        ):
            print(f"Пункт {task_no}: {result_json}")


def main():
    results = orm_results()
    results.append(save_selection(results[1]))
    save_and_show_results(results)


if __name__ == "__main__":
    try:
        main()
    finally:
        connection.close()
