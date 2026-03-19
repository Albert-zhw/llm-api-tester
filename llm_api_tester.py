import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
import json
import os
import sys
import threading
from datetime import datetime

if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

CONFIG_DIR = os.path.join(APP_DIR, "test-history")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

class LLMAPITester:
    def __init__(self, root):
        self.root = root
        self.root.title("LLM API Tester - 大模型API检测工具")
        self.root.geometry("900x650")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(True, True)

        self.style = ttk.Style()
        self.style.theme_use('clam')

        self.setup_styles()
        self.create_widgets()
        self.load_history()

        self.base_url = None
        self.api_key = None
        self.headers = None
        self.show_key = False

    def setup_styles(self):
        self.style.configure("Title.TLabel", font=("Microsoft YaHei", 16, "bold"), background="#f0f0f0", foreground="#2c3e50")
        self.style.configure("Header.TLabel", font=("Microsoft YaHei", 11, "bold"), background="#f0f0f0")
        self.style.configure("Info.TLabel", font=("Microsoft YaHei", 9), background="#f0f0f0", foreground="#333")
        self.style.configure("Rounded.TButton", font=("Microsoft YaHei", 10), padding=(10, 5))
        self.style.configure("Toggle.TButton", font=("Microsoft YaHei", 9), padding=(5, 2))
        self.style.configure("Green.Horizontal.TProgressbar", background="#28a745", troughcolor="#e0e0e0")

    def create_widgets(self):
        main_frame = tk.Frame(self.root, bg="#f0f0f0")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)

        title_label = ttk.Label(main_frame, text="LLM API Tester", style="Title.TLabel")
        title_label.pack(pady=(0, 3))

        subtitle_label = ttk.Label(main_frame, text="大模型API连接检测与信息查看工具", style="Info.TLabel")
        subtitle_label.pack(pady=(0, 15))

        config_frame = tk.LabelFrame(main_frame, text=" 配置文件 ", font=("Microsoft YaHei", 10, "bold"), bg="#f0f0f0", padx=15, pady=12)
        config_frame.pack(fill=tk.X, pady=(0, 10))

        url_frame = tk.Frame(config_frame, bg="#f0f0f0")
        url_frame.pack(fill=tk.X, pady=4)
        ttk.Label(url_frame, text="Base URL:", style="Header.TLabel").pack(side=tk.LEFT, padx=(0, 10))

        self.url_combo = ttk.Combobox(url_frame, width=55, font=("Microsoft YaHei", 10))
        self.url_combo.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.history_btn = ttk.Button(url_frame, text="历史", style="Toggle.TButton", width=6, command=self.show_history)
        self.history_btn.pack(side=tk.LEFT, padx=(5, 0))

        key_frame = tk.Frame(config_frame, bg="#f0f0f0")
        key_frame.pack(fill=tk.X, pady=4)
        ttk.Label(key_frame, text="API Key:", style="Header.TLabel").pack(side=tk.LEFT, padx=(0, 10))

        self.key_entry = ttk.Entry(key_frame, width=45, font=("Microsoft YaHei", 10), show="*")
        self.key_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.key_toggle_btn = ttk.Button(key_frame, text="显示", style="Toggle.TButton", width=6, command=self.toggle_key_visibility)
        self.key_toggle_btn.pack(side=tk.LEFT, padx=(5, 0))

        button_frame = tk.Frame(main_frame, bg="#f0f0f0")
        button_frame.pack(fill=tk.X, pady=8)

        self.test_btn = ttk.Button(button_frame, text="测试连接", style="Rounded.TButton", command=self.test_connection)
        self.test_btn.pack(side=tk.LEFT, padx=5)

        self.models_btn = ttk.Button(button_frame, text="获取模型列表", style="Rounded.TButton", command=self.get_models)
        self.models_btn.pack(side=tk.LEFT, padx=5)

        self.quota_btn = ttk.Button(button_frame, text="查看Token余量", style="Rounded.TButton", command=self.get_token_quota)
        self.quota_btn.pack(side=tk.LEFT, padx=5)

        self.clear_btn = ttk.Button(button_frame, text="清空输出", style="Rounded.TButton", command=self.clear_output)
        self.clear_btn.pack(side=tk.LEFT, padx=5)

        self.output_frame = tk.LabelFrame(main_frame, text=" 输出结果 ", font=("Microsoft YaHei", 10, "bold"), bg="#f0f0f0", padx=10, pady=8)
        self.output_frame.pack(fill=tk.BOTH, expand=True)

        self.output_text = scrolledtext.ScrolledText(
            self.output_frame,
            width=80,
            height=18,
            font=("Consolas", 10),
            bg="#ffffff",
            fg="#333333",
            insertbackground="#333333",
            relief=tk.FLAT,
            padx=10,
            pady=10,
            highlightthickness=1,
            highlightcolor="#cccccc",
            highlightbackground="#cccccc"
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)

        self.status_frame = tk.Frame(main_frame, bg="#f0f0f0")
        self.status_frame.pack(fill=tk.X, pady=(8, 0))

        self.status_label = ttk.Label(self.status_frame, text="状态: 就绪", style="Info.TLabel", anchor=tk.W)
        self.status_label.pack(side=tk.LEFT)

        self.powered_label = ttk.Label(self.status_frame, text="Powered by Albert Studio", style="Info.TLabel", anchor=tk.E, foreground="#888888")
        self.powered_label.pack(side=tk.RIGHT)

        self.progress = ttk.Progressbar(self.status_frame, mode="indeterminate", length=150, style="Green.Horizontal.TProgressbar")
        self.progress.pack(side=tk.RIGHT, padx=(10, 0))

    def toggle_key_visibility(self):
        self.show_key = not self.show_key
        if self.show_key:
            self.key_entry.config(show="")
            self.key_toggle_btn.config(text="隐藏")
        else:
            self.key_entry.config(show="*")
            self.key_toggle_btn.config(text="显示")

    def load_history(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.history = config.get('history', [])

                    if self.history:
                        url_list = [item['url'] for item in self.history]
                        self.url_combo['values'] = url_list
                        self.url_combo.set(url_list[0])
                        self.key_entry.insert(0, self.history[0]['key'])
            except:
                self.history = []
        else:
            self.history = []

    def save_history(self):
        try:
            os.makedirs(CONFIG_DIR, exist_ok=True)
            config = {
                'history': self.history[:20]
            }
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Failed to save history: {e}")

    def add_history(self, url, key):
        if not url or not key:
            return

        for item in self.history:
            if item['url'] == url and item['key'] == key:
                self.history.remove(item)
                break

        self.history.insert(0, {'url': url, 'key': key})
        self.history = self.history[:20]

        url_list = [item['url'] for item in self.history]
        self.url_combo['values'] = url_list
        self.save_history()

    def show_history(self):
        if not self.history:
            messagebox.showinfo("提示", "暂无历史记录")
            return

        popup = tk.Toplevel(self.root)
        popup.title("历史记录管理")
        popup.geometry("600x400")
        popup.transient(self.root)
        popup.grab_set()

        list_frame = tk.Frame(popup)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        listbox = tk.Listbox(list_frame, font=("Consolas", 9), yscrollcommand=scrollbar.set)
        listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)

        for idx, item in enumerate(self.history):
            display = f"{idx+1}. {item['url']}"
            listbox.insert(tk.END, display)

        def use_selected():
            selection = listbox.curselection()
            if selection:
                selected_item = self.history[selection[0]]
                self.url_combo.set(selected_item['url'])
                self.key_entry.delete(0, tk.END)
                self.key_entry.insert(0, selected_item['key'])
                popup.destroy()

        def delete_selected():
            selection = listbox.curselection()
            if selection:
                del self.history[selection[0]]
                listbox.delete(selection[0])
                url_list = [item['url'] for item in self.history]
                self.url_combo['values'] = url_list
                self.save_history()

        def clear_all():
            if messagebox.askyesno("确认", "确定清除所有历史记录?"):
                self.history = []
                self.url_combo['values'] = []
                self.url_combo.set('')
                self.key_entry.delete(0, tk.END)
                self.save_history()
                popup.destroy()

        button_frame = tk.Frame(popup)
        button_frame.pack(pady=10)
        ttk.Button(button_frame, text="使用", command=use_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="删除", command=delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清空全部", command=clear_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="关闭", command=popup.destroy).pack(side=tk.LEFT, padx=5)

    def log(self, message, msg_type="info"):
        timestamp = datetime.now().strftime("%H:%M:%S")
        colors = {
            "info": "#333333",
            "success": "#28a745",
            "error": "#dc3545",
            "warning": "#fd7e14",
            "header": "#0d6efd",
            "bold": "#000000"
        }

        self.output_text.config(state=tk.NORMAL)
        self.output_text.insert(tk.END, f"[{timestamp}] ", "timestamp")
        self.output_text.insert(tk.END, f"{message}\n", (msg_type,))
        self.output_text.tag_config("timestamp", foreground="#888888")
        self.output_text.tag_config("info", foreground=colors["info"])
        self.output_text.tag_config("success", foreground=colors["success"])
        self.output_text.tag_config("error", foreground=colors["error"])
        self.output_text.tag_config("warning", foreground=colors["warning"])
        self.output_text.tag_config("header", foreground=colors["header"], font=("Consolas", 10, "bold"))
        self.output_text.tag_config("bold", foreground=colors["bold"], font=("Consolas", 10, "bold"))
        self.output_text.see(tk.END)
        self.output_text.config(state=tk.DISABLED)

    def set_status(self, message):
        self.status_label.config(text=f"状态: {message}")

    def start_progress(self):
        self.style.configure("Green.Horizontal.TProgressbar", background="#28a745", troughcolor="#e0e0e0")
        self.progress.configure(style="Green.Horizontal.TProgressbar")
        self.progress.start(10)
        self.test_btn.config(state=tk.DISABLED)
        self.models_btn.config(state=tk.DISABLED)
        self.quota_btn.config(state=tk.DISABLED)

    def stop_progress(self):
        self.progress.stop()
        self.test_btn.config(state=tk.NORMAL)
        self.models_btn.config(state=tk.NORMAL)
        self.quota_btn.config(state=tk.NORMAL)

    def get_config(self):
        self.base_url = self.url_combo.get().strip().rstrip("/")
        self.api_key = self.key_entry.get().strip()

        if not self.base_url:
            messagebox.showerror("错误", "请输入 Base URL")
            return None, None
        if not self.api_key:
            messagebox.showerror("错误", "请输入 API Key")
            return None, None

        self.add_history(self.base_url, self.api_key)

        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        return self.base_url, self.headers

    def test_connection(self):
        base_url, headers = self.get_config()
        if not base_url:
            return

        self.log("=" * 60, "header")
        self.log("开始测试API连接...", "header")
        self.log(f"URL: {base_url}", "info")
        self.log("-" * 60, "info")

        def test():
            try:
                self.start_progress()
                self.set_status("正在测试连接...")

                response = requests.get(f"{base_url}/models", headers=headers, timeout=30)

                self.log(f"状态码: {response.status_code}", "bold")

                if response.status_code == 200:
                    self.log("连接成功! API正常工作", "success")
                    data = response.json()
                    model_count = len(data.get("data", []))
                    self.log(f"检测到 {model_count} 个可用模型", "success")
                    self.set_status("连接成功")
                elif response.status_code == 401:
                    self.log("认证失败! API Key无效或已过期", "error")
                    self.set_status("认证失败")
                elif response.status_code == 403:
                    self.log("访问被拒绝! 请检查权限设置", "error")
                    self.set_status("访问被拒绝")
                elif response.status_code == 429:
                    self.log("请求过于频繁! 请稍后重试", "warning")
                    self.set_status("请求受限")
                else:
                    self.log(f"连接异常: {response.text[:200]}", "error")
                    self.set_status("连接异常")

            except requests.exceptions.Timeout:
                self.log("连接超时! 请检查URL是否正确或网络状况", "error")
                self.set_status("连接超时")
            except requests.exceptions.ConnectionError:
                self.log("连接失败! 无法连接到服务器", "error")
                self.set_status("连接失败")
            except requests.exceptions.RequestException as e:
                self.log(f"请求异常: {str(e)}", "error")
                self.set_status("请求异常")
            finally:
                self.stop_progress()
                self.log("=" * 60, "header")

        threading.Thread(target=test, daemon=True).start()

    def get_models(self):
        base_url, headers = self.get_config()
        if not base_url:
            return

        self.log("=" * 60, "header")
        self.log("正在获取模型列表...", "header")
        self.log("-" * 60, "info")

        def fetch():
            try:
                self.start_progress()
                self.set_status("正在获取模型列表...")

                response = requests.get(f"{base_url}/models", headers=headers, timeout=30)

                if response.status_code == 200:
                    data = response.json()
                    models = data.get("data", [])

                    self.log(f"成功获取 {len(models)} 个模型\n", "success")

                    for model in models:
                        model_id = model.get("id", "unknown")
                        created = model.get("created", 0)
                        owned_by = model.get("owned_by", "unknown")

                        if created:
                            created_date = datetime.fromtimestamp(created).strftime("%Y-%m-%d")
                        else:
                            created_date = "N/A"

                        self.log(f"+- {model_id}", "bold")
                        self.log(f"|  创建时间: {created_date}", "info")
                        self.log(f"|  所属组织: {owned_by}", "info")
                        self.log(f"|  状态: 可用", "success")

                        model_type = ""
                        if "gpt" in model_id.lower():
                            model_type = "GPT系列"
                        elif "claude" in model_id.lower():
                            model_type = "Claude系列"
                        elif "gemini" in model_id.lower():
                            model_type = "Gemini系列"
                        elif "llama" in model_id.lower():
                            model_type = "Llama系列"
                        elif "qwen" in model_id.lower():
                            model_type = "Qwen系列"
                        elif "deepseek" in model_id.lower():
                            model_type = "DeepSeek系列"
                        elif "mistral" in model_id.lower():
                            model_type = "Mistral系列"
                        elif "yi" in model_id.lower():
                            model_type = "Yi系列"

                        if model_type:
                            self.log(f"|  类型: {model_type}", "warning")

                        self.log(f"|" + "-" * (len(model_id) + 2), "info")
                        self.log("", "info")

                    self.set_status(f"已获取 {len(models)} 个模型")
                else:
                    self.log(f"获取失败: {response.status_code} - {response.text[:200]}", "error")
                    self.set_status("获取失败")

            except Exception as e:
                self.log(f"异常: {str(e)}", "error")
                self.set_status("异常")
            finally:
                self.stop_progress()
                self.log("=" * 60, "header")

        threading.Thread(target=fetch, daemon=True).start()

    def get_token_quota(self):
        base_url, headers = self.get_config()
        if not base_url:
            return

        self.log("=" * 60, "header")
        self.log("正在查询Token余量...", "header")
        self.log("-" * 60, "info")

        def fetch():
            try:
                self.start_progress()
                self.set_status("正在查询余量...")

                test_endpoints = [
                    "/v1/usage",
                    "/v1/subscription",
                    "/v1/credits",
                    "/dashboard/billing/usage",
                    "/v1/account/usage"
                ]

                success = False
                for endpoint in test_endpoints:
                    try:
                        response = requests.get(
                            f"{base_url}{endpoint}",
                            headers=headers,
                            timeout=15
                        )

                        if response.status_code == 200:
                            data = response.json()
                            self.log(f"成功连接到 {endpoint}\n", "success")
                            self.format_quota_data(data)
                            success = True
                            break
                    except:
                        continue

                if not success:
                    self.log("未找到Token余量接口", "warning")
                    self.log("\n提示: 部分API服务商可能不提供此接口", "info")
                    self.log("   可尝试以下接口: /v1/usage, /v1/subscription, /v1/credits", "info")
                    self.log("\n尝试直接测试API响应...", "warning")

                    try:
                        test_response = requests.post(
                            f"{base_url}/chat/completions",
                            headers=headers,
                            json={
                                "model": "gpt-3.5-turbo",
                                "messages": [{"role": "user", "content": "Hi"}],
                                "max_tokens": 5
                            },
                            timeout=15
                        )

                        if test_response.status_code == 200:
                            self.log("API响应测试成功 - 连接正常", "success")
                            usage = test_response.json().get("usage", {})
                            if usage:
                                self.log("\n本次测试Token使用情况:", "header")
                                self.log(f"   Prompt Tokens: {usage.get('prompt_tokens', 0)}", "info")
                                self.log(f"   Completion Tokens: {usage.get('completion_tokens', 0)}", "info")
                                self.log(f"   Total Tokens: {usage.get('total_tokens', 0)}", "info")
                        elif test_response.status_code == 401:
                            self.log("API Key无效", "error")
                        elif test_response.status_code == 429:
                            self.log("请求受限 (429)", "warning")
                        else:
                            self.log(f"API响应: {test_response.status_code}", "warning")
                            if test_response.text:
                                self.log(f"   响应: {test_response.text[:200]}", "info")
                    except Exception as e:
                        self.log(f"测试失败: {str(e)}", "error")

                self.set_status("查询完成")

            except Exception as e:
                self.log(f"异常: {str(e)}", "error")
                self.set_status("异常")
            finally:
                self.stop_progress()
                self.log("=" * 60, "header")

        threading.Thread(target=fetch, daemon=True).start()

    def format_quota_data(self, data):
        self.log("=" * 40, "header")
        self.log("Token 余量信息", "header")
        self.log("=" * 40, "header")

        if isinstance(data, dict):
            total_usage = data.get("total_usage", 0)
            if total_usage:
                self.log(f"\n已使用总Tokens: {total_usage:,}", "info")

            if "hard_limit_usd" in data:
                self.log(f"硬性限制: ${data.get('hard_limit_usd', 0):.2f}", "info")
            if "soft_limit_usd" in data:
                self.log(f"软性限制: ${data.get('soft_limit_usd', 0):.2f}", "info")
            if "remaining_usd" in data:
                self.log(f"剩余额度: ${data.get('remaining_usd', 0):.2f}", "success")
            if "used_usd" in data:
                self.log(f"已使用金额: ${data.get('used_usd', 0):.2f}", "info")

            if "plan" in data:
                self.log(f"\n当前计划: {data.get('plan', 'N/A')}", "info")

            if "billing_cycle" in data:
                self.log(f"计费周期: {data.get('billing_cycle', 'N/A')}", "info")

            for key, value in data.items():
                if key not in ["total_usage", "hard_limit_usd", "soft_limit_usd",
                               "remaining_usd", "used_usd", "plan", "billing_cycle"]:
                    self.log(f"   {key}: {value}", "info")

        elif isinstance(data, list):
            self.log(f"\n共 {len(data)} 条记录", "info")
            for idx, item in enumerate(data[:10], 1):
                self.log(f"\n  [{idx}] {item}", "info")

        self.log("\n" + "=" * 40, "header")

    def clear_output(self):
        self.output_text.config(state=tk.NORMAL)
        self.output_text.delete(1.0, tk.END)
        self.output_text.config(state=tk.DISABLED)
        self.set_status("已清空")

def main():
    root = tk.Tk()
    app = LLMAPITester(root)
    root.mainloop()

if __name__ == "__main__":
    main()
