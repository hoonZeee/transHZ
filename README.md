# Screen Translator (MVP)

PySide6 기반의 화면 영역 번역기 MVP입니다. 지정한 단축키로 화면 일부를 캡처하고 OCR 후 LibreTranslate로 번역한 결과를 오버레이로 보여줍니다.

## 요구사항
- Python 3.11+
- 종속성: PySide6, mss, opencv-python, paddleocr, requests, platformdirs, (옵션) keyboard

## 설치
```bash
poetry install
```

## 실행
```bash
poetry run python -m screen_translator
# 혹은
poetry run screen-translator
```

## 주요 기능
- 트레이 메뉴와 단축키(Ctrl+Shift+T)로 영역 선택 시작
- 드래그로 선택한 영역 캡처 → OCR → LibreTranslate 번역 → 항상 위 오버레이로 표시
- 설정: OCR 언어 리스트, LibreTranslate 엔드포인트, 타겟 언어(기본 ko), 전처리 토글, 단축키 문자열 저장
- 오류 발생 시 친화적인 메시지와 로그 기록

## 한계 / 참고
- 글로벌 단축키는 OS/패키지 제약으로 동작이 제한될 수 있으며, 실패 시 앱 포커스 내 단축키로 대체됩니다.
- PaddleOCR 모델이 설치되지 않았거나 초기화 실패 시 OCR 오류를 표시하고 안내합니다.
- LibreTranslate는 네트워크 연결 및 API 가용성에 따라 실패할 수 있습니다. 재시도 후 실패 시 OCR 결과만 표기합니다.

## 테스트
```bash
poetry run pytest
```

## 패키징
- PyInstaller 스펙 파일 자리잡기: `screen_translator.spec` 참고 후 필요 시 수정

