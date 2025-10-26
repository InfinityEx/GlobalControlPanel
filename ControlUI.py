import keyboard
import tkinter as tk
from tkinter import ttk
import psutil
import os
import threading
from collections import defaultdict
import json

def init():
    root.title(f"全局控制面板 {version}")
    root.geometry("960x540")
    root.minsize(960, 540)
    root.maxsize(960, 540)
    root.resizable(0, 0)

def initConfig():
    defaultJson = [
        {"name":"FlyClock","route":"E:/FlyClock.exe","processName":"FlyClock.exe","type":"exe"},
        {},
        {},
        {},
        {},
        {},
        {},
        {}
    ]
    if not os.path.exists("config.json"):
        with open("config.json", "w") as f:
            json.dump(defaultJson, f)
        with open("config.json", "r") as f:
            config= json.load(f)
    else: 
        with open("config.json", "r") as f:
            config= json.load(f)

    return config

def checkProcess(processName):
    for proc in psutil.process_iter(['name']):
        try:
            if processName.lower() == proc.info['name'].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    return False

def loadExec():
    # 加载配置
    for i in range(8):
        if config[i]!={}:
            execStatus=checkProcess(config[i]['processName'])
            label1 = tk.Label(root, text=f"{config[i]['name']}", relief=tk.RIDGE, padx=10, pady=5, font=("微软雅黑", 14, "bold"))
            #label2 = tk.Label(root, text=f"标签 {i+1}-B", relief=tk.RIDGE, padx=10, pady=5)
            # Label2状态
            if execStatus==True:
                label2 = tk.Label(root, text=f"运行中", relief=tk.RIDGE, padx=10, pady=5, fg="green",font=("微软雅黑", 14)) 
            else:
                label2 = tk.Label(root, text=f"未运行", relief=tk.RIDGE, padx=10, pady=5, fg="red",font=("微软雅黑", 14))
        else:
            label1 = tk.Label(root, text=f"预定项目{i+1}", relief=tk.RIDGE, padx=10, pady=5)
            label2 = tk.Label(root, text=f"预定项目{i+1}状态", relief=tk.RIDGE, padx=10, pady=5)
        
        

        # 使用grid布局
        # 第一列（0列）放置第一个Label
        label1.grid(row=i, column=0, padx=5, pady=5, sticky="nsew")
        # 第二列（1列）放置第二个Label
        label2.grid(row=i, column=1, padx=5, pady=5, sticky="nsew")
    
    # 每隔1秒重新加载一次
    root.after(1000, loadExec)

    # 配置网格的权重，使控件能够随窗口大小调整
    for i in range(8):
        root.grid_rowconfigure(i, weight=1)
        root.grid_columnconfigure(0, weight=1)
        root.grid_columnconfigure(1, weight=1)



class App:
    def __init__(self,root):
        self.root=root
        self.setup_hotkeys()
        self.update_gui()

        self.key_states=defaultdict(bool)
        self.combination_pressed=False

        self.scan_code_mapping={
            2: 1,  # 1
            3: 2,  # 2
            4: 3,  # 3
            5: 4,  # 4
            6: 5,  # 5
            7: 6,  # 6
            8: 7,  # 7
            9: 8,  # 8
        }

        self.keyboard_thread=threading.Thread(target=self.setup_hotkeys, daemon=True)
        self.keyboard_thread.start()
   
    def hotkeyHandler(self,n):
        if config[n-1]!={}:
            startup=config[n-1]['processName']
            if checkProcess(startup)==True:
                for proc in psutil.process_iter(['name']):
                    try:
                        if startup.lower() == proc.info['name'].lower():
                            proc.kill()
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        continue
            else:
                os.startfile(config[n-1]['route'])
        
        self.root.after(0,print(f"Hotkey {n} pressed"))
    
    def setup_hotkeys(self):
        #按键事件注册
            # keyboard.add_hotkey(f'ctrl+shift+{a}',lambda n=a, e=None :self.hotkeyHandler(n))
        keyboard.hook(self.on_key_event,suppress=False)
            # keyboard.add_hotkey(f'ctrl+shift+{a}',
            #                     lambda n=a:self.hotkeyHandler(n),
            #                     trigger_on_release=True)
    
    def on_key_event(self, event):
        print(event.name,event.event_type,event.scan_code)
        scan_code=event.scan_code

        if event.event_type == keyboard.KEY_DOWN:
            self.key_states[scan_code] = True
            # 检查组合键
            if (self.key_states.get(29, False) and  # Ctrl
                self.key_states.get(42, False) and  # 左Shift
                scan_code in self.scan_code_mapping):  # 数字键
                self.combination_pressed = True
                
        elif event.event_type == keyboard.KEY_UP:
            self.key_states[scan_code] = False
            # 如果之前按下了组合键，现在释放了数字键
            if self.combination_pressed and scan_code in self.scan_code_mapping:
                number = self.scan_code_mapping[scan_code]
                self.hotkeyHandler(number)
                self.combination_pressed = False
    
    def update_gui(self):
        pass
        # self.root.after(100, self.update_gui)

    def cleanup(self):
        # 清理热键
        keyboard.unhook_all()


if __name__ == '__main__':
    # tkinter初始化
    version = "v0.1.0"
    # config=Config()
    config=initConfig()
    root=tk.Tk()
    #初始化
    init()
    gui=ttk.Frame(root)
    gui.grid()
    loadExec()
    app=App(root)
    root.protocol("WM_DELETE_WINDOW", lambda: [app.cleanup(), root.destroy()])
    root.mainloop()