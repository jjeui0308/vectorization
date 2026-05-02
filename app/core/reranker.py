import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from typing import List

from app.core.hf_model_paths import resolve_reranker_path
from app.utils.app_logger import LogEventType, logTask

_reranker = None
_executor: ThreadPoolExecutor | None = None


def _get_reranker_executor() -> ThreadPoolExecutor:
    global _executor
    if _executor is None:
        _executor = ThreadPoolExecutor(max_workers=1)
    return _executor


def _load_reranker():
    global _reranker
    if _reranker is not None:
        return _reranker
    try:
        from FlagEmbedding import FlagReranker
    except ImportError as e:
        logTask(f"FlagEmbedding FlagReranker import failed: {e}",
                LogEventType.TASK_ERROR)
        raise
    model_path = resolve_reranker_path()
    if not os.path.isdir(model_path):
        raise FileNotFoundError(
            f"BGE reranker model path not found: {model_path}")
    # CUDA index out of bounds 방지: CPU 사용 또는 fp16 비활성화 (env에서 선택)
    use_fp16 = os.environ.get("BGE_RERANKER_USE_FP16", "true").lower() in (
        "1",
        "true",
        "yes",
    )
    _reranker = FlagReranker(model_path, use_fp16=use_fp16)
    return _reranker


def _normalize_scores_to_list(scores, expected_len: int) -> List[float]:
    """compute_score 반환값을 len(expected_len)인 float 리스트로 정규화."""
    if isinstance(scores, (int, float)):
        return [float(scores)] if expected_len >= 1 else []
    flat: List[float] = []
    for x in scores:
        if isinstance(x, (list, tuple)):
            flat.append(float(x[0]) if x else 0.0)
        else:
            flat.append(float(x))
    return flat[:expected_len]


# 한 번에 compute_score에 넣을 최대 쌍 수 (CUDA index 오류 방지)
RERANK_BATCH_SIZE = int(os.environ.get("BGE_RERANKER_BATCH_SIZE", "64"))


def _rerank_sync(query: str, documents: List[str],
                 top_k: int | None) -> List[dict]:
    model = _load_reranker()
    if not documents:
        return []
    if not (query or query.strip()):
        return [{
            "index": i,
            "score": 0.0,
            "document": doc
        } for i, doc in enumerate(documents)]
    # 대량 문서는 배치로 나누어 처리 (CUDA index out of bounds 완화)
    score_list: List[float] = []
    for start in range(0, len(documents), RERANK_BATCH_SIZE):
        batch_docs = documents[start:start + RERANK_BATCH_SIZE]
        pairs = [[query, doc] for doc in batch_docs]
        scores = model.compute_score(pairs)
        batch_scores = _normalize_scores_to_list(scores, len(batch_docs))
        score_list.extend(batch_scores)
    score_list = score_list[:len(documents)]
    # scores와 documents 길이 맞춤 (모델이 다른 개수 반환할 수 있음)
    n = min(len(score_list), len(documents))
    indexed = [{
        "index": i,
        "score": score_list[i],
        "document": documents[i]
    } for i in range(n)]
    indexed.sort(key=lambda x: x["score"], reverse=True)
    if top_k is not None:
        indexed = indexed[:top_k]
    return indexed


def preload_reranker_model():
    """앱 시작 시 호출하여 첫 요청 지연을 줄입니다."""
    _load_reranker()


async def rerank(
    query: str,
    documents: List[str],
    top_k: int | None = None,
) -> List[dict]:
    """BGE-reranker-v2-m3 기반 리랭킹. query-document 쌍 점수 계산 후 정렬."""
    loop = asyncio.get_event_loop()
    executor = _get_reranker_executor()
    return await loop.run_in_executor(
        executor,
        _rerank_sync,
        query,
        documents,
        top_k,
    )
