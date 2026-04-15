import os
import sqlite3
from typing import Any, Dict, List, Optional

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "scans.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def save_scan_result(
    email: str,
    masked_email: str,
    mode: str,
    breach_found: bool,
    breach_count: int,
    risk: Dict[str, Any],
    breaches: List[Dict[str, Any]],
    exposed_data: List[str],
    safety_steps: List[str],
    manual_help: List[str]
) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO scans (
            email, masked_email, mode, breach_found, breach_count,
            risk_level, risk_color, risk_score
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        email,
        masked_email,
        mode,
        1 if breach_found else 0,
        breach_count,
        risk.get("level"),
        risk.get("color"),
        risk.get("score", 0)
    ))

    scan_id = cursor.lastrowid

    for breach in breaches:
        cursor.execute("""
            INSERT INTO breaches (
                scan_id, breach_name, breach_domain, breach_date, description
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            scan_id,
            breach.get("name", "Unknown Breach"),
            breach.get("domain", "Unknown"),
            breach.get("breach_date", "Unknown"),
            breach.get("description", "No description available.")
        ))

    for item in exposed_data:
        cursor.execute("""
            INSERT INTO exposed_data (scan_id, data_type)
            VALUES (?, ?)
        """, (scan_id, item))

    for step in safety_steps:
        cursor.execute("""
            INSERT INTO safety_steps (scan_id, step_text)
            VALUES (?, ?)
        """, (scan_id, step))

    for help_item in manual_help:
        cursor.execute("""
            INSERT INTO manual_help (scan_id, help_text)
            VALUES (?, ?)
        """, (scan_id, help_item))

    conn.commit()
    conn.close()

    return scan_id


def get_scan_by_id(scan_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM scans WHERE id = ?", (scan_id,))
    scan = cursor.fetchone()

    if not scan:
        conn.close()
        return None

    cursor.execute("SELECT * FROM breaches WHERE scan_id = ?", (scan_id,))
    breaches = [dict(row) for row in cursor.fetchall()]

    cursor.execute("SELECT data_type FROM exposed_data WHERE scan_id = ?", (scan_id,))
    exposed_data = [row["data_type"] for row in cursor.fetchall()]

    cursor.execute("SELECT step_text FROM safety_steps WHERE scan_id = ?", (scan_id,))
    safety_steps = [row["step_text"] for row in cursor.fetchall()]

    cursor.execute("SELECT help_text FROM manual_help WHERE scan_id = ?", (scan_id,))
    manual_help = [row["help_text"] for row in cursor.fetchall()]

    result = {
        "scan": dict(scan),
        "breaches": breaches,
        "exposed_data": exposed_data,
        "safety_steps": safety_steps,
        "manual_help": manual_help
    }

    conn.close()
    return result


def get_recent_scans(limit: int = 10) -> List[Dict[str, Any]]:
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM scans
        ORDER BY created_at DESC, id DESC
        LIMIT ?
    """, (limit,))

    rows = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return rows