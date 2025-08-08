#!/usr/bin/env python3
"""
GitHub API를 사용한 자동 레포지토리 생성 및 파일 업로드 스크립트
"""

import os
import sys
import json
import base64
import requests
import subprocess
from pathlib import Path
from datetime import datetime

class GitHubRepoCreator:
    def __init__(self):
        self.api_base = "https://api.github.com"
        self.token = None
        self.username = None
        
    def get_github_token(self):
        """GitHub Personal Access Token을 입력받습니다."""
        print("🔐 GitHub Personal Access Token이 필요합니다.")
        print("📝 토큰을 생성하려면:")
        print("   1. https://github.com/settings/tokens 에 접속")
        print("   2. 'Generate new token (classic)' 클릭")
        print("   3. 'repo' 권한 체크")
        print("   4. 토큰 생성 후 복사")
        print()
        
        token = input("GitHub Personal Access Token을 입력하세요: ").strip()
        if not token:
            print("❌ 토큰이 입력되지 않았습니다.")
            return False
            
        self.token = token
        return True
    
    def get_username(self):
        """GitHub 사용자명을 가져옵니다."""
        headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        try:
            response = requests.get(f"{self.api_base}/user", headers=headers)
            if response.status_code == 200:
                user_data = response.json()
                self.username = user_data['login']
                print(f"✅ GitHub 사용자명: {self.username}")
                return True
            else:
                print(f"❌ 사용자 정보 가져오기 실패: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ 오류: {e}")
            return False
    
    def create_repository(self):
        """GitHub 레포지토리를 생성합니다."""
        headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        repo_data = {
            'name': 'win-use-file-finder',
            'description': 'Windows file/folder process manager with advanced features',
            'private': False,
            'auto_init': False
        }
        
        try:
            response = requests.post(f"{self.api_base}/user/repos", 
                                   headers=headers, 
                                   json=repo_data)
            
            if response.status_code == 201:
                print("✅ GitHub 레포지토리 생성 완료!")
                return True
            elif response.status_code == 422:
                print("⚠️  레포지토리가 이미 존재합니다. 기존 레포지토리를 사용합니다.")
                return True
            else:
                print(f"❌ 레포지토리 생성 실패: {response.status_code}")
                print(f"응답: {response.text}")
                return False
        except Exception as e:
            print(f"❌ 오류: {e}")
            return False
    
    def upload_file(self, file_path, content, message):
        """파일을 GitHub에 업로드합니다."""
        headers = {
            'Authorization': f'token {self.token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
        # 파일 내용을 base64로 인코딩
        content_bytes = content.encode('utf-8')
        content_b64 = base64.b64encode(content_bytes).decode('utf-8')
        
        upload_data = {
            'message': message,
            'content': content_b64
        }
        
        try:
            response = requests.put(
                f"{self.api_base}/repos/{self.username}/win-use-file-finder/contents/{file_path}",
                headers=headers,
                json=upload_data
            )
            
            if response.status_code in [201, 200]:
                print(f"✅ {file_path} 업로드 완료")
                return True
            else:
                print(f"❌ {file_path} 업로드 실패: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ {file_path} 업로드 오류: {e}")
            return False
    
    def upload_all_files(self):
        """모든 프로젝트 파일을 업로드합니다."""
        print("📤 파일들을 GitHub에 업로드합니다...")
        
        files_to_upload = [
            ('advanced_process_finder.py', 'Add advanced process finder with file status checking'),
            ('process_finder.py', 'Add basic process finder'),
            ('requirements.txt', 'Add Python dependencies'),
            ('run.bat', 'Add basic version run script'),
            ('run_advanced.bat', 'Add advanced version run script'),
            ('README.md', 'Add comprehensive project documentation'),
            ('LICENSE', 'Add MIT license'),
            ('.gitignore', 'Add Git ignore file'),
            ('setup_github.md', 'Add GitHub setup guide')
        ]
        
        success_count = 0
        total_count = len(files_to_upload)
        
        for filename, message in files_to_upload:
            file_path = Path(filename)
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    if self.upload_file(filename, content, message):
                        success_count += 1
                except Exception as e:
                    print(f"❌ {filename} 읽기 오류: {e}")
            else:
                print(f"⚠️  {filename} 파일이 존재하지 않습니다.")
        
        print(f"📊 업로드 완료: {success_count}/{total_count} 파일")
        return success_count == total_count
    
    def setup_local_git(self):
        """로컬 Git 설정을 완료합니다."""
        print("🔧 로컬 Git 설정을 완료합니다...")
        
        try:
            # 원격 레포지토리 추가
            subprocess.run(['git', 'remote', 'add', 'origin', 
                          f'https://github.com/{self.username}/win-use-file-finder.git'], 
                         check=True, capture_output=True)
            
            # 브랜치를 main으로 설정
            subprocess.run(['git', 'branch', '-M', 'main'], 
                         check=True, capture_output=True)
            
            # 원격 레포지토리 설정
            subprocess.run(['git', 'remote', 'set-url', 'origin', 
                          f'https://github.com/{self.username}/win-use-file-finder.git'], 
                         check=True, capture_output=True)
            
            print("✅ 로컬 Git 설정 완료")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Git 설정 오류: {e}")
            return False
    
    def run(self):
        """메인 실행 함수"""
        print("🎯 Win Use File Finder GitHub 레포지토리 자동 생성")
        print("=" * 60)
        
        # 현재 디렉토리 확인
        if not Path("advanced_process_finder.py").exists():
            print("❌ 올바른 프로젝트 디렉토리가 아닙니다.")
            print("   win-use-file-finder 디렉토리에서 실행해주세요.")
            return False
        
        # GitHub 토큰 입력
        if not self.get_github_token():
            return False
        
        # 사용자명 가져오기
        if not self.get_username():
            return False
        
        # 레포지토리 생성
        if not self.create_repository():
            return False
        
        # 파일들 업로드
        if not self.upload_all_files():
            print("⚠️  일부 파일 업로드에 실패했습니다.")
        
        # 로컬 Git 설정
        if not self.setup_local_git():
            print("⚠️  로컬 Git 설정에 실패했습니다.")
        
        print()
        print("🎉 GitHub 레포지토리 생성 완료!")
        print(f"🌐 레포지토리 URL: https://github.com/{self.username}/win-use-file-finder")
        print()
        print("📋 다음 단계:")
        print("1. GitHub 레포지토리 페이지에서 파일들이 올바르게 업로드되었는지 확인")
        print("2. README.md 파일이 올바르게 표시되는지 확인")
        print("3. 필요시 다음 명령어로 로컬 변경사항을 푸시:")
        print("   git push -u origin main")
        
        return True

def main():
    """메인 함수"""
    creator = GitHubRepoCreator()
    creator.run()

if __name__ == "__main__":
    main()
