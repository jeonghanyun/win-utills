#!/usr/bin/env python3
"""
GitHub 레포지토리 자동 생성 스크립트
"""

import os
import sys
import subprocess
import json
import requests
from pathlib import Path

def run_command(command, cwd=None):
    """명령어를 실행하고 결과를 반환합니다."""
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, cwd=cwd)
        return result.returncode == 0, result.stdout.strip(), result.stderr.strip()
    except Exception as e:
        return False, "", str(e)

def setup_git_config():
    """Git 설정을 초기화합니다."""
    print("🔧 Git 설정을 초기화합니다...")
    
    # Git 사용자명 설정
    success, stdout, stderr = run_command('git config --global user.name "Win Use File Finder"')
    if not success:
        print(f"❌ Git 사용자명 설정 실패: {stderr}")
        return False
    
    # Git 이메일 설정
    success, stdout, stderr = run_command('git config --global user.email "win-use-file-finder@example.com"')
    if not success:
        print(f"❌ Git 이메일 설정 실패: {stderr}")
        return False
    
    print("✅ Git 설정 완료")
    return True

def create_github_repo_with_gh():
    """GitHub CLI를 사용해서 레포지토리를 생성합니다."""
    print("🚀 GitHub CLI를 사용해서 레포지토리를 생성합니다...")
    
    # GitHub CLI 설치 확인
    success, stdout, stderr = run_command('gh --version')
    if not success:
        print("❌ GitHub CLI가 설치되어 있지 않습니다.")
        print("📥 GitHub CLI를 설치하려면 다음 명령어를 실행하세요:")
        print("   winget install GitHub.cli")
        print("   또는 https://cli.github.com/ 에서 다운로드")
        return False
    
    # GitHub 로그인 확인
    success, stdout, stderr = run_command('gh auth status')
    if not success:
        print("❌ GitHub에 로그인되어 있지 않습니다.")
        print("🔐 GitHub에 로그인하려면 다음 명령어를 실행하세요:")
        print("   gh auth login")
        return False
    
    # 레포지토리 생성
    repo_name = "win-use-file-finder"
    description = "Windows file/folder process manager with advanced features"
    
    success, stdout, stderr = run_command(f'gh repo create {repo_name} --public --description "{description}" --source=. --remote=origin --push')
    
    if success:
        print("✅ GitHub 레포지토리 생성 완료!")
        print(f"🌐 레포지토리 URL: https://github.com/{stdout.split('/')[-2]}/{repo_name}")
        return True
    else:
        print(f"❌ GitHub 레포지토리 생성 실패: {stderr}")
        return False

def create_github_repo_manual():
    """수동으로 GitHub 레포지토리를 생성하는 안내를 제공합니다."""
    print("📋 GitHub 레포지토리를 수동으로 생성하는 방법:")
    print()
    print("1. 🌐 https://github.com/new 에 접속")
    print("2. 📝 Repository name: win-use-file-finder")
    print("3. 📄 Description: Windows file/folder process manager with advanced features")
    print("4. 🌍 Public 선택")
    print("5. ✅ 'Add a README file' 체크 해제")
    print("6. ✅ 'Add .gitignore' 체크 해제")
    print("7. ✅ 'Choose a license' 체크 해제")
    print("8. 🚀 'Create repository' 클릭")
    print()
    print("레포지토리 생성 후 다음 명령어를 실행하세요:")
    print()
    print("git remote add origin https://github.com/YOUR_USERNAME/win-use-file-finder.git")
    print("git branch -M main")
    print("git push -u origin main")
    print()
    print("YOUR_USERNAME을 실제 GitHub 사용자명으로 변경하세요.")

def main():
    """메인 함수"""
    print("🎯 Win Use File Finder GitHub 레포지토리 생성 도구")
    print("=" * 50)
    
    # 현재 디렉토리 확인
    current_dir = Path.cwd()
    if not (current_dir / "advanced_process_finder.py").exists():
        print("❌ 올바른 프로젝트 디렉토리가 아닙니다.")
        print("   win-use-file-finder 디렉토리에서 실행해주세요.")
        return
    
    # Git 설정
    if not setup_git_config():
        return
    
    # GitHub CLI로 레포지토리 생성 시도
    if create_github_repo_with_gh():
        print()
        print("🎉 성공적으로 GitHub 레포지토리가 생성되었습니다!")
        print("📖 README.md 파일을 확인하여 사용법을 알아보세요.")
    else:
        print()
        print("🔧 GitHub CLI를 사용할 수 없어 수동 방법을 안내합니다.")
        create_github_repo_manual()

if __name__ == "__main__":
    main()
