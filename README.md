# 구급상자 — AI 기반 응급처치 지원 시스템

한양여자대학교 빅데이터과 | 2026학년도 캡스톤 디자인 | 3인 팀 프로젝트

## 프로젝트 소개

구급상자는 일상생활에서 발생하는 외상 및 신체 이상 상황에
효과적으로 대응할 수 있도록 응급처치 정보에 대한 접근성을
높이기 위해 개발한 AI 기반 Android 애플리케이션입니다.

외상 이미지 분류와 대화형 내상 문진을 중심으로 주변 병원 검색,
약봉투 분석, 개인 건강 기록 및 복약 알림 기능을 하나의
애플리케이션에서 이용할 수 있도록 구현하였습니다.

## 개발 목적

- 응급 상황에서 필요한 응급처치 정보의 접근성 향상
- AI 이미지 분석 및 대화형 문진 기술의 서비스 적용
- 사용자 중심의 통합 건강 관리 서비스 구현
- 모바일 애플리케이션과 AI 모델 및 서버 시스템 연동

## 담당 역할

### 유채림 | 외상 분석 및 AI 모델 개발

- 외상 이미지 데이터 수집 및 전처리
- 이미지 분류 모델 학습 및 모델별 성능 비교
- 데이터 중복 검사 및 교차검증 기반 성능 평가
- AI 모델 API 연동 및 Android 외상 분석 기능 구현

### 오유진 | 내상 문진 및 AI 챗봇 개발

- 사용자 증상에 따른 단계별 문진 시나리오 구성
- 대화형 AI 챗봇 설계 및 개발
- 사용자 입력에 따른 AI 응답 처리 기능 구현
- 증상별 응급처치 정보 제공 기능 구현

### 김지현 | UI/UX 디자인 및 개발

- 애플리케이션 전체 화면 구성 및 인터페이스 설계
- 사용자 편의성을 고려한 화면 전환 및 이용 흐름 설계
- 주요 기능별 화면 디자인 및 UI 구현
- 색상, 아이콘, 레이아웃 등 디자인 일관성 개선

## 주요 기능

| 기능 | 구현 내용 |
|---|---|
| AI 외상 분석 | 외상 이미지 기반 5가지 상처 유형 분류 및 응급처치 정보 제공 |
| AI 내상 문진 | 사용자 증상에 따른 대화형 문진 및 응급처치 정보 안내 |
| 주변 병원 검색 | 사용자 위치 기반 병원 검색 및 지도 서비스 제공 |
| 약봉투 분석 | 이미지 분석을 통한 의약품 정보 및 복용 관련 정보 제공 |
| 건강 관리 | 개인 건강 정보 및 외상·내상 분석 기록 관리 |
| 건강 캘린더 | 복약 일정 및 병원 방문 일정 관리와 알림 |
| 관리자 웹 | 회원 정보 및 사용자 오류 신고 관리 |
| 건강 뉴스 | 보건복지부 및 식품안전나라 RSS 연동을 통한 건강 소식 수집 및 제공 |
| 건강 카드뉴스 | 건강 관련 정보 및 카드뉴스 제공 |

## 시스템 구성 및 기술 스택

| 구성 | 사용 기술 |
|---|---|
| [Android App](android-app/) | Kotlin, XML, Android Studio, Kakao Maps SDK, FactChat |
| [Admin Web](admin-web/) | React, Vite, JavaScript |
| [Backend](firebase-functions/) | Node.js, Firebase Cloud Functions |
| Database & Authentication | Firebase Firestore, Authentication, Storage |
| [AI Model](ai-model/) | Vision Transformer, PyTorch, timm, Roboflow SDK |
| External API | Roboflow, Gemini, 식품의약품안전처 의약품 API |
| 공공 건강 정보 | RSS Feed, XML Parsing, XmlPullParser |
| 이미지 및 문자 인식 | Glide, Google ML Kit OCR |
| 네트워크 통신 | OkHttp3 |
| 위치 정보 | Kakao Maps SDK, Google Play Services Location |
| 일정 및 알림 | AlarmManager, BroadcastReceiver |

## 시스템 아키텍처

```mermaid
flowchart TD
    A[Android 앱] --> B[Firebase 인증 및 데이터]
    W[관리자 웹] --> B
    A --> C[Firebase Cloud Functions]
    A --> G[FactChat API]
    A --> H[카카오 지도 API]
    C --> D[Roboflow AI]
    C --> E[Gemini AI]
    C --> F[식약처 API]
    D --> I[외상 이미지 분류]
    E --> J[약봉투 분석]
    F --> K[의약품 정보 조회]
    G --> L[AI 내상 문진]
    H --> M[주변 병원 검색]
    A --> R[공공기관 RSS Feed]
    R --> S[건강 뉴스 제공]
```


## AI 모델 개발 및 성능 평가

### 외상 분류 유형

- 찰과상
- 타박상
- 화상
- 베인 상처
- 벌레 물림

### 모델 개발 과정

- 외상 이미지 데이터 수집 및 전처리
- 이미지 중복 검사를 통한 데이터 품질 관리
- RF-DETR 및 Vision Transformer 모델 비교
- ViT 기반 외상 이미지 분류 모델 개발
- 5-Fold Cross Validation 평가 코드 구현
- 혼동행렬 및 주요 분류 성능 지표 분석
- Roboflow API를 통한 Android 애플리케이션 연동

### 모델 성능 비교

203장의 평가 이미지를 활용하여 모델 버전별
이미지 분류 성능을 비교하였습니다.

| 평가 지표 | Roboflow v2 | Roboflow v3 |
|---|---:|---:|
| 평가 이미지 수 | 203 | 203 |
| 정분류 수 | 180 | 183 |
| Accuracy | 88.67% | 90.15% |
| Macro F1-score | 88.43% | 90.24% |

- Accuracy 1.48%p 향상
- Macro F1-score 1.81%p 향상

Accuracy는 전체 평가 이미지 기준으로 산출하였으며,
v3의 추론 요청 실패 1건을 포함합니다.

[모델 평가 결과](ai-model/results/comparison_results_v2_v3/summary.csv)

## 프로젝트 결과 및 의의

- AI 기반 외상 이미지 분류 및 내상 문진 기능 구현
- 데이터 전처리 및 모델 비교를 통한 분류 성능 개선
- Android 애플리케이션과 AI 모델 및 외부 API 연동
- 응급처치 정보와 개인 건강 관리 기능의 통합
- Firebase 기반 사용자 데이터 관리 및 관리자 웹 구현
- AI 기술을 실제 모바일 서비스에 적용하는 개발 경험 확보

## 향후 발전 방향

- 외상 이미지 데이터 확충 및 분류 모델 고도화
- 다양한 촬영 환경에서의 모델 성능 검증
- AI 문진 서비스의 응답 품질 개선
- 사용자 편의성 및 서비스 안정성 향상

## 실행 환경

각 구성 요소의 설치 및 실행 방법은 하위 디렉터리의
README를 참고해 주세요.

서비스 실행을 위해서는 Firebase 프로젝트 및 외부 API
환경 설정이 필요합니다.

## 보안 및 개인정보 보호

서비스 보안 및 개인정보 보호를 위해 민감한 이미지 데이터,
실제 API Key 및 운영 환경 인증 정보는 공개 저장소에서
제외하였습니다.

본 프로젝트는 응급처치 정보 제공을 목적으로 개발된
교육용 애플리케이션이며, 전문 의료진의 진단 및 치료를
대체하지 않습니다.
