from fastapi import APIRouter, HTTPException, status

from app.core.reranker import rerank as rerank_core
from app.models.openai_api import RerankCompletionResponse, build_rerank_openai_response
from app.models.rerank import RerankRequest
from app.utils.app_logger import LogEventType, logTask

rerank_router = APIRouter(tags=["Rerank"])


@rerank_router.post("/rerank", response_model=RerankCompletionResponse)
async def rerank(body: RerankRequest) -> RerankCompletionResponse:
    """쿼리와 문서 목록을 받아 점수 기준으로 정렬된 결과를 반환합니다."""
    try:
        results = await rerank_core(
            query=body.query,
            documents=body.documents,
            top_k=body.top_k,
        )
        return build_rerank_openai_response(results)
    except FileNotFoundError as e:
        logTask(str(e), LogEventType.TASK_ERROR)
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Reranker model not available.",
        ) from e
    except Exception as e:
        logTask(f"rerank failed: {e}", LogEventType.TASK_FAILURE)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        ) from e
