import psycopg
import os
from dotenv import load_dotenv
import json

load_dotenv()

database_url=os.environ.get("DATABASE_URL")

def check_database_connection():
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1")
            return cur.fetchone()

def save_experiment(name: str, config: dict) -> int:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO experiments (name, config)
                VALUES (%s, %s)
                RETURNING id
                """,
                (name, json.dumps(config)),
            )
            experiment_id = cur.fetchone()[0]
    return experiment_id

def get_experiment() -> list[dict]:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT * FROM experiments")
            rows = cur.fetchall()
        return [
            {
                "id": row[0],
                "name": row[1],
                "config": row[2],
            }
            for row in rows
        ]


def get_config_by_study_id(study_id: str) -> dict | None:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT config FROM experiments WHERE config #>> '{plan,studyId}' = %s",
                (study_id,),
            )
            row = cur.fetchone()
            
    return row[0] if row is not None else None


def delete_config_by_study_id(study_id: str) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM experiments WHERE config #>> '{plan,studyId}' = %s RETURNING id",
                (study_id,),
            )
            deleted = cur.fetchone()

    return deleted is not None


def update_experiment(experiment_id: int, name: str, config: dict) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE experiments
                SET name = %s, config = %s
                WHERE id = %s
                RETURNING id
                """,
                (name, json.dumps(config), experiment_id),
            )
            updated = cur.fetchone()

    return updated is not None

def delete_experiment(experiment_id: int) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                DELETE FROM experiments
                WHERE id = %s
                RETURNING id
                """,
                (experiment_id,),
            )
            deleted = cur.fetchone()

    return deleted is not None
