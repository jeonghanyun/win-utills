# GitHub 레포지토리 설정 가이드

이 문서는 Win Use File Finder 프로젝트를 GitHub에 업로드하는 방법을 안내합니다.

## 🚀 빠른 설정 (권장)

### 1단계: GitHub에서 레포지토리 생성

1. 🌐 [GitHub.com](https://github.com)에 로그인
2. 오른쪽 상단의 **"+"** 버튼 클릭 → **"New repository"** 선택
3. 레포지토리 설정:
   - **Repository name**: `win-use-file-finder`
   - **Description**: `Windows file/folder process manager with advanced features`
   - **Visibility**: **Public** 선택
   - **Initialize this repository with**:
     - ✅ **Add a README file** 체크 해제
     - ✅ **Add .gitignore** 체크 해제  
     - ✅ **Choose a license** 체크 해제
4. **"Create repository"** 클릭

### 2단계: 로컬 레포지토리 연결

GitHub에서 레포지토리를 생성한 후, 다음 명령어들을 실행하세요:

```bash
# 원격 레포지토리 추가 (YOUR_USERNAME을 실제 GitHub 사용자명으로 변경)
git remote add origin https://github.com/YOUR_USERNAME/win-use-file-finder.git

# 메인 브랜치를 main으로 설정
git branch -M main

# GitHub에 푸시
git push -u origin main
```

### 3단계: 확인

- 🌐 GitHub 레포지토리 페이지에서 모든 파일이 업로드되었는지 확인
- 📖 README.md 파일이 올바르게 표시되는지 확인

## 🔧 자동 설정 (고급 사용자)

GitHub CLI가 설치되어 있다면 자동으로 레포지토리를 생성할 수 있습니다:

```bash
# GitHub CLI 설치 (Windows)
winget install GitHub.cli

# GitHub 로그인
gh auth login

# 레포지토리 생성 및 푸시
gh repo create win-use-file-finder --public --description "Windows file/folder process manager with advanced features" --source=. --remote=origin --push
```

## 📁 프로젝트 구조

업로드될 파일들:

```
win-use-file-finder/
├── advanced_process_finder.py    # 고급 버전 (권장)
├── process_finder.py             # 기본 버전
├── requirements.txt              # Python 패키지 의존성
├── run.bat                      # 기본 버전 실행 스크립트
├── run_advanced.bat             # 고급 버전 실행 스크립트
├── create_github_repo.py        # GitHub 레포지토리 생성 스크립트
├── README.md                    # 프로젝트 문서
├── LICENSE                      # MIT 라이선스
├── .gitignore                   # Git 무시 파일 목록
└── setup_github.md              # 이 파일
```

## 🎯 주요 기능

### 기본 기능
- 파일/폴더 선택 및 프로세스 검색
- 프로세스 정보 표시 및 종료
- 실시간 새로고침

### 고급 기능
- 파일 상태 확인 및 잠금 상태 진단
- 파일 삭제/이동 테스트
- 사용 프로세스 미리보기
- 빠른 검색 모드
- 시스템 정보 표시
- 오류 진단 및 해결 방법 제시

## 📞 지원

문제가 발생하거나 도움이 필요하시면:
- GitHub Issues 페이지에 등록
- README.md 파일의 문제 해결 섹션 참조

## 📄 라이선스

이 프로젝트는 MIT 라이선스 하에 배포됩니다.
