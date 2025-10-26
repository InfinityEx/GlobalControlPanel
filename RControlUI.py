import keyboard
import tkinter as tk
from tkinter import ttk
import psutil
import os
import threading
from collections import defaultdict
import json

class App:

    def __init__(self, root):
        self.root = root
        self.labels = {}  # 存储Label引用
        self.key_states = defaultdict(bool)
        self.combination_pressed = False
        self.scan_code_mapping = {
            2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6, 8: 7, 9: 8
        }
        
        # 初始化UI
        self.init_ui()
        
        # 启动键盘监听线程
        self.keyboard_thread = threading.Thread(target=self.setup_hotkeys, daemon=True)
        self.keyboard_thread.start()
        
        # 启动状态更新
        self.update_status()
        # 创建状态栏
        self.create_status_bar()

    def create_status_bar(self):
            """创建状态栏，使用grid布局"""
            self.status_frame = tk.Frame(self.root, relief=tk.SUNKEN, bd=1)
            self.status_frame.grid(row=8, column=0, columnspan=2, sticky="ew")
            
            # 配置状态栏的列权重
            self.status_frame.grid_columnconfigure(0, weight=1)
            self.status_frame.grid_columnconfigure(1, weight=1)

            # 作者信息
            author_label = tk.Label(
                self.status_frame,
                text=f"版本: {version}   |   AI辅助&重构: CodeGeeX",
                #bd=1,
                #relief=tk.SUNKEN,
                anchor="center",
                font=("微软雅黑", 11),
                fg="blue"
            )
            author_label.grid(row=0, column=0, columnspan=2,sticky="ew", padx=5, pady=2)

            # 配置状态栏的列权重
            self.status_frame.grid_columnconfigure(0, weight=1)
            self.status_frame.grid_columnconfigure(1, weight=1)

    def init_ui(self):
        """初始化UI控件，只创建一次"""
        for i in range(8):
            # 创建名称标签
            label1 = tk.Label(
                self.root,
                text=f"预定项目{i+1}",
                relief=tk.RIDGE,
                padx=10,
                pady=5,
                font=("微软雅黑", 14, "bold")
            )
            label1.grid(row=i, column=0, padx=5, pady=5, sticky="nsew")
            
            # 创建状态标签
            label2 = tk.Label(
                self.root,
                text=f"预定项目{i+1}状态",
                relief=tk.RIDGE,
                padx=10,
                pady=5,
                font=("微软雅黑", 14)
            )
            label2.grid(row=i, column=1, padx=5, pady=5, sticky="nsew")
            
            # 保存标签引用
            self.labels[i] = (label1, label2)
        
        # 配置网格权重
        for i in range(8):
            self.root.grid_rowconfigure(i, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

    def update_status(self):
        """更新状态，而不是重新创建控件"""
        for i in range(8):
            if config[i] != {}:
                name_label, status_label = self.labels[i]
                
                # 更新名称
                name_label.config(text=config[i]['name'])
                
                # 检查进程状态
                is_running = self.check_process(config[i]['processName'])
                
                # 更新状态
                if is_running:
                    status_label.config(text="运行中", fg="green")
                else:
                    status_label.config(text="未运行", fg="red")
        
        # 每隔一段时间更新一次
        self.root.after(2000, self.update_status)  # 改为2秒更新一次

    def check_process(self, process_name):
        """优化的进程检查"""
        try:
            for proc in psutil.process_iter(['name']):
                try:
                    if process_name.lower() == proc.info['name'].lower():
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    continue
        except Exception:
            pass
        return False

    def setup_hotkeys(self):
        """设置热键监听"""
        keyboard.hook(self.on_key_event, suppress=False)

    def on_key_event(self, event):
        """优化的事件处理"""
        scan_code = event.scan_code

        if event.event_type == keyboard.KEY_DOWN:
            self.key_states[scan_code] = True
            if (self.key_states.get(29, False) and  # Ctrl
                self.key_states.get(42, False) and  # 左Shift
                scan_code in self.scan_code_mapping):
                self.combination_pressed = True
                
        elif event.event_type == keyboard.KEY_UP:
            self.key_states[scan_code] = False
            if self.combination_pressed and scan_code in self.scan_code_mapping:
                number = self.scan_code_mapping[scan_code]
                self.handle_hotkey(number)
                self.combination_pressed = False

    def handle_hotkey(self, number):
        """处理热键事件"""
        if config[number-1] != {}:
            process_name = config[number-1]['processName']
            if self.check_process(process_name):
                # 终止进程
                for proc in psutil.process_iter(['name']):
                    try:
                        if process_name.lower() == proc.info['name'].lower():
                            proc.kill()
                            break
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
            else:
                # 启动程序
                os.startfile(config[number-1]['route'])

    def cleanup(self):
        """清理资源"""
        keyboard.unhook_all()

def init_config():
    """初始化配置"""
    default_json = [
        {"name": "FlyClock", "route": "E:/FlyClock.exe", "processName": "FlyClock.exe", "type": "exe"},
        {}, {}, {}, {}, {}, {}, {}
    ]
    
    if not os.path.exists("config.json"):
        with open("config.json", "w") as f:
            json.dump(default_json, f)
    
    with open("config.json", "r") as f:
        return json.load(f)

def main():
    root = tk.Tk()
    root.title(f"全局控制面板 {version} - By: 未入伏_ShiWu")
    root.geometry("960x540")
    root.resizable(False, False)
    
    app = App(root)
    root.protocol("WM_DELETE_WINDOW", lambda: [app.cleanup(), root.destroy()])
    root.mainloop()

if __name__ == '__main__':
    version = "v0.1.0"
    config = init_config()
    main()
