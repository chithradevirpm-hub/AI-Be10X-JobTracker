import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import TypedDict

DB_PATH = Path(__file__).with_name("jobs.db")


class Application(TypedDict):
    id: int
    company: str
    role: str
    salary: str
    stage: str
    applied_on: str
    link: str


class DashboardStats(TypedDict):
    total_applications: int
    interviews: int
    offers: int
    response_rate: float


def create_table() -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company TEXT NOT NULL,
                    role TEXT NOT NULL,
                    salary TEXT NOT NULL,
                    stage TEXT NOT NULL,
                    applied_on TEXT NOT NULL,
                    link TEXT NOT NULL
                )
                """
            )


def add_application(
    company: str,
    role: str,
    salary: str,
    stage: str,
    applied_on: date,
    link: str,
) -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute(
                """
                INSERT INTO applications (company, role, salary, stage, applied_on, link)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (company, role, salary, stage, applied_on.isoformat(), link),
            )


def get_all_applications() -> list[Application]:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        rows = connection.execute(
            "SELECT id, company, role, salary, stage, applied_on, link "
            "FROM applications ORDER BY id DESC"
        ).fetchall()
    return [Application(**dict(row)) for row in rows]


def get_dashboard_stats() -> DashboardStats:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute(
            """
            SELECT
                COUNT(*) AS total_applications,
                COUNT(CASE WHEN stage = 'Interview' THEN 1 END) AS interviews,
                COUNT(CASE WHEN stage = 'Offer' THEN 1 END) AS offers,
                COUNT(CASE WHEN stage IN ('OA', 'Interview', 'Offer') THEN 1 END)
                    AS responses
            FROM applications
            """
        ).fetchone()

    total = row["total_applications"]
    return {
        "total_applications": total,
        "interviews": row["interviews"],
        "offers": row["offers"],
        "response_rate": row["responses"] / total * 100 if total else 0.0,
    }


def update_stage(application_id: int, stage: str) -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute(
                "UPDATE applications SET stage = ? WHERE id = ?",
                (stage, application_id),
            )


def delete_application(application_id: int) -> None:
    with closing(sqlite3.connect(DB_PATH)) as connection:
        with connection:
            connection.execute(
                "DELETE FROM applications WHERE id = ?",
                (application_id,),
            )
