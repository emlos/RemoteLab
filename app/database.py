import psycopg
import os
from dotenv import load_dotenv
import json
import base64
import hashlib
import secrets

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
                """
                SELECT config FROM experiment_config
                WHERE config #>> '{plan,studyId}' = %s
                AND is_deleted = FALSE
                """,
                (study_id,),
            )
            row = cur.fetchone()
            
    return row[0] if row is not None else None


def delete_config_by_study_id(study_id: str) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE experiment_config
                SET is_deleted = TRUE,
                    deleted_on = CURRENT_TIMESTAMP
                WHERE config #>> '{plan,studyId}' = %s
                    AND is_deleted = FALSE
                RETURNING id
                """,
                (study_id,),
            )
            deleted = cur.fetchone()

    return deleted is not None


def _generate_participant_code(study_id: str) -> str:
    seed = study_id.encode("utf-8") + b":" + secrets.token_bytes(32)
    return base64.b32encode(hashlib.sha256(seed).digest()).decode("ascii")[:8]


def create_participation_codes(study_id: str, count: int) -> list[str] | None:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id FROM experiment_config
                WHERE config #>> '{plan,studyId}' = %s
                AND is_deleted = FALSE
                FOR KEY SHARE
                """,
                (study_id,),
            )
            study = cur.fetchone()
            if study is None:
                return None

            codes = []
            while len(codes) < count:
                code = _generate_participant_code(study_id)
                cur.execute(
                    """
                    INSERT INTO participation_codes ("participantCode", study_id)
                    VALUES (%s, %s)
                    ON CONFLICT ("participantCode") DO NOTHING
                    RETURNING "participantCode"
                    """,
                    (code, study[0]),
                )
                inserted = cur.fetchone()
                if inserted is not None:
                    codes.append(inserted[0])

    return codes

def complete_participation_code(code: str) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE participation_codes
                SET valid = FALSE
                WHERE "participantCode" = %s
                RETURNING "participantCode"
                """,
                (code,),
            )
            completed = cur.fetchone()

    return completed is not None

def get_config_by_participation_code(code: str) -> tuple[bool, dict] | None:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT codes.valid, study.config
                FROM participation_codes AS codes
                JOIN experiment_config AS study ON study.id = codes.study_id
                WHERE codes."participantCode" = %s
                AND study.is_deleted = FALSE
                """,
                (code,),
            )
            return cur.fetchone()


def delete_calibration_by_participant_code(code: str) -> bool:
    with psycopg.connect(database_url) as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE calibration_data
                SET is_deleted = TRUE,
                    deleted_on = CURRENT_TIMESTAMP
                WHERE "participantCode" = %s
                    AND is_deleted = FALSE
                RETURNING id
                """,
                (code,),
            )
            deleted = cur.fetchone()

    return deleted is not None
