# 1. 빌드

docker build -f Dockerfile.dev -t core-ai-svr-dev:latest .

# 2. 빌드 성공 확인

docker images | grep core-ai-svr-dev

# 3. tar로 저장 (폐쇠망 전달용)

docker save core-ai-svr-dev:latest | gzip > core-ai-svr-dev.tar.gz

# 4. 파일 크기 확인

ls -lh core-ai-svr-dev.tar.gz

# 5. # 1. tar 파일 로드

gunzip -c core-ai-svr-dev.tar.gz | docker load

# 6. 로드 확인

docker images | grep core-ai-svr-dev
