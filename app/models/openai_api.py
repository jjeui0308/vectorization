"""OpenAI REST API와 유사한 성공·오류 응답 스키마."""

from __future__ import annotations

import os
import time
import uuid
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field

# 응답에 노출되는 모델 식별자(HF 레포 ID 등). 실제 로드 경로와 별개.
DEFAULT_RERANK_MODEL_ID = "BAAI/bge-reranker-v2-m3"


def displayed_rerank_model_id() -> str:
    return os.environ.get("RERANK_API_MODEL", DEFAULT_RERANK_MODEL_ID)


class OpenAIErrorBody(BaseModel):
    """https://platform.openai.com/docs/api-reference/error-format"""

    message: str
    type: str
    param: Optional[str] = None
    code: Optional[str] = None


class OpenAIErrorResponse(BaseModel):
    error: OpenAIErrorBody


class RerankResultItem(BaseModel):
    """리랭크 결과 한 건 — 임베딩 API의 data 항목과 같은 수준의 메타."""

    object: Literal["rerank.result"] = "rerank.result"
    index: int = Field(..., description="원본 documents 배열 기준 인덱스")
    relevance_score: float
    text: str


class RerankUsage(BaseModel):
    """토큰 대신 문서 수만 기록(리랭크 전용 확장)."""

    total_documents: int


class RerankCompletionResponse(BaseModel):
    """리스트형 응답 — embeddings API의 list + data + usage 패턴."""

    id: str
    object: Literal["list"] = "list"
    created: int = Field(..., description="Unix 시각(초)")
    model: str
    data: list[RerankResultItem]
    usage: RerankUsage


def build_rerank_openai_response(
    results: list[dict[str, Any]], ) -> RerankCompletionResponse:
    """내부 rerank 코어 결과(dict: index, score, document) → OpenAI 스타일."""
    rid = f"rerank-{uuid.uuid4().hex}"
    created = int(time.time())
    model = displayed_rerank_model_id()
    data = [
        RerankResultItem(
            index=int(r["index"]),
            relevance_score=float(r["score"]),
            text=str(r["document"]),
        ) for r in results
    ]
    return RerankCompletionResponse(
        id=rid,
        created=created,
        model=model,
        data=data,
        usage=RerankUsage(total_documents=len(data)),
    )


class HealthStatusResponse(BaseModel):
    """OpenAI 스타일 object 필드를 맞춘 상태 응답."""

    object: Literal["status"] = "status"
    created: int
    status: Literal["healthy"] = "healthy"
