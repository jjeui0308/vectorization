"""로컬에서 한 번 실행해 HF 캐시(~/.cache/huggingface)에 리랭커 모델을 받을 때 사용."""

from huggingface_hub import snapshot_download

from app.core.hf_model_paths import BGE_RERANKER_REPO

if __name__ == "__main__":
    snapshot_download(BGE_RERANKER_REPO)
