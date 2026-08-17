import logging
import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional

logger = logging.getLogger("app.storage.vector")

STOPWORDS = {"的", "了", "和", "与", "在", "是", "有", "我", "去", "玩", "看"}


def _tokenize(text: str) -> List[str]:
    """简单中文字符 bigram + 英文小写分词，无需外部模型。"""
    text = (text or "").lower()
    tokens: List[str] = []
    for eng in re.findall(r"[a-z0-9]+", text):
        tokens.append(eng)
    cn = re.sub(r"[^一-龥]", "", text)
    tokens.extend(cn[i : i + 2] for i in range(len(cn) - 1))
    return [t for t in tokens if t and t not in STOPWORDS]


def _vector(text: str) -> Dict[str, float]:
    counter = Counter(_tokenize(text))
    norm = math.sqrt(sum(v * v for v in counter.values())) or 1.0
    return {k: v / norm for k, v in counter.items()}


def _cosine(a: Dict[str, float], b: Dict[str, float]) -> float:
    keys = set(a) & set(b)
    return sum(a[k] * b[k] for k in keys)


class MemoryVectorStore:
    """内存向量兜底：ChromaDB 不可用时的本地语义检索。"""

    def __init__(self) -> None:
        self._docs: List[Dict[str, Any]] = []
        self._vecs: List[Dict[str, float]] = []

    def add(self, items: List[Dict[str, Any]]) -> None:
        for item in items:
            text = f"{item.get('name','')} {item.get('category','')} {item.get('description','')}"
            self._vecs.append(_vector(text))
            self._docs.append(item)

    def search(self, query: str, topk: int = 5) -> List[Dict[str, Any]]:
        qv = _vector(query)
        scored = sorted(
            ((_cosine(qv, v), i) for i, v in enumerate(self._vecs)),
            key=lambda x: x[0],
            reverse=True,
        )[:topk]
        return [self._docs[i] for _, i in scored if _ > 0]


class VectorStore:
    """统一向量存储：优先 ChromaDB，失败降级内存。"""

    def __init__(self, persist_dir: Optional[str] = None) -> None:
        self.persist_dir = persist_dir
        self.backend = "memory"
        self._mem = MemoryVectorStore()
        self._chroma = None
        self._collection = None
        try:
            import chromadb  # type: ignore

            self._chroma = chromadb.PersistentClient(path=persist_dir or "./data/chroma")
            self._collection = self._chroma.get_or_create_collection(name="attractions")
            self.backend = "chromadb"
            logger.info("VectorStore 后端: chromadb")
        except Exception as exc:  # noqa: BLE001
            logger.warning("ChromaDB 不可用，降级内存向量: %s", exc)
            self.backend = "memory"

    def add_attractions(self, city: str, attractions: List[Dict[str, Any]]) -> None:
        try:
            docs = []
            metas = []
            ids = []
            for i, a in enumerate(attractions):
                text = f"{a.get('name','')} {a.get('category','')} {a.get('description','')}"
                docs.append(text)
                metas.append({"name": a.get("name", ""), "city": city})
                ids.append(f"{city}-{i}")
            if self._collection is not None:
                self._collection.upsert(ids=ids, documents=docs, metadatas=metas)
            else:
                self._mem.add(attractions)
        except Exception as exc:  # noqa: BLE001
            logger.error("向量写入失败: %s", exc)

    def search(self, query: str, topk: int = 5) -> List[Dict[str, Any]]:
        try:
            if self._collection is not None:
                res = self._collection.query(query_texts=[query], n_results=topk)
                names = [m.get("name", "") for m in (res.get("metadatas") or [[]])[0]]
                return [{"name": n} for n in names]
            return self._mem.search(query, topk)
        except Exception as exc:  # noqa: BLE001
            logger.error("向量检索失败: %s", exc)
            return self._mem.search(query, topk)