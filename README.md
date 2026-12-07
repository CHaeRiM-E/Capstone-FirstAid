# 구급상자 — AI 기반 응급처치 지원

한양여자대학교 빅데이터과 · 2026학년도 캡스톤 디자인 · 2인 팀 프로젝트

외상 사진 분류와 내상 문진을 통해 응급처치 정보에 접근하도록 돕고, 주변 병원 검색, 약봉투 분석, 건강 기록 및 복약 알림을 통합한 Android 앱입니다. 의료기기 또는 전문 의료진의 진단·치료를 대체하지 않는 학습용 프로젝트입니다.

## 담당 역할
- 본인: 외상 이미지 분류 모델 개발, 데이터 중복 검토 및 성능 평가, 외상 분석 기능 구현
- 팀원: 내상 문진 챗봇 개발
- 기타 기능 및 관리자 웹은 팀 프로젝트 결과물로 소개합니다.

## 구성과 기술
| 구성 | 기술 및 기능 |
|---|---|
| [Android 앱](android-app/) | Kotlin, XML, Firebase Auth/Firestore/Storage, 카카오 지도, FactChat, 복약·방문 알림 |
| [관리자 웹](admin-web/) | React, Vite, Firebase 인증, 회원 및 오류 신고 관리 |
| [Firebase 서버](firebase-functions/) | Node.js, Cloud Functions, Firebase ID 토큰 검증, Roboflow 외상 추론, Gemini 약봉투 분석, 식약처 의약품 조회 |
| [AI 모델](ai-model/) | ViT-Base-Patch16-224, PyTorch, timm, Roboflow SDK, 모델 비교, 중복 검사 및 5-Fold 평가 |

```mermaid
flowchart TD
 A[Android 앱] --> B[Firebase 인증 및 데이터]
 W[관리자 웹] --> B
 A --> C[Cloud Functions]
 C --> D[Roboflow 외상 추론]
 C --> E[Gemini 약봉투 분석]
 C --> F[식약처 의약품 조회]
 A --> G[카카오 지도 및 FactChat]
```

## 모델 개발 및 평가
외상 5종: 찰과상, 타박상, 화상, 베인 상처, 벌레 물림.

- 저장된 ViT 노트북에는 학습, Fold별 모델 저장, 전체 Fold 평가 및 혼동행렬 생성 코드가 포함되어 있습니다.
- 별도의 Python 스크립트에는 이미지 중복 검토, 추론 평가, 모델 버전 비교 및 오분류 수집 로직이 포함됩니다.
- 아래는 보관된 CSV의 실험 결과이며, 이번 통합 과정에서 다시 학습하거나 평가한 수치가 아닙니다.

| 실험 | 평가 이미지 | 정답 | Accuracy | Macro F1 |
|---|---:|---:|---:|---:|
| Roboflow v2 비교 | 203 | 180 | 88.67% | 88.43% |
| Roboflow v3 비교 | 203 | 183 | 90.15% | 90.24% |

출처: [v2/v3 비교 CSV](ai-model/results/comparison_results_v2_v3/summary.csv). v3의 실패 요청 1건을 포함한 전체 이미지 기준 정확도입니다. 초기 200장 평가와 후기 203장 평가는 별도 실험이므로 직접 동일 조건으로 비교하지 않습니다. 교차검증의 최종 수치와 원본 분할 CSV 및 체크포인트는 추가 검증 자료가 필요합니다.

## 실행
각 하위 폴더의 README를 참고하세요. 원래 운영 환경의 API 키 및 서버 주소를 공개하지 않으며, 별도 Firebase 프로젝트와 API 설정 및 데이터 준비가 필요합니다.

## 보관본 및 검증 상태
- Android: 11월 16일 최종 앱 ZIP 기반 공개용 정리본.
- 관리자 웹: 보관된 src.zip과 frontend package.json, package-lock.json, index.html, vite.config.js 조합.
- 서버: 개별 index.js와 Firebase_index_js.zip 속 파일의 바이트가 동일하여 이를 기준으로 정리. vit.zip에 있던 별도 index_backup.js는 내용이 달라 통합하지 않았습니다. 실제 마지막 배포 소스와의 동일성은 확인되지 않았습니다.
- AI: Untitled3.ipynb 및 vit.zip의 원본 Python 13개와 집계 결과를 보존. 노트북 출력 및 메타데이터는 제거했습니다. Fold 설정과 저장명 불일치가 있는 초기 셀은 원본 실험 기록으로 남겨 두었습니다.
- 공개본에 실사용 키, 원래 Firebase 프로젝트 설정, 환자 또는 상처 이미지 데이터셋, 체크포인트 및 개별 이미지 경로가 담긴 결과는 포함하지 않았습니다.
- 소스 정적 검사 및 ZIP 무결성 확인을 수행했습니다. 실제 Android 빌드, 웹 빌드, 서버 배포, GPU 학습은 이 환경에서 완료하지 않았습니다.
- 공개 전 팀원의 동의 및 외부 데이터 사용 권한을 확인하세요.
