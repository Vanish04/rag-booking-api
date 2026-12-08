import json

from redis.asyncio import Redis

from app.services.booking import BookingDraft

TTL = 60 * 60 * 24


class ChatMemory:
    def __init__(self, redis: Redis) -> None:
        self.redis = redis

    async def history(self, sid: str) -> list[dict[str, str]]:
        return [json.loads(m) for m in await self.redis.lrange(f"chat:{sid}", 0, -1)]

    async def append(self, sid: str, user: str, assistant: str) -> None:
        key = f"chat:{sid}"
        turns = [{"role": "user", "content": user}, {"role": "assistant", "content": assistant}]
        await self.redis.rpush(key, *map(json.dumps, turns))
        await self.redis.ltrim(key, -12, -1)
        await self.redis.expire(key, TTL)

    async def draft(self, sid: str) -> BookingDraft | None:
        raw = await self.redis.get(f"booking:{sid}")
        return BookingDraft.model_validate_json(raw) if raw else None

    async def save_draft(self, sid: str, draft: BookingDraft | None) -> None:
        if draft is None:
            await self.redis.delete(f"booking:{sid}")
        else:
            await self.redis.set(f"booking:{sid}", draft.model_dump_json(), ex=TTL)
