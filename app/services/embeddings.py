import asyncio

from fastembed import TextEmbedding


class Embedder:
    def __init__(self, model_name: str) -> None:
        self.model = TextEmbedding(model_name)

    async def embed(self, texts: list[str]) -> list[list[float]]:
        return await asyncio.to_thread(lambda: [v.tolist() for v in self.model.embed(texts)])
