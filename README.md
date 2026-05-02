# Core API Server (FastAPI + uv)

이 프로젝트는 FastAPI 기반의 간단한 API 서버로, local / development / production 세 가지 환경을 Docker 및 `uv`로 관리합니다. 모든 환경에서 노출 포트는 **9000**입니다.

## 디렉터리 구조

- `app/`
  - `main.py` : FastAPI 엔트리 포인트
  - `api/routes.py` : 헬스체크 등 기본 라우트
  - `core/config.py` : 환경 설정 로딩 (Pydantic `BaseSettings` 활용)
- `config/`
  - `.env.local`
  - `.env.dev`
  - `.env.prod`
- `pyproject.toml` : `uv` 기반 패키지 관리 설정
- `Dockerfile.local`, `Dockerfile.dev`, `Dockerfile.prod`
- `docker-compose.local.yml`, `docker-compose.dev.yml`, `docker-compose.prod.yml`

## 환경 변수 및 설정

`app/core/config.py`의 `Settings` 클래스는 다음과 같은 값을 사용합니다.

- `APP_NAME` (기본: `Core API`)
- `APP_ENV` (기본: `local`) : `local`, `development`, `production` 중 하나
- `PORT` (기본: `9000`)

기본적으로 `config/.env.local` 파일을 env 파일로 사용하도록 설정되어 있으며, Docker-compose에서 각 환경에 맞는 env 파일을 주입합니다.

### env 파일 예시

- `config/.env.local`
  - `APP_ENV=local`
  - `PORT=9000`
  - `APP_NAME=Core API (local)`
- `config/.env.dev`
  - `APP_ENV=development`
  - `PORT=9000`
  - `APP_NAME=Core API (dev)`
- `config/.env.prod`
  - `APP_ENV=production`
  - `PORT=9000`
  - `APP_NAME=Core API (prod)`

## uv 기반 로컬 실행

### 의존성 설치

로컬 환경에서 개발 시, `uv`를 사용해 의존성을 설치하고 서버를 실행할 수 있습니다.

```bash
# 프로젝트 루트에서
uv sync

# 또는 필요 시
uv pip install fastapi "uvicorn[standard]" pydantic
```

### uvicorn 실행

```bash
uv run uvicorn app.main:app --host 0.0.0.0 --port 9000
```

브라우저에서 다음 주소로 접속해 확인할 수 있습니다.

- `http://localhost:9000/health` : 헬스체크 엔드포인트
- `http://localhost:9000/docs` : Swagger UI
- `http://localhost:9000/redoc` : ReDoc

## Docker / Docker-compose

### Local 환경

```bash
# 빌드 및 실행
docker compose -f docker-compose.local.yml up --build

# 종료
docker compose -f docker-compose.local.yml down
```

- 포트: `localhost:9000`
- 코드 변경을 바로 반영하기 위해 `./app` 및 `./config` 디렉터리를 컨테이너에 바인드 마운트합니다.

### Development 환경

```bash
docker compose -f docker-compose.dev.yml up --build
```

- `Dockerfile.dev`를 사용하여 이미지를 빌드합니다.
- `config/.env.dev` 파일을 사용합니다.

### Production 환경

```bash
docker compose -f docker-compose.prod.yml up --build -d
```

- `Dockerfile.prod` 멀티 스테이지 빌드를 사용합니다.
- `config/.env.prod` 파일을 사용합니다.
- `restart: always`로 설정되어 컨테이너가 자동 재시작됩니다.

## 동작 검증

세 환경 모두 다음 요청이 200 OK를 반환하면 정상 동작으로 볼 수 있습니다.

```bash
curl http://localhost:9000/health
```

응답 예시는 다음과 같습니다.

```json
{"status": "healthy"}
```

루트 엔드포인트 `/`는 현재 환경 정보와 함께 단순한 OK 메시지를 반환합니다.
