from typing import Optional

from pydantic import BaseModel


class RerankRequest(BaseModel):
    """리랭킹 요청: 쿼리와 문서 목록. top_k는 반환할 상위 개수(기본값: 전부)."""

    query: str
    documents: list[str]
    top_k: Optional[int] = None

    model_config = {
        "json_schema_extra": {
            "examples": [{
                "query":
                "회의에서 결정된 다음 액션 아이템이 뭐야?",
                "documents": [
                    "오늘 회의에서 팀 빌딩 이벤트를 다음 달로 미루기로 했습니다.",
                    "다음 주까지 각자 할 일 목록을 정리해서 공유하기로 했어요.",
                    "점심 메뉴는 이번 주 금요일에 다시 정하기로 했습니다.",
                ],
                "top_k":
                2,
            }]
        }
    }
