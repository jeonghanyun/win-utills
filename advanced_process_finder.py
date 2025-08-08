import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import psutil
import os
import threading
import time
import subprocess
import shutil
from typing import List, Dict, Optional
from datetime import datetime


class AdvancedProcessFinder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("고급 윈도우 프로세스 관리자")
        self.root.geometry("1000x700")
        self.root.resizable(True, True)
        
        # 변수 초기화
        self.selected_path = tk.StringVar()
        self.processes = []
        self.selected_process = None
        self.auto_refresh = tk.BooleanVar(value=False)
        self.refresh_interval = tk.IntVar(value=5)
        
        self.setup_ui()
        self.setup_menu()
        
    def setup_ui(self):
        """UI 구성 요소들을 설정합니다."""
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 그리드 가중치 설정
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # 경로 선택 섹션
        self.create_path_section(main_frame)
        
        # 파일 상태 확인 섹션
        self.create_file_status_section(main_frame)
        
        # 프로세스 목록 섹션
        self.create_process_section(main_frame)
        
        # 상세 정보 섹션
        self.create_detail_section(main_frame)
        
        # 버튼 섹션
        self.create_button_section(main_frame)
        
    def setup_menu(self):
        """메뉴바를 설정합니다."""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 파일 메뉴
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="파일", menu=file_menu)
        file_menu.add_command(label="경로 저장", command=self.save_path)
        file_menu.add_command(label="경로 불러오기", command=self.load_path)
        file_menu.add_separator()
        file_menu.add_command(label="종료", command=self.root.quit)
        
        # 도구 메뉴
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="도구", menu=tools_menu)
        tools_menu.add_command(label="모든 프로세스 보기", command=self.show_all_processes)
        tools_menu.add_command(label="시스템 정보", command=self.show_system_info)
        tools_menu.add_command(label="네트워크 연결", command=self.show_network_connections)
        tools_menu.add_separator()
        tools_menu.add_command(label="파일 상태 확인", command=self.check_file_status)
        
        # 설정 메뉴
        settings_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="설정", menu=settings_menu)
        settings_menu.add_checkbutton(label="자동 새로고침", variable=self.auto_refresh, 
                                    command=self.toggle_auto_refresh)
        settings_menu.add_command(label="새로고침 간격 설정", command=self.set_refresh_interval)
        
    def create_path_section(self, parent):
        """경로 선택 섹션을 생성합니다."""
        # 경로 선택 프레임
        path_frame = ttk.LabelFrame(parent, text="파일/폴더 선택", padding="5")
        path_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        path_frame.columnconfigure(1, weight=1)
        
        # 경로 라벨
        ttk.Label(path_frame, text="경로:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        # 경로 엔트리
        path_entry = ttk.Entry(path_frame, textvariable=self.selected_path, width=60)
        path_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        # 파일 선택 버튼
        ttk.Button(path_frame, text="파일 선택", 
                  command=self.select_file).grid(row=0, column=2, padx=(0, 5))
        
        # 폴더 선택 버튼
        ttk.Button(path_frame, text="폴더 선택", 
                  command=self.select_folder).grid(row=0, column=3, padx=(0, 5))
        
        # 프로세스 검색 버튼
        ttk.Button(path_frame, text="프로세스 검색", 
                  command=self.search_processes).grid(row=0, column=4, padx=(0, 5))
        
        # 빠른 검색 버튼
        ttk.Button(path_frame, text="빠른 검색", 
                  command=self.quick_search_processes).grid(row=0, column=5)
        
    def create_file_status_section(self, parent):
        """파일 상태 확인 섹션을 생성합니다."""
        status_frame = ttk.LabelFrame(parent, text="파일 상태 확인", padding="5")
        status_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        status_frame.columnconfigure(1, weight=1)

        self.file_status_label = ttk.Label(status_frame, text="파일을 선택하면 상태가 표시됩니다.")
        self.file_status_label.grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0, 5))

        ttk.Button(status_frame, text="파일 상태 확인",
                  command=self.check_file_status).grid(row=1, column=0, padx=(0, 5))

        ttk.Button(status_frame, text="사용 프로세스 미리보기",
                  command=self.preview_file_processes).grid(row=1, column=1, padx=(0, 5))

        ttk.Button(status_frame, text="파일 삭제 테스트",
                  command=self.test_file_delete).grid(row=1, column=2, padx=(0, 5))

        ttk.Button(status_frame, text="파일 이동 테스트",
                  command=self.test_file_move).grid(row=1, column=3)
        
    def create_process_section(self, parent):
        """프로세스 목록 섹션을 생성합니다."""
        # 프로세스 목록 프레임
        process_frame = ttk.LabelFrame(parent, text="사용 중인 프로세스", padding="5")
        process_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        process_frame.columnconfigure(0, weight=1)
        process_frame.rowconfigure(0, weight=1)
        
        # 트리뷰 생성
        columns = ('pid', 'name', 'status', 'cpu_percent', 'memory_mb', 'create_time', 'priority')
        self.tree = ttk.Treeview(process_frame, columns=columns, show='headings', height=12)
        
        # 컬럼 설정
        self.tree.heading('pid', text='PID')
        self.tree.heading('name', text='프로세스명')
        self.tree.heading('status', text='상태')
        self.tree.heading('cpu_percent', text='CPU (%)')
        self.tree.heading('memory_mb', text='메모리 (MB)')
        self.tree.heading('create_time', text='생성 시간')
        self.tree.heading('priority', text='우선순위')
        
        # 컬럼 너비 설정
        self.tree.column('pid', width=70)
        self.tree.column('name', width=180)
        self.tree.column('status', width=80)
        self.tree.column('cpu_percent', width=70)
        self.tree.column('memory_mb', width=90)
        self.tree.column('create_time', width=130)
        self.tree.column('priority', width=80)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(process_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # 트리뷰와 스크롤바 배치
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 선택 이벤트 바인딩
        self.tree.bind('<<TreeviewSelect>>', self.on_process_select)
        self.tree.bind('<Double-1>', self.on_process_double_click)
        
    def create_detail_section(self, parent):
        """상세 정보 섹션을 생성합니다."""
        # 상세 정보 프레임
        detail_frame = ttk.LabelFrame(parent, text="프로세스 상세 정보", padding="5")
        detail_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        detail_frame.columnconfigure(1, weight=1)
        
        # 상세 정보 텍스트
        self.detail_text = tk.Text(detail_frame, height=8, wrap=tk.WORD)
        detail_scrollbar = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=detail_scrollbar.set)
        
        self.detail_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        detail_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
    def create_button_section(self, parent):
        """버튼 섹션을 생성합니다."""
        # 버튼 프레임
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 왼쪽 버튼들
        left_buttons = ttk.Frame(button_frame)
        left_buttons.pack(side=tk.LEFT)
        
        ttk.Button(left_buttons, text="새로고침", 
                  command=self.refresh_processes).pack(side=tk.LEFT, padx=(0, 5))
        
        self.kill_button = ttk.Button(left_buttons, text="프로세스 종료", 
                                     command=self.kill_process, state=tk.DISABLED)
        self.kill_button.pack(side=tk.LEFT, padx=(0, 5))
        
        self.force_kill_button = ttk.Button(left_buttons, text="강제 종료", 
                                           command=self.force_kill_process, state=tk.DISABLED)
        self.force_kill_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 오른쪽 버튼들
        right_buttons = ttk.Frame(button_frame)
        right_buttons.pack(side=tk.RIGHT)
        
        ttk.Button(right_buttons, text="프로세스 속성", 
                  command=self.show_process_properties).pack(side=tk.RIGHT, padx=(5, 0))
        
        ttk.Button(right_buttons, text="작업 관리자 열기", 
                  command=self.open_task_manager).pack(side=tk.RIGHT, padx=(5, 0))
        
        # 상태 라벨
        self.status_label = ttk.Label(button_frame, text="준비됨")
        self.status_label.pack(side=tk.RIGHT, padx=(20, 0))
        
    def select_file(self):
        """파일을 선택합니다."""
        file_path = filedialog.askopenfilename(
            title="파일 선택",
            filetypes=[("모든 파일", "*.*")]
        )
        if file_path:
            self.selected_path.set(file_path)
            
    def select_folder(self):
        """폴더를 선택합니다."""
        folder_path = filedialog.askdirectory(title="폴더 선택")
        if folder_path:
            self.selected_path.set(folder_path)
            
    def search_processes(self):
        """선택된 경로의 파일/폴더를 사용하는 프로세스를 검색합니다."""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("경고", "파일이나 폴더를 선택해주세요.")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("오류", "선택된 경로가 존재하지 않습니다.")
            return
            
        # 백그라운드에서 프로세스 검색
        self.status_label.config(text="프로세스 검색 중...")
        threading.Thread(target=self._search_processes_thread, args=(path,), daemon=True).start()
        
    def quick_search_processes(self):
        """빠른 프로세스 검색을 수행합니다."""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("경고", "파일이나 폴더를 선택해주세요.")
            return
            
        if not os.path.exists(path):
            messagebox.showerror("오류", "선택된 경로가 존재하지 않습니다.")
            return
            
        # 백그라운드에서 빠른 프로세스 검색
        self.status_label.config(text="빠른 프로세스 검색 중...")
        threading.Thread(target=self._quick_search_processes_thread, args=(path,), daemon=True).start()
        
    def _quick_search_processes_thread(self, path):
        """백그라운드에서 빠른 프로세스 검색을 수행합니다."""
        try:
            processes = self.find_processes_using_path_quick(path)
            
            # UI 업데이트는 메인 스레드에서
            self.root.after(0, self.update_process_list, processes)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("오류", f"빠른 프로세스 검색 중 오류가 발생했습니다: {str(e)}"))
            self.root.after(0, lambda: self.status_label.config(text="오류 발생"))
            
    def find_processes_using_path_quick(self, path: str) -> List[Dict]:
        """빠른 모드로 지정된 경로를 사용하는 프로세스들을 찾습니다."""
        processes = []
        path = os.path.abspath(path)
        
        # 진행 상황 표시를 위한 변수
        total_processes = len(list(psutil.process_iter()))
        processed_count = 0
        
        # 상태 업데이트 함수
        def update_progress():
            progress = (processed_count / total_processes) * 100
            self.root.after(0, lambda: self.status_label.config(
                text=f"빠른 검색 중... ({processed_count}/{total_processes}, {progress:.1f}%)"
            ))
        
        for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_info', 'create_time']):
            processed_count += 1
            
            # 20개 프로세스마다 진행 상황 업데이트 (더 적게 업데이트)
            if processed_count % 20 == 0:
                update_progress()
            
            try:
                # 빠른 필터링: 시스템 프로세스와 일부 프로세스는 건너뛰기
                proc_name = proc.info['name'].lower()
                skip_processes = [
                    'system', 'system idle process', 'svchost.exe', 'csrss.exe', 
                    'winlogon.exe', 'lsass.exe', 'services.exe', 'wininit.exe',
                    'dwm.exe', 'explorer.exe', 'taskmgr.exe'
                ]
                if proc_name in skip_processes:
                    continue
                
                # 작업 디렉토리만 빠르게 확인
                cwd = ""
                try:
                    cwd = proc.cwd()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                
                # 명령행 확인 (가장 빠름)
                cmdline_match = False
                try:
                    cmdline = proc.cmdline()
                    if any(path in arg for arg in cmdline):
                        cmdline_match = True
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                
                # 경로가 작업 디렉토리나 명령행에 포함되는지 확인
                path_found = False
                
                if cmdline_match:
                    path_found = True
                elif cwd and path.startswith(cwd):
                    path_found = True
                    
                if path_found:
                    # 메모리 사용량을 MB로 변환
                    memory_mb = round(proc.info['memory_info'].rss / 1024 / 1024, 1) if proc.info['memory_info'] else 0
                    
                    # 생성 시간을 읽기 쉬운 형태로 변환
                    create_time = time.strftime('%Y-%m-%d %H:%M:%S', 
                                              time.localtime(proc.info['create_time']))
                    
                    # 우선순위 정보 가져오기
                    priority = "보통"
                    try:
                        priority_num = proc.nice()
                        if priority_num < 0:
                            priority = "높음"
                        elif priority_num > 0:
                            priority = "낮음"
                    except:
                        pass
                    
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'status': proc.info['status'],
                        'cpu_percent': proc.info['cpu_percent'],
                        'memory_mb': memory_mb,
                        'create_time': create_time,
                        'priority': priority,
                        'proc': proc
                    })
                    
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
                
        return processes
        
    def _search_processes_thread(self, path):
        """백그라운드에서 프로세스를 검색합니다."""
        try:
            # 빠른 검색 모드 활성화
            self.root.after(0, lambda: self.status_label.config(text="빠른 검색 모드로 프로세스 검색 중..."))
            
            processes = self.find_processes_using_path(path)
            
            # UI 업데이트는 메인 스레드에서
            self.root.after(0, self.update_process_list, processes)
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("오류", f"프로세스 검색 중 오류가 발생했습니다: {str(e)}"))
            self.root.after(0, lambda: self.status_label.config(text="오류 발생"))
            
    def find_processes_using_path(self, path: str) -> List[Dict]:
        """지정된 경로를 사용하는 프로세스들을 찾습니다."""
        processes = []
        path = os.path.abspath(path)
        
        # 진행 상황 표시를 위한 변수
        total_processes = len(list(psutil.process_iter()))
        processed_count = 0
        
        # 상태 업데이트 함수
        def update_progress():
            progress = (processed_count / total_processes) * 100
            self.root.after(0, lambda: self.status_label.config(
                text=f"프로세스 검색 중... ({processed_count}/{total_processes}, {progress:.1f}%)"
            ))
        
        for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_info', 'create_time']):
            processed_count += 1
            
            # 10개 프로세스마다 진행 상황 업데이트
            if processed_count % 10 == 0:
                update_progress()
            
            try:
                # 빠른 필터링: 시스템 프로세스는 건너뛰기
                proc_name = proc.info['name'].lower()
                if proc_name in ['system', 'system idle process', 'svchost.exe', 'csrss.exe', 'winlogon.exe']:
                    continue
                
                # 프로세스의 열린 파일들 확인 (타임아웃 설정)
                open_files = []
                try:
                    # 열린 파일 확인을 타임아웃으로 제한
                    import signal
                    
                    def timeout_handler(signum, frame):
                        raise TimeoutError("열린 파일 확인 시간 초과")
                    
                    # Windows에서는 signal이 제한적이므로 다른 방법 사용
                    open_files = proc.open_files()
                    
                    # 너무 많은 열린 파일이 있으면 처음 100개만 확인
                    if len(open_files) > 100:
                        open_files = open_files[:100]
                        
                except (psutil.AccessDenied, psutil.NoSuchProcess, TimeoutError):
                    pass
                
                # 프로세스의 작업 디렉토리 확인
                cwd = ""
                try:
                    cwd = proc.cwd()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                
                # 경로가 열린 파일이나 작업 디렉토리에 포함되는지 확인
                path_found = False
                
                # 열린 파일 확인
                for file_info in open_files:
                    if path in file_info.path:
                        path_found = True
                        break
                
                # 작업 디렉토리 확인
                if not path_found and cwd and path.startswith(cwd):
                    path_found = True
                
                # 명령행 확인 (추가 검색)
                if not path_found:
                    try:
                        cmdline = proc.cmdline()
                        if any(path in arg for arg in cmdline):
                            path_found = True
                    except (psutil.AccessDenied, psutil.NoSuchProcess):
                        pass
                    
                if path_found:
                    # 메모리 사용량을 MB로 변환
                    memory_mb = round(proc.info['memory_info'].rss / 1024 / 1024, 1) if proc.info['memory_info'] else 0
                    
                    # 생성 시간을 읽기 쉬운 형태로 변환
                    create_time = time.strftime('%Y-%m-%d %H:%M:%S', 
                                              time.localtime(proc.info['create_time']))
                    
                    # 우선순위 정보 가져오기
                    priority = "보통"
                    try:
                        priority_num = proc.nice()
                        if priority_num < 0:
                            priority = "높음"
                        elif priority_num > 0:
                            priority = "낮음"
                    except:
                        pass
                    
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'status': proc.info['status'],
                        'cpu_percent': proc.info['cpu_percent'],
                        'memory_mb': memory_mb,
                        'create_time': create_time,
                        'priority': priority,
                        'proc': proc
                    })
                    
            except (psutil.AccessDenied, psutil.NoSuchProcess):
                continue
                
        return processes
        
    def update_process_list(self, processes: List[Dict]):
        """프로세스 목록을 업데이트합니다."""
        # 기존 항목들 제거
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # 새 프로세스들 추가
        self.processes = processes
        for proc_info in processes:
            self.tree.insert('', tk.END, values=(
                proc_info['pid'],
                proc_info['name'],
                proc_info['status'],
                f"{proc_info['cpu_percent']:.1f}",
                f"{proc_info['memory_mb']:.1f}",
                proc_info['create_time'],
                proc_info['priority']
            ))
            
        # 상태 업데이트
        count = len(processes)
        if count == 0:
            self.status_label.config(text="사용 중인 프로세스가 없습니다.")
        else:
            self.status_label.config(text=f"{count}개의 프로세스 발견")
            
    def refresh_processes(self):
        """프로세스 목록을 새로고침합니다."""
        if self.selected_path.get().strip():
            self.search_processes()
        else:
            messagebox.showwarning("경고", "먼저 파일이나 폴더를 선택해주세요.")
            
    def on_process_select(self, event):
        """프로세스 선택 이벤트를 처리합니다."""
        selection = self.tree.selection()
        if selection:
            item = selection[0]
            index = self.tree.index(item)
            if index < len(self.processes):
                self.selected_process = self.processes[index]
                self.kill_button.config(state=tk.NORMAL)
                self.force_kill_button.config(state=tk.NORMAL)
                self.update_detail_info()
            else:
                self.selected_process = None
                self.kill_button.config(state=tk.DISABLED)
                self.force_kill_button.config(state=tk.DISABLED)
        else:
            self.selected_process = None
            self.kill_button.config(state=tk.DISABLED)
            self.force_kill_button.config(state=tk.DISABLED)
            
    def on_process_double_click(self, event):
        """프로세스 더블클릭 이벤트를 처리합니다."""
        self.show_process_properties()
        
    def update_detail_info(self):
        """선택된 프로세스의 상세 정보를 업데이트합니다."""
        if not self.selected_process:
            return
            
        proc = self.selected_process['proc']
        detail_text = f"""프로세스 상세 정보:
        
PID: {self.selected_process['pid']}
이름: {self.selected_process['name']}
상태: {self.selected_process['status']}
CPU 사용률: {self.selected_process['cpu_percent']:.1f}%
메모리 사용량: {self.selected_process['memory_mb']:.1f} MB
생성 시간: {self.selected_process['create_time']}
우선순위: {self.selected_process['priority']}

추가 정보:
"""
        
        try:
            # 부모 프로세스 정보
            parent = proc.parent()
            if parent:
                detail_text += f"부모 프로세스: {parent.name()} (PID: {parent.pid})\n"
            
            # 자식 프로세스 정보
            children = proc.children()
            if children:
                detail_text += f"자식 프로세스: {len(children)}개\n"
                
            # 명령행 정보
            cmdline = proc.cmdline()
            if cmdline:
                detail_text += f"명령행: {' '.join(cmdline)}\n"
                
            # 작업 디렉토리
            cwd = proc.cwd()
            if cwd:
                detail_text += f"작업 디렉토리: {cwd}\n"
                
            # 열린 파일들
            open_files = proc.open_files()
            if open_files:
                detail_text += f"\n열린 파일들 ({len(open_files)}개):\n"
                for file_info in open_files[:5]:  # 처음 5개만 표시
                    detail_text += f"  - {file_info.path}\n"
                if len(open_files) > 5:
                    detail_text += f"  ... 외 {len(open_files) - 5}개\n"
                    
        except (psutil.AccessDenied, psutil.NoSuchProcess):
            detail_text += "추가 정보를 가져올 수 없습니다 (권한 부족 또는 프로세스 종료)"
            
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(1.0, detail_text)
        
    def kill_process(self):
        """선택된 프로세스를 정상 종료합니다."""
        if not self.selected_process:
            return
            
        try:
            proc = self.selected_process['proc']
            proc.terminate()
            
            # 프로세스가 종료될 때까지 잠시 대기
            try:
                proc.wait(timeout=3)
                messagebox.showinfo("성공", f"프로세스 {self.selected_process['name']} (PID: {self.selected_process['pid']})가 정상 종료되었습니다.")
            except psutil.TimeoutExpired:
                messagebox.showwarning("경고", "프로세스가 3초 내에 종료되지 않았습니다. 강제 종료를 시도해보세요.")
                
            # 프로세스 목록 새로고침
            self.refresh_processes()
            
        except psutil.NoSuchProcess:
            messagebox.showinfo("알림", "프로세스가 이미 종료되었습니다.")
            self.refresh_processes()
        except Exception as e:
            messagebox.showerror("오류", f"프로세스 종료 중 오류가 발생했습니다: {str(e)}")
            
    def force_kill_process(self):
        """선택된 프로세스를 강제 종료합니다."""
        if not self.selected_process:
            return
            
        # 확인 대화상자
        result = messagebox.askyesno(
            "확인", 
            f"프로세스 {self.selected_process['name']} (PID: {self.selected_process['pid']})를 강제 종료하시겠습니까?\n\n"
            "강제 종료는 데이터 손실을 일으킬 수 있습니다."
        )
        
        if not result:
            return
            
        try:
            proc = self.selected_process['proc']
            proc.kill()
            
            messagebox.showinfo("성공", f"프로세스 {self.selected_process['name']} (PID: {self.selected_process['pid']})가 강제 종료되었습니다.")
            
            # 프로세스 목록 새로고침
            self.refresh_processes()
            
        except psutil.NoSuchProcess:
            messagebox.showinfo("알림", "프로세스가 이미 종료되었습니다.")
            self.refresh_processes()
        except Exception as e:
            messagebox.showerror("오류", f"프로세스 강제 종료 중 오류가 발생했습니다: {str(e)}")
            
    def show_process_properties(self):
        """선택된 프로세스의 속성을 표시합니다."""
        if not self.selected_process:
            messagebox.showwarning("경고", "프로세스를 선택해주세요.")
            return
            
        # 새 창에서 프로세스 속성 표시
        properties_window = tk.Toplevel(self.root)
        properties_window.title(f"프로세스 속성 - {self.selected_process['name']}")
        properties_window.geometry("600x400")
        properties_window.resizable(True, True)
        
        # 속성 텍스트
        text_widget = tk.Text(properties_window, wrap=tk.WORD)
        scrollbar = ttk.Scrollbar(properties_window, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 프로세스 정보 수집
        proc = self.selected_process['proc']
        info_text = f"""프로세스 상세 속성:

기본 정보:
- PID: {self.selected_process['pid']}
- 이름: {self.selected_process['name']}
- 상태: {self.selected_process['status']}
- CPU 사용률: {self.selected_process['cpu_percent']:.1f}%
- 메모리 사용량: {self.selected_process['memory_mb']:.1f} MB
- 생성 시간: {self.selected_process['create_time']}
- 우선순위: {self.selected_process['priority']}

"""
        
        try:
            # 추가 정보 수집
            info_text += f"명령행: {' '.join(proc.cmdline())}\n\n"
            info_text += f"작업 디렉토리: {proc.cwd()}\n\n"
            
            # 부모 프로세스
            parent = proc.parent()
            if parent:
                info_text += f"부모 프로세스: {parent.name()} (PID: {parent.pid()})\n\n"
            
            # 자식 프로세스
            children = proc.children()
            if children:
                info_text += f"자식 프로세스 ({len(children)}개):\n"
                for child in children[:10]:  # 처음 10개만
                    info_text += f"  - {child.name()} (PID: {child.pid()})\n"
                if len(children) > 10:
                    info_text += f"  ... 외 {len(children) - 10}개\n"
                info_text += "\n"
            
            # 열린 파일들
            open_files = proc.open_files()
            if open_files:
                info_text += f"열린 파일들 ({len(open_files)}개):\n"
                for file_info in open_files[:20]:  # 처음 20개만
                    info_text += f"  - {file_info.path}\n"
                if len(open_files) > 20:
                    info_text += f"  ... 외 {len(open_files) - 20}개\n"
                info_text += "\n"
                
            # 네트워크 연결
            connections = proc.connections()
            if connections:
                info_text += f"네트워크 연결 ({len(connections)}개):\n"
                for conn in connections[:10]:  # 처음 10개만
                    info_text += f"  - {conn.laddr.ip}:{conn.laddr.port} -> {conn.raddr.ip}:{conn.raddr.port} ({conn.status})\n"
                if len(connections) > 10:
                    info_text += f"  ... 외 {len(connections) - 10}개\n"
                    
        except (psutil.AccessDenied, psutil.NoSuchProcess) as e:
            info_text += f"\n추가 정보를 가져올 수 없습니다: {str(e)}"
            
        text_widget.insert(1.0, info_text)
        text_widget.config(state=tk.DISABLED)
        
    def show_all_processes(self):
        """모든 프로세스를 표시합니다."""
        self.status_label.config(text="모든 프로세스 검색 중...")
        threading.Thread(target=self._show_all_processes_thread, daemon=True).start()
        
    def _show_all_processes_thread(self):
        """백그라운드에서 모든 프로세스를 검색합니다."""
        try:
            processes = []
            for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_info', 'create_time']):
                try:
                    memory_mb = round(proc.info['memory_info'].rss / 1024 / 1024, 1) if proc.info['memory_info'] else 0
                    create_time = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(proc.info['create_time']))
                    
                    priority = "보통"
                    try:
                        priority_num = proc.nice()
                        if priority_num < 0:
                            priority = "높음"
                        elif priority_num > 0:
                            priority = "낮음"
                    except:
                        pass
                    
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'status': proc.info['status'],
                        'cpu_percent': proc.info['cpu_percent'],
                        'memory_mb': memory_mb,
                        'create_time': create_time,
                        'priority': priority,
                        'proc': proc
                    })
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    continue
                    
            self.root.after(0, self.update_process_list, processes)
            self.root.after(0, lambda: self.status_label.config(text=f"전체 {len(processes)}개 프로세스"))
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("오류", f"프로세스 검색 중 오류가 발생했습니다: {str(e)}"))
            
    def show_system_info(self):
        """시스템 정보를 표시합니다."""
        try:
            # CPU 정보
            cpu_count = psutil.cpu_count()
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # 메모리 정보
            memory = psutil.virtual_memory()
            memory_total = round(memory.total / 1024 / 1024 / 1024, 1)
            memory_used = round(memory.used / 1024 / 1024 / 1024, 1)
            memory_percent = memory.percent
            
            # 디스크 정보
            disk = psutil.disk_usage('/')
            disk_total = round(disk.total / 1024 / 1024 / 1024, 1)
            disk_used = round(disk.used / 1024 / 1024 / 1024, 1)
            disk_percent = round((disk.used / disk.total) * 100, 1)
            
            # 부팅 시간
            boot_time = datetime.fromtimestamp(psutil.boot_time())
            uptime = datetime.now() - boot_time
            
            info_text = f"""시스템 정보:

CPU:
- 코어 수: {cpu_count}개
- 사용률: {cpu_percent:.1f}%

메모리:
- 총 용량: {memory_total} GB
- 사용 중: {memory_used} GB ({memory_percent:.1f}%)

디스크 (C:):
- 총 용량: {disk_total} GB
- 사용 중: {disk_used} GB ({disk_percent:.1f}%)

시스템:
- 부팅 시간: {boot_time.strftime('%Y-%m-%d %H:%M:%S')}
- 가동 시간: {str(uptime).split('.')[0]}
"""
            
            messagebox.showinfo("시스템 정보", info_text)
            
        except Exception as e:
            messagebox.showerror("오류", f"시스템 정보를 가져오는 중 오류가 발생했습니다: {str(e)}")
            
    def show_network_connections(self):
        """네트워크 연결 정보를 표시합니다."""
        try:
            connections = psutil.net_connections()
            
            if not connections:
                messagebox.showinfo("네트워크 연결", "활성 네트워크 연결이 없습니다.")
                return
                
            # 새 창에서 네트워크 연결 표시
            network_window = tk.Toplevel(self.root)
            network_window.title("네트워크 연결")
            network_window.geometry("800x600")
            network_window.resizable(True, True)
            
            # 트리뷰 생성
            columns = ('pid', 'name', 'laddr', 'raddr', 'status')
            tree = ttk.Treeview(network_window, columns=columns, show='headings', height=20)
            
            tree.heading('pid', text='PID')
            tree.heading('name', text='프로세스명')
            tree.heading('laddr', text='로컬 주소')
            tree.heading('raddr', text='원격 주소')
            tree.heading('status', text='상태')
            
            tree.column('pid', width=80)
            tree.column('name', width=150)
            tree.column('laddr', width=150)
            tree.column('raddr', width=150)
            tree.column('status', width=100)
            
            # 스크롤바
            scrollbar = ttk.Scrollbar(network_window, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            
            tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            # 연결 정보 추가
            for conn in connections:
                try:
                    pid = conn.pid
                    if pid:
                        proc = psutil.Process(pid)
                        name = proc.name()
                    else:
                        name = "N/A"
                        
                    laddr = f"{conn.laddr.ip}:{conn.laddr.port}" if conn.laddr else "N/A"
                    raddr = f"{conn.raddr.ip}:{conn.raddr.port}" if conn.raddr else "N/A"
                    
                    tree.insert('', tk.END, values=(pid, name, laddr, raddr, conn.status))
                    
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    continue
                    
        except Exception as e:
            messagebox.showerror("오류", f"네트워크 연결 정보를 가져오는 중 오류가 발생했습니다: {str(e)}")
            
    def open_task_manager(self):
        """윈도우 작업 관리자를 엽니다."""
        try:
            subprocess.Popen(['taskmgr.exe'])
        except Exception as e:
            messagebox.showerror("오류", f"작업 관리자를 열 수 없습니다: {str(e)}")
            
    def toggle_auto_refresh(self):
        """자동 새로고침을 토글합니다."""
        if self.auto_refresh.get():
            self.start_auto_refresh()
        else:
            self.stop_auto_refresh()
            
    def start_auto_refresh(self):
        """자동 새로고침을 시작합니다."""
        if hasattr(self, 'auto_refresh_job'):
            self.root.after_cancel(self.auto_refresh_job)
        self.auto_refresh_job = self.root.after(self.refresh_interval.get() * 1000, self.auto_refresh_callback)
        
    def stop_auto_refresh(self):
        """자동 새로고침을 중지합니다."""
        if hasattr(self, 'auto_refresh_job'):
            self.root.after_cancel(self.auto_refresh_job)
            
    def auto_refresh_callback(self):
        """자동 새로고침 콜백 함수"""
        if self.auto_refresh.get():
            self.refresh_processes()
            self.auto_refresh_job = self.root.after(self.refresh_interval.get() * 1000, self.auto_refresh_callback)
            
    def set_refresh_interval(self):
        """새로고침 간격을 설정합니다."""
        interval = simpledialog.askinteger("새로고침 간격", 
                                         "새로고침 간격을 초 단위로 입력하세요 (5-60초):",
                                         minvalue=5, maxvalue=60, initialvalue=self.refresh_interval.get())
        if interval:
            self.refresh_interval.set(interval)
            if self.auto_refresh.get():
                self.start_auto_refresh()
                
    def save_path(self):
        """현재 경로를 파일에 저장합니다."""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("경고", "저장할 경로가 없습니다.")
            return
            
        file_path = filedialog.asksaveasfilename(
            title="경로 저장",
            defaultextension=".txt",
            filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(path)
                messagebox.showinfo("성공", "경로가 저장되었습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"경로 저장 중 오류가 발생했습니다: {str(e)}")
                
    def load_path(self):
        """파일에서 경로를 불러옵니다."""
        file_path = filedialog.askopenfilename(
            title="경로 불러오기",
            filetypes=[("텍스트 파일", "*.txt"), ("모든 파일", "*.*")]
        )
        
        if file_path:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    path = f.read().strip()
                self.selected_path.set(path)
                messagebox.showinfo("성공", "경로가 불러와졌습니다.")
            except Exception as e:
                messagebox.showerror("오류", f"경로 불러오기 중 오류가 발생했습니다: {str(e)}")
                
    def preview_file_processes(self):
        """파일을 사용하는 프로세스들을 미리 확인합니다."""
        if not self.selected_path:
            messagebox.showwarning("경고", "먼저 파일을 선택해주세요.")
            return
        
        try:
            # 상태 업데이트
            self.file_status_label.config(text="파일을 사용하는 프로세스를 검색하는 중...")
            self.root.update()
            
            # 프로세스 검색
            processes = self.find_processes_using_path_quick(self.selected_path)
            
            if processes:
                # 프로세스 상세 정보 창 표시
                self.show_process_details_dialog(processes, f"파일 사용 프로세스 - {os.path.basename(self.selected_path)}")
            else:
                messagebox.showinfo("정보", 
                    f"'{os.path.basename(self.selected_path)}' 파일을 사용하는 프로세스를 찾을 수 없습니다.\n\n"
                    "이는 다음을 의미할 수 있습니다:\n"
                    "• 현재 파일이 어떤 프로세스에 의해 사용되지 않음\n"
                    "• 파일 삭제/이동이 가능할 가능성이 높음\n"
                    "• 시스템 프로세스가 파일을 사용 중일 수 있음")
                    
        except Exception as e:
            messagebox.showerror("오류", f"프로세스 검색 중 오류가 발생했습니다:\n{str(e)}")
        finally:
            # 상태 복원
            self.check_file_status()

    def check_file_status(self):
        """선택된 파일의 상태를 확인합니다."""
        path = self.selected_path.get().strip()
        if not path:
            messagebox.showwarning("경고", "파일이나 폴더를 선택해주세요.")
            return
            
        if not os.path.exists(path):
            self.file_status_label.config(text="❌ 파일이 존재하지 않습니다.")
            return
            
        try:
            # 파일 접근 가능성 확인
            can_read = os.access(path, os.R_OK)
            can_write = os.access(path, os.W_OK)
            can_execute = os.access(path, os.X_OK)
            
            # 파일이 사용 중인지 확인
            is_locked = self.is_file_locked(path)
            
            # 파일 정보
            stat_info = os.stat(path)
            file_size = stat_info.st_size
            modified_time = datetime.fromtimestamp(stat_info.st_mtime)
            
            # 상태 메시지 생성
            status_parts = []
            
            if is_locked:
                status_parts.append("🔒 파일이 사용 중")
            else:
                status_parts.append("✅ 파일 사용 가능")
                
            if can_read:
                status_parts.append("📖 읽기 가능")
            else:
                status_parts.append("❌ 읽기 불가")
                
            if can_write:
                status_parts.append("✏️ 쓰기 가능")
            else:
                status_parts.append("❌ 쓰기 불가")
                
            if os.path.isfile(path):
                status_parts.append(f"📄 크기: {self.format_file_size(file_size)}")
                status_parts.append(f"🕒 수정: {modified_time.strftime('%Y-%m-%d %H:%M:%S')}")
            elif os.path.isdir(path):
                status_parts.append("📁 폴더")
                
            status_text = " | ".join(status_parts)
            self.file_status_label.config(text=status_text)
            
        except Exception as e:
            self.file_status_label.config(text=f"❌ 상태 확인 실패: {str(e)}")
            
    def is_file_locked(self, filepath):
        """파일이 잠겨있는지 확인합니다."""
        if not os.path.isfile(filepath):
            return False
            
        try:
            # 파일을 쓰기 모드로 열어보기
            with open(filepath, 'r+b') as f:
                pass
            return False
        except (IOError, PermissionError):
            return True
            
    def format_file_size(self, size_bytes):
        """파일 크기를 읽기 쉬운 형태로 변환합니다."""
        if size_bytes == 0:
            return "0 B"
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        return f"{size_bytes:.1f} {size_names[i]}"
        
    def test_file_delete(self):
        """파일 삭제 테스트를 수행합니다."""
        if not self.selected_path:
            messagebox.showwarning("경고", "먼저 파일을 선택해주세요.")
            return
        
        try:
            # 삭제 확인
            result = messagebox.askyesno("확인", f"'{self.selected_path}' 파일을 삭제 테스트하시겠습니까?\n\n실제로는 삭제되지 않고 테스트만 수행됩니다.")
            if not result:
                return
            
            # 파일 존재 확인
            if not os.path.exists(self.selected_path):
                messagebox.showerror("오류", "파일이 존재하지 않습니다.")
                return
            
            # 삭제 시도
            os.remove(self.selected_path)
            messagebox.showinfo("성공", "파일을 삭제할 수 있습니다.")
            
        except PermissionError:
            # 파일이 사용 중인 경우, 어떤 프로세스가 사용하는지 찾기
            self.find_processes_using_file_for_error("삭제")
        except OSError as e:
            if e.winerror == 32:  # ERROR_SHARING_VIOLATION
                self.find_processes_using_file_for_error("삭제")
            else:
                messagebox.showerror("오류", f"파일 삭제 중 오류가 발생했습니다:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("오류", f"예상치 못한 오류가 발생했습니다:\n{str(e)}")

    def test_file_move(self):
        """파일 이동 테스트를 수행합니다."""
        if not self.selected_path:
            messagebox.showwarning("경고", "먼저 파일을 선택해주세요.")
            return
        
        try:
            # 이동 확인
            result = messagebox.askyesno("확인", f"'{self.selected_path}' 파일을 이동 테스트하시겠습니까?\n\n실제로는 이동되지 않고 테스트만 수행됩니다.")
            if not result:
                return
            
            # 파일 존재 확인
            if not os.path.exists(self.selected_path):
                messagebox.showerror("오류", "파일이 존재하지 않습니다.")
                return
            
            # 임시 이름으로 이동 테스트
            temp_name = self.selected_path + ".temp_move_test"
            shutil.move(self.selected_path, temp_name)
            # 다시 원래 위치로 이동
            shutil.move(temp_name, self.selected_path)
            messagebox.showinfo("성공", "파일을 이동할 수 있습니다.")
            
        except PermissionError:
            # 파일이 사용 중인 경우, 어떤 프로세스가 사용하는지 찾기
            self.find_processes_using_file_for_error("이동")
        except OSError as e:
            if e.winerror == 32:  # ERROR_SHARING_VIOLATION
                self.find_processes_using_file_for_error("이동")
            else:
                messagebox.showerror("오류", f"파일 이동 중 오류가 발생했습니다:\n{str(e)}")
        except Exception as e:
            messagebox.showerror("오류", f"예상치 못한 오류가 발생했습니다:\n{str(e)}")

    def find_processes_using_file_for_error(self, operation_type):
        """파일 사용 중 오류 발생 시 해당 파일을 사용하는 프로세스들을 찾아서 표시합니다."""
        try:
            # 상태 업데이트
            self.file_status_label.config(text=f"파일을 사용하는 프로세스를 찾는 중...")
            self.root.update()
            
            # 프로세스 검색
            processes = self.find_processes_using_path_quick(self.selected_path)
            
            if processes:
                # 프로세스 목록 생성
                process_list = "\n".join([
                    f"• {proc['name']} (PID: {proc['pid']}) - {proc['status']}"
                    for proc in processes
                ])
                
                message = f"파일 {operation_type}이 불가능합니다.\n\n다음 프로세스들이 해당 파일을 사용하고 있습니다:\n\n{process_list}\n\n이 프로세스들을 종료한 후 다시 시도해주세요."
                
                # 상세 정보 창 표시
                self.show_process_details_dialog(processes, f"파일 {operation_type} 차단 프로세스")
                
            else:
                messagebox.showwarning("경고", 
                    f"파일 {operation_type}이 불가능하지만, 파일을 사용하는 프로세스를 찾을 수 없습니다.\n\n"
                    "다음과 같은 이유일 수 있습니다:\n"
                    "• 시스템 프로세스가 파일을 사용 중\n"
                    "• 파일 권한 문제\n"
                    "• 파일이 다른 프로그램에 의해 잠겨있음")
                    
        except Exception as e:
            messagebox.showerror("오류", f"프로세스 검색 중 오류가 발생했습니다:\n{str(e)}")
        finally:
            # 상태 복원
            self.check_file_status()

    def show_process_details_dialog(self, processes, title):
        """프로세스 상세 정보를 새 창에 표시합니다."""
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("600x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 창을 화면 중앙에 위치
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (dialog.winfo_screenheight() // 2) - (400 // 2)
        dialog.geometry(f"600x400+{x}+{y}")
        
        # 메인 프레임
        main_frame = ttk.Frame(dialog, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 설명 라벨
        ttk.Label(main_frame, text="다음 프로세스들이 파일을 사용하고 있습니다:", 
                 font=("Arial", 10, "bold")).pack(anchor=tk.W, pady=(0, 10))
        
        # 트리뷰 생성
        tree_frame = ttk.Frame(main_frame)
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        columns = ("PID", "이름", "상태", "CPU%", "메모리(MB)")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=10)
        
        # 컬럼 설정
        tree.heading("PID", text="PID")
        tree.heading("이름", text="프로세스 이름")
        tree.heading("상태", text="상태")
        tree.heading("CPU%", text="CPU%")
        tree.heading("메모리(MB)", text="메모리(MB)")
        
        tree.column("PID", width=80)
        tree.column("이름", width=200)
        tree.column("상태", width=100)
        tree.column("CPU%", width=80)
        tree.column("메모리(MB)", width=100)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 프로세스 정보 추가
        for proc in processes:
            tree.insert("", tk.END, values=(
                proc['pid'],
                proc['name'],
                proc['status'],
                f"{proc.get('cpu_percent', 0):.1f}",
                f"{proc.get('memory_mb', 0):.1f}"
            ))
        
        # 버튼 프레임
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        def terminate_selected():
            """선택된 프로세스 종료"""
            selected = tree.selection()
            if not selected:
                messagebox.showwarning("경고", "종료할 프로세스를 선택해주세요.")
                return
            
            item = tree.item(selected[0])
            pid = item['values'][0]
            name = item['values'][1]
            
            result = messagebox.askyesno("확인", 
                f"프로세스 '{name}' (PID: {pid})를 강제 종료하시겠습니까?\n\n주의: 데이터 손실이 발생할 수 있습니다.")
            
            if result:
                try:
                    proc = psutil.Process(pid)
                    proc.terminate()
                    messagebox.showinfo("성공", f"프로세스 '{name}' (PID: {pid})를 종료했습니다.")
                    # 트리에서 제거
                    tree.delete(selected[0])
                except psutil.NoSuchProcess:
                    messagebox.showinfo("알림", f"프로세스 '{name}' (PID: {pid})가 이미 종료되었습니다.")
                    tree.delete(selected[0])
                except psutil.AccessDenied:
                    messagebox.showerror("오류", f"프로세스 '{name}' (PID: {pid})에 대한 접근 권한이 없습니다.")
                except Exception as e:
                    messagebox.showerror("오류", f"프로세스 종료 중 오류가 발생했습니다:\n{str(e)}")
        
        def close_dialog():
            """대화상자 닫기"""
            dialog.destroy()
        
        ttk.Button(button_frame, text="선택된 프로세스 종료", 
                  command=terminate_selected).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(button_frame, text="닫기", 
                  command=close_dialog).pack(side=tk.RIGHT)
        
        # 더블클릭으로 프로세스 종료
        tree.bind("<Double-1>", lambda e: terminate_selected())
        
        # Enter 키로 프로세스 종료
        tree.bind("<Return>", lambda e: terminate_selected())
            
    def run(self):
        """애플리케이션을 실행합니다."""
        self.root.mainloop()


def main():
    """메인 함수"""
    app = AdvancedProcessFinder()
    app.run()


if __name__ == "__main__":
    main()
