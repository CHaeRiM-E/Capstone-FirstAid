# Firebase Cloud Functions
보관된 index.js의 4개 HTTP 함수: analyzeInjury, analyzePrescription, searchMedicine, getMedicineDetail.

functions/package.json은 보관된 서버 의존성 파일을 찾지 못해 실제 require 목록에 맞춰 새로 작성한 실행용 예제입니다. 원래 배포 버전이나 검증된 lockfile은 아닙니다.

functions 디렉터리에서 npm install을 실행하고 본인의 Firebase 프로젝트를 구성하세요. .env.example의 ROBOFLOW_WORKFLOW_URL을 실제 워크플로 URL로 설정하고 Firebase Secret Manager에 MFDS_API_KEY, ROBOFLOW_API_KEY, GEMINI_API_KEY를 등록합니다. 배포 전 인증·권한·개인정보 및 로깅 정책을 자체 검증해야 합니다. 기존 배포 서버를 수정하거나 호출하지 않았습니다.
