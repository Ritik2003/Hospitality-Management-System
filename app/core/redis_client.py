import json
from typing import Any, Optional

import redis

from app.core.config import settings

_redis_pool = redis.ConnectionPool.from_url(settings.REDIS_URL, decode_responses=True)


def get_redis() -> redis.Redis:
    """Returns a Redis client backed by a shared connection pool."""
    return redis.Redis(connection_pool=_redis_pool)


class CacheService:
    """
    Thin caching layer used by services to avoid hitting Postgres for
    frequently-read, rarely-changed data (e.g. patient list, single patient by id).
    """

    def __init__(self, client: Optional[redis.Redis] = None):
        self.client = client or get_redis()

    def get(self, key: str) -> Optional[Any]:
        raw = self.client.get(key)
        if raw is None:
            return None
        return json.loads(raw)

    def set(self, key: str, value: Any, ttl: int = settings.REDIS_TTL_SECONDS) -> None:
        self.client.set(key, json.dumps(value, default=str), ex=ttl)

    def delete(self, key: str) -> None:
        self.client.delete(key)

    def delete_pattern(self, pattern: str) -> None:
        """Invalidate a group of keys, e.g. all cached pages of the patient list."""
        keys = list(self.client.scan_iter(match=pattern))
        if keys:
            self.client.delete(*keys)
