import os
import sys
import json
import csv
import glob
from datetime import datetime

# 嘗試載入繪圖庫
try:
    import pyqtgraph as pg
    from PyQt5 import QtWidgets
    HAS_GUI = True
except ImportError:
    HAS_GUI = False

class EarthquakeTool:
    def __init__(self):
        self.version = "v1.0 測試版"
        self.last_update = "2026-02-17 23:15"
        self.options = [
            ("C: 轉換 JSON 為 CSV 格式 (自定義匯出路徑)", self.convert_to_csv),
            ("O: 開啟 JSON 繪圖 (GUI 介面)", self.plot_data),
            ("N: 數據分析與統計", self.analyze_data),
            ("A: 關於本系統", self.about_system),
            ("Q: 離開程式", self.exit_app)
        ]
        self.current_idx = 0

    def clear(self):
        os.system('cls' if os.name == 'nt' else 'clear')

    def print_big_title(self):
        title = r"""
  __________  ______   ______  
 |   ______| /  __  \ /  ____| 
 |  |__     |  |  |  |\  \___  
 |   __|    |  |  |  | \___  \ 
 |  |____   |  `--'  | ____\  |
 |_______|   \______/ |______/ 
                               
      地震數據採集分析系統
      版本：v1.0 測試版
        """
        print("\033[1;36m" + title + "\033[0m")

    def get_input_path(self, prompt, default_path="./", check_exists=True):
        """路徑輸入格優化"""
        print(f"\n\033[1;33m[*] {prompt}\033[0m")
        print(f" (直接按 Enter 使用預設路徑: {default_path})")
        path = input(" \033[1;32m請輸入：\033[0m").strip().replace('"', '')
        if path == "": path = default_path
        
        if check_exists and not os.path.exists(path):
            print(f"\n\033[1;31m[-] 錯誤：路徑 '{path}' 不存在！\033[0m")
            return None
        return path

    # --- 功能實作 ---
    def convert_to_csv(self):
        # 1. 詢問來源路徑
        source_dir = self.get_input_path("請指定 JSON 檔案來源目錄 (Source)")
        if not source_dir: return

        # 2. 詢問匯出路徑
        export_dir = self.get_input_path("請指定匯出 CSV 的目標目錄 (Export)", default_path=source_dir, check_exists=False)
        if not export_dir: return

        # 如果匯出目錄不存在，自動建立
        if not os.path.exists(export_dir):
            try:
                os.makedirs(export_dir)
                print(f"[*] 已建立新目錄: {export_dir}")
            except Exception as e:
                print(f"[-] 無法建立目錄: {e}")
                return

        files = glob.glob(os.path.join(source_dir, "*.json"))
        if not files:
            print(f"\n[-] 在來源目錄內找不到任何 JSON 檔案。")
        else:
            print(f"\n正在將檔案轉換並匯出至: {export_dir}")
            success = 0
            for f_path in files:
                try:
                    with open(f_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    
                    # 組合新的匯出檔名
                    base_name = os.path.basename(f_path).replace(".json", ".csv")
                    out_path = os.path.join(export_dir, base_name)
                    
                    with open(out_path, 'w', newline='', encoding='utf-8') as f_csv:
                        if data and len(data) > 0:
                            writer = csv.DictWriter(f_csv, fieldnames=data[0].keys())
                            writer.writeheader()
                            writer.writerows(data)
                    print(f" [完成] -> {base_name}")
                    success += 1
                except Exception as e:
                    print(f" [失敗] {os.path.basename(f_path)}: {e}")
            print(f"\n[*] 處理結束。成功匯出 {success} 個檔案。")
            
        input("\n按任意鍵返回主選單...")

    def plot_data(self):
        if not HAS_GUI:
            print("\n[!] 錯誤：未偵測到繪圖庫。")
            input("按任意鍵返回..."); return
        
        app = QtWidgets.QApplication.instance() or QtWidgets.QApplication(sys.argv)
        print("\n\033[1;33m[*] 請在檔案視窗中選取要繪圖的 JSON...\033[0m")
        path, _ = QtWidgets.QFileDialog.getOpenFileName(None, "選取地震數據", "", "JSON (*.json)")
        
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                t0 = data[0]['t']
                t = [(d['t'] - t0)/1000.0 for d in data]
                
                win = pg.plot(title=f"數據波形 - {os.path.basename(path)}")
                win.addLegend()
                win.showGrid(x=True, y=True)
                win.plot(t, [d['x'] for d in data], pen='y', name='X軸')
                win.plot(t, [d['y'] for d in data], pen='r', name='Y軸')
                win.plot(t, [d['z'] for d in data], pen='c', name='Z軸')
                app.exec_()
            except Exception as e:
                print(f"[-] 無法開啟圖表: {e}")
        input("\n按任意鍵返回主選單...")

    def analyze_data(self):
        target_dir = self.get_input_path("請指定欲分析數據的目錄")
        if not target_dir: return

        files = glob.glob(os.path.join(target_dir, "*.json"))
        if not files:
            print("\n[-] 目錄內無有效檔案。")
        else:
            print(f"\n{'檔案名稱':<18} | {'樣本數':<6} | {'最大震幅 (Z軸)'}")
            print("-" * 50)
            for f_path in files:
                try:
                    with open(f_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    z_vals = [d['z'] for d in data]
                    pga = max(max(z_vals), abs(min(z_vals)))
                    print(f"{os.path.basename(f_path):<18} | {len(data):<6} | {pga:>10.2f} m/s²")
                except: continue
        input("\n按任意鍵返回主選單...")

    def about_system(self):
        self.clear()
        self.print_big_title()
        print(f"  > 軟體版本：{self.version}")
        print(f"  > 最後更新：{self.last_update}")
        print("  " + "─" * 40)
        print("  硬體核心：DOIT ESP32 DevKit V1")
        print("  感 測 器：MPU6050 (加速度計)")
        print("  儲存介面：MicroSD 模組 (支援 exFAT)")
        print("  本程式為開源程式，並保留一切權利")
        print("  " + "─" * 40)
        input("\n  按任意鍵回選單...")

    def exit_app(self):
        print("\n\033[1;36m[EAS] 系統已成功關閉。\033[0m")
        sys.exit()

    def run(self):
        if os.name == 'nt':
            import msvcrt
            def get_key(): return msvcrt.getch()
        else:
            import tty, termios
            def get_key():
                fd = sys.stdin.fileno()
                old = termios.tcgetattr(fd)
                try:
                    tty.setraw(fd)
                    return sys.stdin.read(1)
                finally:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old)

        while True:
            self.clear()
            self.print_big_title()
            print("  [↑/↓] 選擇功能  [Enter] 確定執行  [C/O/N/A/Q] 快速鍵\n")
            
            for i, (label, _) in enumerate(self.options):
                if i == self.current_idx:
                    print(f" \033[1;30;47m > {label} \033[0m")
                else:
                    print(f"   {label}")
            
            print("\n" + "─" * 50)
            
            k = get_key()
            if k == b'\xe0' or k == b'\x00': 
                k = get_key()
                if k == b'H': self.current_idx = (self.current_idx - 1) % len(self.options)
                if k == b'P': self.current_idx = (self.current_idx + 1) % len(self.options)
            elif k in [b'\r', b'\n']: self.options[self.current_idx][1]()
            elif k.lower() == b'c': self.convert_to_csv()
            elif k.lower() == b'o': self.plot_data()
            elif k.lower() == b'n': self.analyze_data()
            elif k.lower() == b'a': self.about_system()
            elif k.lower() == b'q': self.exit_app()

if __name__ == "__main__":
    tool = EarthquakeTool()

    tool.run()
