from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.core.openai_error_handlers import register_openai_exception_handlers
from app.routers.routes import router as api_router
from app.routers.rerank_router import rerank_router
from app.core.reranker import preload_reranker_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    preload_reranker_model()
    yield


app = FastAPI(title="Core AI API", version="0.1.0", lifespan=lifespan)

register_openai_exception_handlers(app)

app.include_router(api_router)
app.include_router(rerank_router)
