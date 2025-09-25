#!/bin/bash

# 전체 시스템 실행 스크립트

echo "🌟 PDF Contents Extractor 시스템 시작..."

# 기존 포트 8000 프로세스 종료
echo "🧹 기존 서버 프로세스 정리 중..."
pkill -f "uvicorn.*8000" 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
sleep 1

# 백엔드를 백그라운드에서 실행
echo "📡 백엔드 서버 시작 중..."
source venv/bin/activate && uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo "pid=$BACKEND_PID"

# 잠시 대기 (백엔드 시작 시간)
sleep 3

# 프론트엔드 실행
echo "🖥️ Flutter 앱 시작 중..."
cd flutter_app && flutter run -d linux

# 종료 시 백엔드도 함께 종료
echo "🛑 시스템 종료 중..."
kill -9 $BACKEND_PID

echo "🧹 기존 서버 프로세스 정리 중..."
pkill -f "uvicorn.*8000" 2>/dev/null || true
lsof -ti:8000 | xargs kill -9 2>/dev/null || true
