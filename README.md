# 구급상자 | AI 기반 응급처치 지원 앱

한양여자대학교 빅데이터과 2026학년도 캡스톤 디자인 프로젝트 · 2인 팀 개발

일상에서 발생하는 상처나 증상에 대해 응급처치 정보를 찾아볼 수 있도록 지원하는 Android 앱입니다. 외상 사진 분석, 내상 문진 챗봇, 주변 병원 검색, 약봉투 분석 및 건강 기록 기능을 하나의 앱으로 통합했습니다.

> 학습 및 시연용 프로젝트입니다. 의료기기나 전문 의료진의 진단·치료를 대체하지 않습니다.

## 담당 역할

- 본인: 외상 이미지 분류 모델 개발 및 외상 분석 기능 구현
- 팀원: 내상 문진 챗봇 기능 개발
- 그 외 기능은 팀 프로젝트 결과물로 소개합니다.

## 주요 기능

| 기능 | 구현 내용 | 관련 소스 |
| --- | --- | --- |
| 외상 분석 | 카메라/사진 선택, 이미지 분석 API 요청, 5종 상처 분류(찰과상·타박상·화상·베인상처·벌레물림), 추가 질문 및 결과 기록 | CameraActivity, AnalysisActivity, ResultActivity |
| 내상 상담 | 대화형 증상 문진 및 AI 응답 | InternalChatActivity |
| 병원 검색 | 위치 기반 병원 검색, 카카오 지도 마커 및 병원 목록 | HospitalActivity |
| 약봉투 분석 | 사진 기반 서버 분석, 의약품 검색·상세정보, 복용 기록 | MedicineActivity, MedicineRecordActivity |
| 건강 캘린더 | 방문·복약 기록, 일정 알림 | HealthCalendarActivity, MedicineAlarmScheduler, VisitReminderScheduler |
| 사용자 관리 | 회원가입, 로그인, 개인 건강정보 및 외상·내상 기록 | MainActivity, SignUpActivity, MyInfoActivity, EditHealthActivity |
| 오류 제보 | 분석 오류 제보 저장 | ErrorReportActivity |
| 건강 정보 | 건강 뉴스·혜택·계절별 건강 정보 | HealthNewsActivity, HealthBenefitsActivity, SeasonalHealthActivity |

## 기술 스택

- Android Studio, Kotlin 2.2.20, XML Layout
- Android Gradle Plugin 8.9.1, Gradle Wrapper 8.11.1
- Android SDK: compile/target 36, min 24
- Firebase Authentication, Cloud Firestore, Cloud Storage
- Firebase Cloud Functions: 외상 및 약봉투 분석, 의약품 조회 API 연동
- Kakao Maps SDK, Kakao Local REST API, Google Play Services Location
- FactChat API, OkHttp, Glide
- Google ML Kit 한국어 텍스트 인식 의존성 포함 (현행 약봉투 분석 흐름은 서버 API 사용)

## 시스템 구성

```mermaid
flowchart TD
    A[Android 앱] --> B[Firebase 인증 및 데이터 저장]
    A --> C[Cloud Functions API]
    A --> D[FactChat API]
    A --> E[카카오 지도 및 검색 API]
    C --> F[외상 및 약봉투 분석 서버]
```

Cloud Functions 및 분석 모델의 서버 내부 구현은 이 저장소에 포함되어 있지 않습니다. 앱 코드에서 확인되는 연동 구조를 표시한 것입니다.

## 프로젝트 구조

```text
.
├── app/
│   ├── src/main/java/com/example/myapplication/  # Kotlin 소스
│   ├── src/main/res/                            # XML UI 및 이미지 리소스
│   ├── src/main/AndroidManifest.xml
│   ├── src/test/ 및 src/androidTest/            # 기존 예제 테스트
│   ├── build.gradle.kts
│   └── proguard-rules.pro
├── gradle/                                      # 버전 카탈로그, Wrapper
├── gradlew / gradlew.bat
├── build.gradle.kts
├── settings.gradle.kts
├── local.properties.example
└── .gitignore
```

## 실행 방법

1. Android Studio에서 저장소 루트( settings.gradle.kts가 있는 폴더)를 엽니다.
2. Android SDK 36을 설치하고 Gradle JDK를 21로 설정합니다. 기존 Gradle Wrapper와 의존성 버전을 사용합니다.
3. 본인의 Firebase 프로젝트에 Android 앱(패키지 ID: `com.example.myapplication`)을 등록하고 이메일/비밀번호 로그인, Firestore, Storage를 구성합니다. 발급된 `google-services.json`을 `app/`에 배치합니다.
4. Android Studio가 생성한 루트 `local.properties`의 SDK 경로를 유지하고 `local.properties.example`의 설정 항목을 추가하여 본인의 키와 서버 주소를 입력합니다.
5. Gradle Sync 후 Android 7.0(API 24) 이상의 테스트 기기에서 실행합니다. 명령줄 빌드는 Windows에서 `gradlew.bat assembleDebug`, macOS/Linux에서 `./gradlew assembleDebug`입니다.

| 설정 항목 | 용도 |
| --- | --- |
| KAKAO_REST_API_KEY | 병원·지역 검색 |
| KAKAO_NATIVE_APP_KEY | 카카오 지도 SDK (패키지명 및 키 해시 등록 필요) |
| FACTCHAT_API_KEY | 내상 챗봇 및 개인 건강정보 관련 AI 호출 |
| FUNCTIONS_BASE_URL | 본인의 HTTPS Cloud Functions 기본 주소 (함수명 제외) |

필요한 Cloud Functions API: `analyzeInjury`, `analyzePrescription`, `searchMedicine`, `getMedicineDetail`. 기존 앱은 Firebase ID 토큰을 Bearer 헤더로 전달합니다. 호환되는 서버 배포가 없으면 해당 기능은 정상 동작하지 않습니다.

## 보안 및 개인정보

- 실제 API 키, 기존 Firebase 설정 파일, 기존 서버 주소, 로컬 SDK 경로는 공개본에서 제외했습니다.
- `local.properties`, `google-services.json` 등을 Git에서 제외합니다.
- 로컬 설정으로 분리해도 Android 리소스에 주입된 API 키는 APK에서 추출될 수 있습니다. 실제 서비스에서는 비밀 키를 서버에서 관리하고, 서버 검증 및 접근 제어·사용량 제한을 적용해야 합니다.
- Firebase 보안 규칙, App Check 및 서버 인증 검증을 별도로 구성해야 합니다. 실제 사용자 건강정보로 공개 시연하지 마세요.
- 기존 키가 이미 외부에 공개되었다면 폐기 또는 교체하고 사용 내역을 확인하세요.

## 제공 범위 및 검증 상태

이 하위 폴더는 제공된 최종 Android 앱 압축파일을 기반으로 공개용으로 정리한 것입니다.

- 관리자 웹, 서버 및 AI 학습 코드는 상위 저장소의 별도 폴더에서 확인할 수 있습니다. 모델 가중치와 데이터셋은 제공하지 않습니다.
- 모델 성능 수치, 혼동행렬, 시연 영상, 화면 캡처는 검증 가능한 자료를 확보한 후 추가할 예정입니다.
- 예제 테스트는 보존했지만, 실제 API 키·서버·Android SDK가 없는 정리 환경에서는 빌드 및 기능 실행 검증을 완료하지 못했습니다.
- 공개 전 공동 개발자의 동의 및 외부 데이터·리소스 사용 권한을 확인하세요.
