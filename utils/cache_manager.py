"""Cache manager using SQLite for storing API responses"""
import sqlite3
import json
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Any, Dict
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class CacheManager:
    """SQLite-based cache manager for API responses"""

    def __init__(self, db_path: str = "cache/search_intelligence.db", ttl_hours: int = 24):
        self.db_path = db_path
        self.ttl_hours = ttl_hours
        self._init_db()

    def _init_db(self):
        """Initialize SQLite database with cache table"""
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cache (
                key TEXT PRIMARY KEY,
                source TEXT NOT NULL,
                data TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                hit_count INTEGER DEFAULT 0
            )
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_source ON cache(source)
        """)

        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_expires ON cache(expires_at)
        """)

        conn.commit()
        conn.close()

    def _generate_key(self, source: str, params: Dict) -> str:
        """Generate cache key from source and parameters"""
        # Sort params for consistent hashing
        param_str = json.dumps(params, sort_keys=True)
        hash_input = f"{source}:{param_str}"
        return hashlib.sha256(hash_input.encode()).hexdigest()

    def get(self, source: str, params: Dict) -> Optional[Any]:
        """Retrieve cached data if available and not expired"""
        key = self._generate_key(source, params)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT data, expires_at, hit_count
            FROM cache
            WHERE key = ? AND expires_at > ?
        """, (key, datetime.now()))

        row = cursor.fetchone()

        if row:
            data_json, expires_at, hit_count = row

            # Update hit count
            cursor.execute("""
                UPDATE cache
                SET hit_count = hit_count + 1
                WHERE key = ?
            """, (key,))
            conn.commit()

            logger.debug(f"Cache HIT for {source} (hits: {hit_count + 1})")
            conn.close()
            return json.loads(data_json)

        logger.debug(f"Cache MISS for {source}")
        conn.close()
        return None

    def set(self, source: str, params: Dict, data: Any):
        """Store data in cache"""
        key = self._generate_key(source, params)
        created_at = datetime.now()
        expires_at = created_at + timedelta(hours=self.ttl_hours)

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            INSERT OR REPLACE INTO cache (key, source, data, created_at, expires_at, hit_count)
            VALUES (?, ?, ?, ?, ?, 0)
        """, (key, source, json.dumps(data), created_at, expires_at))

        conn.commit()
        conn.close()
        logger.debug(f"Cached data for {source} (expires: {expires_at})")

    def clear_expired(self):
        """Remove expired cache entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            DELETE FROM cache WHERE expires_at < ?
        """, (datetime.now(),))

        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        if deleted > 0:
            logger.info(f"Cleared {deleted} expired cache entries")

    def clear_source(self, source: str):
        """Clear all cache entries for a specific source"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM cache WHERE source = ?", (source,))
        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        logger.info(f"Cleared {deleted} cache entries for {source}")

    def clear_all(self):
        """Clear all cache entries"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("DELETE FROM cache")
        deleted = cursor.rowcount
        conn.commit()
        conn.close()

        logger.info(f"Cleared all {deleted} cache entries")

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT
                COUNT(*) as total_entries,
                SUM(CASE WHEN expires_at > ? THEN 1 ELSE 0 END) as active_entries,
                SUM(hit_count) as total_hits,
                COUNT(DISTINCT source) as sources_count
            FROM cache
        """, (datetime.now(),))

        row = cursor.fetchone()

        stats = {
            'total_entries': row[0] or 0,
            'active_entries': row[1] or 0,
            'expired_entries': (row[0] or 0) - (row[1] or 0),
            'total_hits': row[2] or 0,
            'sources_count': row[3] or 0
        }

        # Get per-source stats
        cursor.execute("""
            SELECT source, COUNT(*) as count, SUM(hit_count) as hits
            FROM cache
            WHERE expires_at > ?
            GROUP BY source
        """, (datetime.now(),))

        stats['by_source'] = {}
        for row in cursor.fetchall():
            source, count, hits = row
            stats['by_source'][source] = {
                'entries': count,
                'hits': hits or 0
            }

        conn.close()
        return stats
