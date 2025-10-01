# CLAUDE.md

이 파일은 이 저장소에서 코드 작업을 할 때 Claude Code (claude.ai/code)에게 가이드를 제공합니다.

## 프로젝트 개요

PDF 목차 추출기 - STM32 데이터시트 처리를 위해 특별히 설계된 PDF 목차 추출 및 페이지 분석 풀스택 애플리케이션입니다. Python FastAPI 백엔드와 상세한 PDF 파싱 기능을 가진 Flutter 프론트엔드로 구성되어 있습니다.

## 핵심 아키텍처

### 백엔드 (Python FastAPI)
- **메인 API**: `backend/main.py` - CORS 미들웨어가 포함된 FastAPI 서버
- **PDF 파서**: `backend/parsers/` 디렉토리에 포함:
  - `contents_analyzer.py` - PDF에서 목차 추출
  - `enhanced_page_parser.py` - 텍스트, 벡터, 이미지 추출을 포함한 상세 페이지 분석
- **주요 기능**: PDF 업로드, 목차 추출, 위치 데이터를 포함한 상세 페이지 콘텐츠 분석

### 프론트엔드 (Flutter)
- **진입점**: `flutter_app/lib/main.dart` - Riverpod 상태 관리가 포함된 MaterialApp
- **핵심 아키텍처**:
  - **Models**: `lib/models/` - 목차 항목 및 페이지 콘텐츠를 위한 데이터 구조
  - **Providers**: `lib/providers/` - 상태 관리를 위한 Riverpod 프로바이더
  - **Services**: `lib/services/api_service.dart` - 백엔드 통신을 위한 HTTP 클라이언트
  - **Screens**: `lib/screens/` - UI 화면들 (홈, 페이지 콘텐츠 표시)
  - **Widgets**: `lib/widgets/` - PDF 콘텐츠 렌더링을 위한 재사용 가능한 UI 컴포넌트

### 주요 데이터 흐름
1. Flutter UI를 통한 PDF 업로드 → FastAPI 백엔드
2. 목차 추출 및 상세 페이지 분석을 위한 PyMuPDF 처리
3. 정확한 렌더링을 위한 위치 데이터가 포함된 구조화된 JSON 응답
4. 정밀한 위치 지정으로 텍스트, 벡터, 이미지를 렌더링하는 Flutter 위젯

## 개발 명령어

### 백엔드 설정 및 실행
```bash
# 가상환경 생성 및 활성화
python -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate   # Windows

# 의존성 설치
pip install -r backend/requirements.txt

# 백엔드 서버 실행
cd backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000
# 또는 프로젝트 루트에서:
source venv/bin/activate && uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

### 프론트엔드 설정 및 실행
```bash
# Flutter 의존성 설치
cd flutter_app && flutter pub get

# Flutter 앱 실행 (Linux 데스크톱)
flutter run -d linux

# 다른 플랫폼에서 실행
flutter run -d chrome     # 웹
flutter run -d windows    # Windows 데스크톱
```

### 전체 시스템 시작
```bash
# 제공된 시작 스크립트 사용
chmod +x start_all.sh
./start_all.sh
```

이 스크립트는 자동으로:
- 포트 8000의 기존 프로세스 종료
- 백그라운드에서 백엔드 시작
- Flutter 프론트엔드 실행
- 종료 시 정리 작업 처리

### 테스팅 및 개발
```bash
# 백엔드 API 테스트
curl http://localhost:8000/health

# Flutter 테스트
cd flutter_app && flutter test

# 백엔드(--reload)와 Flutter 개발 모두에서 핫 리로드가 활성화됨
```

## 중요한 구현 세부사항

### PDF 처리 파이프라인
백엔드는 정교한 파싱 기능을 가진 PyMuPDF를 사용합니다:
- **텍스트 추출**: 첨자/위 첨자 감지 기능이 있는 문자 단위 위치 지정
- **벡터 그래픽**: 스타일링이 포함된 PDF 드로잉 명령어에서 SVG 패스 생성
- **이미지 처리**: PDF 레이아웃에서 정밀한 위치 지정을 통한 Base64 인코딩
- **좌표계**: 정확한 Flutter 렌더링을 위한 PDF 좌표 공간 유지

### 상태 관리 (Flutter)
- **Riverpod**: 의존성 주입 및 상태 관리에 사용
- **프로바이더 구조**: PDF 업로드 상태, 콘텐츠 분석 상태, API 서비스 프로바이더
- **데이터 모델**: API 통신을 위한 JSON 직렬화가 포함된 강타입 모델

### API 아키텍처
- **파일 업로드**: 임시 파일 저장소가 포함된 멀티파트 폼 데이터
- **콘텐츠 분석**: 레이어 콘텐츠(벡터→이미지→텍스트)를 포함한 상세 페이지 파싱
- **응답 형식**: bbox 좌표, 메타데이터, 콘텐츠 데이터가 포함된 구조화된 JSON
- **메모리 관리**: 리소스 관리를 위한 임시 파일 정리 엔드포인트

### Flutter 렌더링 시스템
- **Positioned 위젯**: PDF 좌표를 기반으로 한 절대 위치 지정
- **커스텀 페인터**: SVG 패스 데이터에서 벡터 그래픽 렌더링
- **이미지 렌더링**: 회전 및 크기 조정 지원이 포함된 Base64 이미지 표시
- **텍스트 렌더링**: 첨자, 위 첨자, LaTeX를 지원하는 커스텀 텍스트 위젯

## 주요 의존성

### 백엔드
- `fastapi` - 웹 프레임워크
- `PyMuPDF` - PDF 처리 라이브러리  
- `uvicorn` - ASGI 서버
- `pydantic` - 데이터 검증 및 직렬화

### 프론트엔드
- `flutter_riverpod` - 상태 관리
- `http` - API 클라이언트
- `file_picker` - 파일 선택
- `flutter_svg` - SVG 렌더링
- `flutter_math_fork` - LaTeX 렌더링
- `cached_network_image` - 이미지 캐싱

## 일반적인 개발 패턴

### 새로운 PDF 분석 기능 추가
1. 새로운 추출 로직을 위해 `backend/parsers/`의 파서 확장
2. `backend/main.py`에 해당하는 API 엔드포인트 추가
3. 백엔드(Pydantic)와 프론트엔드(Dart) 모두에서 데이터 모델 업데이트
4. 새로운 콘텐츠 타입 렌더링을 위한 Flutter 위젯 생성 또는 업데이트

### API 통합 패턴
```dart
// ApiService에서
Future<ResponseType> newEndpoint(RequestData data) async {
  final response = await http.post(
    Uri.parse('$baseUrl/new-endpoint'),
    headers: {'Content-Type': 'application/json'},
    body: jsonEncode(data.toJson()),
  );
  
  if (response.statusCode == 200) {
    return ResponseType.fromJson(jsonDecode(response.body));
  } else {
    throw Exception('오류: ${response.statusCode}');
  }
}
```

### 위젯 위치 지정 패턴
```dart
// 정밀한 위치 지정으로 PDF 콘텐츠 렌더링
Positioned(
  left: content.bbox[0],
  top: content.bbox[1], 
  width: content.bbox[2] - content.bbox[0],
  height: content.bbox[3] - content.bbox[1],
  child: ContentWidget(content: content),
)
```

## 파일 구조 참고사항

- `backend/parsers/__init__.py`는 주요 파서 함수들을 임포트하고 익스포트
- `flutter_app/lib/`는 표준 Flutter 프로젝트 구조를 따름
- 임시 파일은 시스템 임시 디렉토리에 저장됨 (백엔드에서 정리 처리)
- `flutter_app/build/`의 빌드 아티팩트는 버전 관리에서 제외되어야 함
- Python 가상환경 `venv/`는 버전 관리에서 제외되어야 함