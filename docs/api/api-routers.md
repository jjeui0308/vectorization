# API 라우터별 요청·응답 스키마

이 서비스는 **리랭커 API**만 제공합니다. 성공·오류 본문은 [OpenAI REST API](https://platform.openai.com/docs/api-reference)와 같은 관례를 따릅니다.

- **성공**: 리스트형 엔드포인트는 `id`, `object`, `created`, `model`, `data`, `usage` 패턴(임베딩 API의 `list` 응답과 유사).
- **오류**: 최상위 `error` 객체(`message`, `type`, `param`, `code`).

구현 참고: `app/models/openai_api.py`, `app/core/openai_error_handlers.py`.

---

## 공통: 오류 응답

검증 실패·`HTTPException` 등은 아래 형태로 반환됩니다.

```json
{
  "error": {
    "message": "human-readable 설명",
    "type": "invalid_request_error | server_error | api_error",
    "param": "body.query",
    "code": "model_unavailable | internal_error | null"
  }
}
```

| 필드 | 타입 | 설명 |
|------|------|------|
| `message` | `string` | 오류 설명 |
| `type` | `string` | OpenAI 스타일 분류. 예: `invalid_request_error`, `server_error` |
| `param` | `string \| null` | 문제가 된 파라미터 경로(검증 오류 시) |
| `code` | `string \| null` | 세부 코드. 예: `model_unavailable`, `internal_error` |

**HTTP 상태 코드 예**

| 코드 | 상황 |
|------|------|
| `400` | 요청 본문 검증 실패(필드 누락·타입 오류 등). 과거 `422` 대신 OpenAI 관례에 맞춰 `400`으로 응답 |
| `503` | 리랭커 모델을 사용할 수 없음(캐시/경로 문제 등) |
| `500` | 기타 서버 오류 |

---

## 1. 기본 라우터 (`app/routers/routes.py`)

프리픽스 없음.

### `GET /health`

헬스체크. 응답 모델: `HealthStatusResponse` (`app/models/openai_api.py`).

**요청**

- Body 없음
- Query 없음

**응답** `200 OK` — `application/json`

```json
{
  "object": "status",
  "created": 1735689600,
  "status": "healthy"
}
```

| 필드 | 타입 | 설명 |
|------|------|------|
| `object` | `string` | 항상 `"status"` |
| `created` | `integer` | Unix 시각(초) |
| `status` | `string` | 항상 `"healthy"` |

---

## 2. 리랭커 라우터 (`app/routers/rerank_router.py`)

프리픽스 없음. 엔드포인트: **`POST /rerank`**

Content-Type: **`application/json`**

### `POST /rerank`

쿼리와 문서 목록을 받아 관련도 점수 순으로 정렬합니다.

**요청 본문** — `RerankRequest` (`app/models/rerank.py`)

| 필드 | 타입 | 필수 | 설명 |
|------|------|------|------|
| `query` | `string` | O | 검색/질의 문장 |
| `documents` | `string[]` | O | 후보 문서 목록 |
| `top_k` | `integer \| null` | X | 상위 k개만 반환. 생략 시 전체 정렬 결과 |

**요청 예시**

```json
{
  "query": "회의에서 결정된 다음 액션 아이템이 뭐야?",
  "documents": [
    "오늘 회의에서 팀 빌딩 이벤트를 다음 달로 미루기로 했습니다.",
    "다음 주까지 각자 할 일 목록을 정리해서 공유하기로 했어요."
  ],
  "top_k": 2
}
```

**성공 응답** `200 OK` — `RerankCompletionResponse` (OpenAI `list` + `data` + `usage` 패턴)

```json
{
  "id": "rerank-abc123def456...",
  "object": "list",
  "created": 1735689600,
  "model": "BAAI/bge-reranker-v2-m3",
  "data": [
    {
      "object": "rerank.result",
      "index": 1,
      "relevance_score": 0.87,
      "text": "다음 주까지 각자 할 일 목록을 정리해서 공유하기로 했어요."
    },
    {
      "object": "rerank.result",
      "index": 0,
      "relevance_score": 0.42,
      "text": "오늘 회의에서 팀 빌딩 이벤트를 다음 달로 미루기로 했습니다."
    }
  ],
  "usage": {
    "total_documents": 2
  }
}
```

| 최상위 필드 | 타입 | 설명 |
|-------------|------|------|
| `id` | `string` | 요청 단위 식별자(예: `rerank-` 접두 + hex) |
| `object` | `string` | 항상 `"list"` |
| `created` | `integer` | Unix 시각(초) |
| `model` | `string` | 응답에 표시되는 모델 ID. 기본값은 `BAAI/bge-reranker-v2-m3`. 환경 변수 **`RERANK_API_MODEL`** 로 덮어쓸 수 있음(실제 디스크 경로·`BGE_RERANKER_MODEL_PATH`와는 별개) |
| `data` | `array` | 정렬된 결과 목록 |
| `usage` | `object` | `total_documents`: `data` 길이(반환된 문서 수) |

`data[]` 원소:

| 필드 | 타입 | 설명 |
|------|------|------|
| `object` | `string` | 항상 `"rerank.result"` |
| `index` | `integer` | 원본 요청 `documents` 배열에서의 인덱스(0부터) |
| `relevance_score` | `number` | 리랭커 점수(높을수록 관련성 높음으로 정렬) |
| `text` | `string` | 해당 문서 전문 |

**오류**

- `400`: JSON 스키마·검증 실패(`error.type`: `invalid_request_error` 등)
- `503`: 리랭커 모델 없음(`error.code`: `model_unavailable` 등)
- `500`: 기타 서버 오류(`error.code`: `internal_error` 등)

---

## 요약 표

| 라우터 파일 | 엔드포인트 | 요청 형식 | 성공 응답 스키마 |
|-------------|------------|-----------|------------------|
| `app/routers/routes.py` | `GET /health` | — | `object` + `created` + `status` |
| `app/routers/rerank_router.py` | `POST /rerank` | `application/json` (`RerankRequest`) | OpenAI식 `list` + `data` + `usage` |

모든 오류 응답은 상단 **공통: 오류 응답** 형식을 따릅니다.
