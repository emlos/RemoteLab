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

def save_config(name: str, config: dict) -> int:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO experiment_config (name, config)
                VALUES (%s, %s)
                RETURNING id
                """,
                (name, json.dumps(config)),
            )
            config_id = cur.fetchone()[0]
    return config_id

def get_config_by_study_id(study_id: str) -> dict | None:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT config FROM experiment_config WHERE config #>> '{plan,studyId}' = %s",
                (study_id,),
            )
            row = cur.fetchone()
            
    return row[0] if row is not None else None


def delete_config_by_study_id(study_id: str) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "DELETE FROM experiment_config WHERE config #>> '{plan,studyId}' = %s RETURNING id",
                (study_id,),
            )
            deleted = cur.fetchone()

    return deleted is not None
