import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import psutil
import os
import threading
import time
from typing import List, Dict, Optional


class ProcessFinder:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("윈도우 파일/폴더 프로세스 관리자")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 변수 초기화
        self.selected_path = tk.StringVar()
        self.processes = []
        self.selected_process = None
        
        self.setup_ui()
        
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
        
        # 프로세스 목록 섹션
        self.create_process_section(main_frame)
        
        # 버튼 섹션
        self.create_button_section(main_frame)
        
    def create_path_section(self, parent):
        """경로 선택 섹션을 생성합니다."""
        # 경로 선택 프레임
        path_frame = ttk.LabelFrame(parent, text="파일/폴더 선택", padding="5")
        path_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        path_frame.columnconfigure(1, weight=1)
        
        # 경로 라벨
        ttk.Label(path_frame, text="경로:").grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        # 경로 엔트리
        path_entry = ttk.Entry(path_frame, textvariable=self.selected_path, width=50)
        path_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 5))
        
        # 파일 선택 버튼
        ttk.Button(path_frame, text="파일 선택", 
                  command=self.select_file).grid(row=0, column=2, padx=(0, 5))
        
        # 폴더 선택 버튼
        ttk.Button(path_frame, text="폴더 선택", 
                  command=self.select_folder).grid(row=0, column=3, padx=(0, 5))
        
        # 프로세스 검색 버튼
        ttk.Button(path_frame, text="프로세스 검색", 
                  command=self.search_processes).grid(row=0, column=4)
        
    def create_process_section(self, parent):
        """프로세스 목록 섹션을 생성합니다."""
        # 프로세스 목록 프레임
        process_frame = ttk.LabelFrame(parent, text="사용 중인 프로세스", padding="5")
        process_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        process_frame.columnconfigure(0, weight=1)
        process_frame.rowconfigure(0, weight=1)
        
        # 트리뷰 생성
        columns = ('pid', 'name', 'status', 'cpu_percent', 'memory_mb', 'create_time')
        self.tree = ttk.Treeview(process_frame, columns=columns, show='headings', height=15)
        
        # 컬럼 설정
        self.tree.heading('pid', text='PID')
        self.tree.heading('name', text='프로세스명')
        self.tree.heading('status', text='상태')
        self.tree.heading('cpu_percent', text='CPU (%)')
        self.tree.heading('memory_mb', text='메모리 (MB)')
        self.tree.heading('create_time', text='생성 시간')
        
        # 컬럼 너비 설정
        self.tree.column('pid', width=80)
        self.tree.column('name', width=200)
        self.tree.column('status', width=100)
        self.tree.column('cpu_percent', width=80)
        self.tree.column('memory_mb', width=100)
        self.tree.column('create_time', width=150)
        
        # 스크롤바
        scrollbar = ttk.Scrollbar(process_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # 트리뷰와 스크롤바 배치
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 선택 이벤트 바인딩
        self.tree.bind('<<TreeviewSelect>>', self.on_process_select)
        
    def create_button_section(self, parent):
        """버튼 섹션을 생성합니다."""
        # 버튼 프레임
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # 새로고침 버튼
        ttk.Button(button_frame, text="새로고침", 
                  command=self.refresh_processes).pack(side=tk.LEFT, padx=(0, 5))
        
        # 프로세스 종료 버튼
        self.kill_button = ttk.Button(button_frame, text="프로세스 종료", 
                                     command=self.kill_process, state=tk.DISABLED)
        self.kill_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 강제 종료 버튼
        self.force_kill_button = ttk.Button(button_frame, text="강제 종료", 
                                           command=self.force_kill_process, state=tk.DISABLED)
        self.force_kill_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # 상태 라벨
        self.status_label = ttk.Label(button_frame, text="준비됨")
        self.status_label.pack(side=tk.RIGHT)
        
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
        
    def _search_processes_thread(self, path):
        """백그라운드에서 프로세스를 검색합니다."""
        try:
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
        
        for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 'memory_info', 'create_time']):
            try:
                # 프로세스의 열린 파일들 확인
                open_files = []
                try:
                    open_files = proc.open_files()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                
                # 프로세스의 작업 디렉토리 확인
                cwd = ""
                try:
                    cwd = proc.cwd()
                except (psutil.AccessDenied, psutil.NoSuchProcess):
                    pass
                
                # 경로가 열린 파일이나 작업 디렉토리에 포함되는지 확인
                path_found = False
                for file_info in open_files:
                    if path in file_info.path:
                        path_found = True
                        break
                        
                if not path_found and cwd and path.startswith(cwd):
                    path_found = True
                    
                if path_found:
                    # 메모리 사용량을 MB로 변환
                    memory_mb = round(proc.info['memory_info'].rss / 1024 / 1024, 1) if proc.info['memory_info'] else 0
                    
                    # 생성 시간을 읽기 쉬운 형태로 변환
                    create_time = time.strftime('%Y-%m-%d %H:%M:%S', 
                                              time.localtime(proc.info['create_time']))
                    
                    processes.append({
                        'pid': proc.info['pid'],
                        'name': proc.info['name'],
                        'status': proc.info['status'],
                        'cpu_percent': proc.info['cpu_percent'],
                        'memory_mb': memory_mb,
                        'create_time': create_time,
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
                proc_info['create_time']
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
            else:
                self.selected_process = None
                self.kill_button.config(state=tk.DISABLED)
                self.force_kill_button.config(state=tk.DISABLED)
        else:
            self.selected_process = None
            self.kill_button.config(state=tk.DISABLED)
            self.force_kill_button.config(state=tk.DISABLED)
            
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
            
    def run(self):
        """애플리케이션을 실행합니다."""
        self.root.mainloop()


def main():
    """메인 함수"""
    app = ProcessFinder()
    app.run()


if __name__ == "__main__":
    main()
