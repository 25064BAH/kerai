"""Mémoire durable (SQLite + recherche plein texte)."""
import os
import re
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

# Hors du dossier du projet : le serveur web ne doit pas pouvoir servir ce fichier.
DB = Path(os.getenv("KERAI_DB") or Path.home() / ".kerai" / "memory.db")
SECRET = re.compile(r"mot de passe|password|api[ _-]?key|cl[ée] api|token|secret|sk-\w{8,}", re.I)
STOP = {"les", "des", "une", "que", "qui", "pour", "avec", "dans", "sur", "est", "comment",
        "veux", "exemple", "moi", "mon", "mes", "the", "and", "code"}


def run(sql, args=()):
    DB.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(DB, timeout=10)) as db, db:
        db.execute("CREATE VIRTUAL TABLE IF NOT EXISTS memories USING fts5("
                   "content, category UNINDEXED, source UNINDEXED, created UNINDEXED,"
                   "tokenize='unicode61 remove_diacritics 2')")
        db.execute("CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY, value TEXT)")
        return db.execute(sql, args).fetchall()


def enabled():
    return run("SELECT value FROM settings WHERE key='enabled'") != [("0",)]


def set_enabled(on):
    run("INSERT OR REPLACE INTO settings VALUES('enabled', ?)", ("1" if on else "0",))


def add(content, category="note", source="Memory Center"):
    content = content.strip()[:500]
    if not content or SECRET.search(content):
        return False
    if not run("SELECT 1 FROM memories WHERE content=?", (content,)):
        run("INSERT INTO memories VALUES(?,?,?,?)",
            (content, category, source, datetime.now().isoformat(timespec="minutes")))
    return True


def listing(limit=100, offset=0):
    rows = run("SELECT rowid,content,category,source,created FROM memories "
               "ORDER BY rowid DESC LIMIT ? OFFSET ?", (limit, offset))
    return [dict(zip(("id", "content", "category", "source", "created"), r)) for r in rows]


def update(memory_id, content):
    if not content.strip() or SECRET.search(content):
        return False
    run("UPDATE memories SET content=? WHERE rowid=?", (content.strip()[:500], memory_id))
    return True


def delete(memory_id):
    run("DELETE FROM memories WHERE rowid=?", (memory_id,))


def search(question, limit=4):
    words = [w for w in dict.fromkeys(re.findall(r"\w{3,}", question.lower())) if w not in STOP]
    if not words:
        return []
    query = " OR ".join(f'"{w}"' for w in words[:12])
    return [r[0] for r in run(
        "SELECT content FROM memories WHERE memories MATCH ? ORDER BY rank LIMIT ?", (query, limit))]
