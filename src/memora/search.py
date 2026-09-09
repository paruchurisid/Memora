"""Local sentence embeddings with a bounded content-addressed cache."""

import hashlib
import threading
from collections import OrderedDict
from pathlib import Path

from .auth import MemoryError


class SemanticSearch:
    model_name = "BAAI/bge-small-en-v1.5"

    def __init__(self, directory):
        self.directory = Path(directory)
        self.model = None
        self.cache = OrderedDict()
        self.lock = threading.RLock()

    def _model(self):
        if self.model is None:
            try:
                from fastembed import TextEmbedding

                self.model = TextEmbedding(
                    model_name=self.model_name, cache_dir=str(self.directory), threads=2
                )
            except Exception as exc:
                raise MemoryError(
                    "Semantic model unavailable; run memora prepare-search", 503
                ) from exc
        return self.model

    def scores(self, query, texts):
        if not texts:
            return []
        import numpy as np

        with self.lock:
            model = self._model()
            keys = [hashlib.sha256(text.encode()).hexdigest() for text in texts]
            missing = {
                key: text for key, text in zip(keys, texts, strict=True) if key not in self.cache
            }
            if missing:
                for key, vector in zip(missing, model.embed(list(missing.values())), strict=True):
                    self.cache[key] = vector
            query_vector = next(model.query_embed(query))
            scores = [
                float(
                    np.dot(query_vector, self.cache[key])
                    / (np.linalg.norm(query_vector) * np.linalg.norm(self.cache[key]) + 1e-9)
                )
                for key in keys
            ]
            while len(self.cache) > 5000:
                self.cache.popitem(last=False)
            return scores
