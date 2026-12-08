"""Basis data SQLite sesuai ERD: pengguna, encoding_lesi, hasil_klasifikasi."""
import hashlib
import json
import os
import sqlite3
from datetime import datetime

from config import CLASS_CODES, LESION_INFO

DB_PATH = "data/app.db"


def conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with conn() as c:
        c.executescript(
            """
            CREATE TABLE IF NOT EXISTS pengguna (
                id_pengguna INTEGER PRIMARY KEY AUTOINCREMENT,
                username_pengguna TEXT UNIQUE NOT NULL,
                password_pengguna TEXT NOT NULL,
                email_pengguna TEXT UNIQUE NOT NULL
            );
            CREATE TABLE IF NOT EXISTS encoding_lesi (
                id_encoding INTEGER PRIMARY KEY AUTOINCREMENT,
                nama_lesi TEXT NOT NULL,
                kode_lesi TEXT NOT NULL,
                nilai_encoding INTEGER UNIQUE NOT NULL,
                berpotensi_kanker INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS hasil_klasifikasi (
                id_klasifikasi INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pengguna INTEGER NOT NULL REFERENCES pengguna(id_pengguna),
                id_encoding INTEGER NOT NULL REFERENCES encoding_lesi(id_encoding),
                encoding INTEGER NOT NULL,
                probabilitas REAL NOT NULL,
                probabilitas_semua TEXT NOT NULL,
                citra BLOB NOT NULL,
                tanggal_klasifikasi TEXT NOT NULL
            );
            """
        )
        if c.execute("SELECT COUNT(*) FROM encoding_lesi").fetchone()[0] == 0:
            for i, code in enumerate(CLASS_CODES):
                nama, kanker = LESION_INFO[code]
                c.execute(
                    "INSERT INTO encoding_lesi (nama_lesi, kode_lesi, nilai_encoding, berpotensi_kanker) VALUES (?,?,?,?)",
                    (nama, code, i, int(kanker)),
                )


def _hash(pw: str, salt: bytes | None = None) -> str:
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt, 100_000)
    return salt.hex() + "$" + h.hex()


def _verify(pw: str, stored: str) -> bool:
    salt_hex, _ = stored.split("$")
    return _hash(pw, bytes.fromhex(salt_hex)) == stored


def register(username, email, password):
    try:
        with conn() as c:
            c.execute(
                "INSERT INTO pengguna (username_pengguna, password_pengguna, email_pengguna) VALUES (?,?,?)",
                (username.strip(), _hash(password), email.strip().lower()),
            )
        return True, "Akun berhasil dibuat. Silakan login."
    except sqlite3.IntegrityError:
        return False, "Username atau email sudah terdaftar."


def login(identifier, password):
    ident = identifier.strip()
    with conn() as c:
        row = c.execute(
            "SELECT * FROM pengguna WHERE username_pengguna=? OR email_pengguna=?",
            (ident, ident.lower()),
        ).fetchone()
    if row and _verify(password, row["password_pengguna"]):
        return dict(row)
    return None


def simpan_hasil(id_pengguna, encoding, probs, citra_bytes):
    with conn() as c:
        id_enc = c.execute(
            "SELECT id_encoding FROM encoding_lesi WHERE nilai_encoding=?", (encoding,)
        ).fetchone()[0]
        cur = c.execute(
            """INSERT INTO hasil_klasifikasi
            (id_pengguna, id_encoding, encoding, probabilitas, probabilitas_semua, citra, tanggal_klasifikasi)
            VALUES (?,?,?,?,?,?,?)""",
            (
                id_pengguna, id_enc, encoding, float(probs[encoding]),
                json.dumps([float(p) for p in probs]), citra_bytes,
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ),
        )
        return cur.lastrowid


_SELECT = """SELECT h.*, e.nama_lesi, e.kode_lesi, e.berpotensi_kanker
             FROM hasil_klasifikasi h JOIN encoding_lesi e ON h.id_encoding = e.id_encoding"""


def riwayat(id_pengguna):
    with conn() as c:
        return [dict(r) for r in c.execute(
            _SELECT + " WHERE h.id_pengguna=? ORDER BY h.id_klasifikasi DESC", (id_pengguna,)
        )]


def detail(id_klasifikasi, id_pengguna):
    with conn() as c:
        r = c.execute(
            _SELECT + " WHERE h.id_klasifikasi=? AND h.id_pengguna=?", (id_klasifikasi, id_pengguna)
        ).fetchone()
    return dict(r) if r else None
