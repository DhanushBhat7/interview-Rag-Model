import sqlite3
import hashlib
import json
import time
from pathlib import Path
from contextlib import closing

class Answercache:
    def __init__(self):

        self.db_path = Path(__file__).resolve().parent / "cache.db"

        # Cache expiry: 30 days
        self.ttl = 30 * 24 * 60 * 60

        # Maximum cached answers
        self.max_entries = 10000

        self.create_table()

    def connect(self):

        return sqlite3.connect(
            self.db_path,
            timeout=10
        )

    def create_table(self):

        with closing(self.connect()) as conn:

            conn.execute("PRAGMA journal_mode=WAL")

            conn.execute("""
                CREATE TABLE IF NOT EXISTS answer_cache (
                    cache_key TEXT PRIMARY KEY,
                    answer TEXT,
                    sources TEXT,
                    created_at REAL,
                    last_accessed REAL,
                    hit_count INTEGER DEFAULT 0
                )
            """)

            conn.commit()

    def generate_key(
        self, company, job_role, question, year=None
    ):

        def normalize(text):
            return " ".join(str(text).lower().split())

        data = [
            normalize(company),
            normalize(job_role),
            normalize(question),
            str(year)
        ]

        text = json.dumps(data)

        return hashlib.sha256(
            text.encode("utf-8")
        ).hexdigest()

    def get(self, key):

        with closing(self.connect()) as conn:

            result = conn.execute("""
                SELECT answer, sources
                FROM answer_cache
                WHERE cache_key = ?
                AND created_at > ?
            """, (
                key,
                time.time() - self.ttl
            )).fetchone()

            if result:

                conn.execute("""
                    UPDATE answer_cache
                    SET hit_count = hit_count + 1,
                        last_accessed = ?
                    WHERE cache_key = ?
                """, (time.time(), key))

                conn.commit()

                return result[0], json.loads(result[1])

        return None


    def save(self, key, answer, sources):

        now = time.time()

        with closing(self.connect()) as conn:

            conn.execute("""
                INSERT OR REPLACE INTO answer_cache
                VALUES (?, ?, ?, ?, ?, 0)
            """, (
                key,
                answer,
                json.dumps(sources, default=str),
                now,
                now
            ))

            # Remove expired answers
            conn.execute("""
                DELETE FROM answer_cache
                WHERE created_at < ?
            """, (now - self.ttl,))

            # Keep only the most recently used answers
            conn.execute("""
                DELETE FROM answer_cache
                WHERE cache_key IN (
                    SELECT cache_key
                    FROM answer_cache
                    ORDER BY last_accessed DESC
                    LIMIT -1 OFFSET ?
                )
            """, (self.max_entries,))

            conn.commit()


    def clear(self):

        with closing(self.connect()) as conn:

            conn.execute("DELETE FROM answer_cache")

            conn.commit()

        print("Answer cache cleared successfully.")
