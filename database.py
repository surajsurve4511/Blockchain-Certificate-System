"""SQLite helpers: table creation and simple CRUD operations."""
import json
import sqlite3
from pathlib import Path

from blockchain import Block, create_genesis_block

DB_PATH = Path(__file__).with_name("certificates.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create tables and the genesis block if they do not exist."""
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS certificates (
                certificate_id TEXT PRIMARY KEY,
                student_name   TEXT NOT NULL,
                course         TEXT NOT NULL,
                issue_date     TEXT NOT NULL
            )""")
        conn.execute("""
            CREATE TABLE IF NOT EXISTS blocks (
                block_index    INTEGER PRIMARY KEY,
                certificate_id TEXT,
                data           TEXT NOT NULL,
                timestamp      TEXT NOT NULL,
                previous_hash  TEXT NOT NULL,
                hash           TEXT NOT NULL
            )""")
        count = conn.execute("SELECT COUNT(*) FROM blocks").fetchone()[0]
        if count == 0:
            save_block(create_genesis_block(), conn=conn)


def save_block(block, certificate_id=None, conn=None):
    own = conn is None
    conn = conn or get_connection()
    conn.execute(
        "INSERT INTO blocks VALUES (?, ?, ?, ?, ?, ?)",
        (block.index, certificate_id,
         json.dumps(block.data, sort_keys=True),
         block.timestamp, block.previous_hash, block.hash),
    )
    if own:
        conn.commit()
        conn.close()


def _row_to_block(row):
    return Block(row["block_index"], json.loads(row["data"]),
                 row["previous_hash"], row["timestamp"], row["hash"])


def get_all_blocks():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM blocks ORDER BY block_index").fetchall()
    return [_row_to_block(r) for r in rows]


def get_last_block():
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM blocks ORDER BY block_index DESC LIMIT 1").fetchone()
    return _row_to_block(row) if row else None


def get_block_for_certificate(certificate_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM blocks WHERE certificate_id = ?", (certificate_id,)).fetchone()
    return _row_to_block(row) if row else None


def certificate_exists(certificate_id):
    return get_certificate(certificate_id) is not None


def get_certificate(certificate_id):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM certificates WHERE certificate_id = ?", (certificate_id,)).fetchone()
    return dict(row) if row else None


def get_all_certificates():
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM certificates ORDER BY rowid DESC").fetchall()
    return [dict(r) for r in rows]


def add_certificate_and_block(cert, block):
    """Save the certificate and its block together (all or nothing)."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO certificates VALUES (?, ?, ?, ?)",
            (cert["certificate_id"], cert["student_name"], cert["course"], cert["issue_date"]))
        save_block(block, certificate_id=cert["certificate_id"], conn=conn)
