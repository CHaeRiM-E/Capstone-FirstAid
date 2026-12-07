# 관리자 웹
React/Vite 기반 보관 소스입니다. 회원 관리 및 오류 신고 관리 화면이 포함됩니다.

1. npm ci
2. .env.example을 .env.local로 복사하고 본인의 Firebase Web 앱 설정으로 채웁니다.
3. npm run dev (개발 서버), npm run build (빌드)

관리자는 Firestore의 admins/{uid} 문서에서 role이 admin인 사용자를 확인합니다. 클라이언트 확인만으로 보안이 확보되지 않으므로 실제 Firebase 보안 규칙에서 관리자 권한을 강제해야 합니다. 기존 프로젝트의 보안 규칙과 테스트 계정은 제공되지 않았습니다.
