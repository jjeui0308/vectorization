"""리랭커 모델 디렉터리: HF 캐시(HF_HOME/hub) 또는 BGE_RERANKER_MODEL_PATH 오버라이드."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

from huggingface_hub import snapshot_download

BGE_RERANKER_REPO = "BAAI/bge-reranker-v2-m3"


def _hf_token() -> str | None:
    return os.environ.get("HF_TOKEN") or os.environ.get("HUGGING_FACE_HUB_TOKEN")


def _offline_local_only() -> bool:
    return os.environ.get("HF_HUB_OFFLINE", "").lower() in (
        "1",
        "true",
        "yes",
    )


@lru_cache(maxsize=1)
def resolve_reranker_path() -> str:
    override = os.environ.get("BGE_RERANKER_MODEL_PATH")
    if override:
        p = Path(override).expanduser()
        if p.is_dir():
            return str(p.resolve())
    return snapshot_download(
        BGE_RERANKER_REPO,
        token=_hf_token(),
        local_files_only=_offline_local_only(),
    )
