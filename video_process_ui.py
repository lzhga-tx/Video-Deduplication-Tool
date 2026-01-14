#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
批量视频去重处理UI程序
功能：提供图形界面，整合批量视频去重处理功能
作者：Trae AI Assistant
日期：2026-01-14
"""

import os
import sys
import subprocess
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import time
import json
from datetime import datetime

class VideoProcessUI:
    def __init__(self, root):
        self.root = root
        self.root.title("批量视频去重处理工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 配置参数
        self.config = {
            "input_dir": "原始素材",
            "output_dir": "成品素材",
            "log_dir": "日志",
            "resolution": "1080:1920",
            "fps": 30,
            "bitrate": "5M",
            "encoder": "libx264",
            "audio_encoder": "aac",
            "crf": 23,
            "preset": "medium"
        }
        
        # 初始化变量
        self.ffmpeg_path = ""
        self.process_thread = None
        self.stop_flag = False
        
        # 初始化UI
        self.setup_ui()
        
        # 检查目录结构
        self.check_directories()
        
        # 检查FFmpeg
        self.check_ffmpeg()
    
    def setup_ui(self):
        """设置UI界面"""
        # 设置窗口图标和标题
        self.root.title("视频去重处理工具")
        
        # 设置窗口大小和位置
        self.root.geometry("900x650")
        self.root.minsize(800, 600)
        
        # 创建主框架
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 顶部标签
        self.title_label = ttk.Label(self.main_frame, text="视频去重处理工具", font=("微软雅黑", 18, "bold"), foreground="#3366CC")
        self.title_label.pack(pady=10)
        
        # 创建选项卡
        self.notebook = ttk.Notebook(self.main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # 主界面选项卡
        self.main_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.main_tab, text="主界面")
        
        # 配置选项卡
        self.config_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.config_tab, text="配置")
        
        # 日志选项卡
        self.log_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.log_tab, text="日志")
        
        # 关于选项卡
        self.about_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.about_tab, text="关于")
        
        # 设置主界面
        self.setup_main_tab()
        
        # 设置配置界面
        self.setup_config_tab()
        
        # 设置日志界面
        self.setup_log_tab()
        
        # 设置关于界面
        self.setup_about_tab()
    
    def setup_main_tab(self):
        """设置主界面"""
        main_frame = ttk.Frame(self.main_tab, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # 目录信息
        dir_frame = ttk.LabelFrame(main_frame, text="目录信息", padding="15", relief=tk.GROOVE)
        dir_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(dir_frame, text="原始素材目录: ", font=("微软雅黑", 10)).grid(row=0, column=0, sticky=tk.W, pady=3)
        self.input_dir_var = tk.StringVar(value=self.config["input_dir"])
        ttk.Entry(dir_frame, textvariable=self.input_dir_var, width=55).grid(row=0, column=1, sticky=tk.W, pady=3)
        ttk.Button(dir_frame, text="浏览", command=self.browse_input_dir, width=10).grid(row=0, column=2, padx=5, pady=3)
        
        ttk.Label(dir_frame, text="成品素材目录: ", font=("微软雅黑", 10)).grid(row=1, column=0, sticky=tk.W, pady=3)
        self.output_dir_var = tk.StringVar(value=self.config["output_dir"])
        ttk.Entry(dir_frame, textvariable=self.output_dir_var, width=55).grid(row=1, column=1, sticky=tk.W, pady=3)
        ttk.Button(dir_frame, text="浏览", command=self.browse_output_dir, width=10).grid(row=1, column=2, padx=5, pady=3)
        
        # 处理选项
        option_frame = ttk.LabelFrame(main_frame, text="处理选项", padding="15", relief=tk.GROOVE)
        option_frame.pack(fill=tk.X, pady=8)
        
        self.test_mode_var = tk.BooleanVar(value=False)
        test_checkbutton = ttk.Checkbutton(option_frame, text="测试模式（仅处理前3个视频）", variable=self.test_mode_var)
        test_checkbutton.grid(row=0, column=0, sticky=tk.W, pady=5)
        
        # 处理按钮
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        # 创建样式
        style = ttk.Style()
        style.configure("Accent.TButton", foreground="#FFFFFF", background="#3366CC", font=("微软雅黑", 10, "bold"))
        style.map("Accent.TButton", foreground=[("pressed", "#FFFFFF"), ("active", "#FFFFFF")], background=[("pressed", "#2980B9"), ("active", "#3498DB")])
        
        style.configure("Cancel.TButton", foreground="#FFFFFF", background="#E74C3C", font=("微软雅黑", 10))
        style.map("Cancel.TButton", foreground=[("pressed", "#FFFFFF"), ("active", "#FFFFFF")], background=[("pressed", "#C0392B"), ("active", "#E67E22")])
        
        style.configure("Normal.TButton", font=("微软雅黑", 10))
        
        # 自定义进度条样式，提高对比度
        style.configure("Custom.Horizontal.TProgressbar", 
                       troughcolor="#E0E0E0",  # 进度条背景色
                       background="#3366CC",    # 进度条前景色
                       thickness=15)            # 进度条厚度
        
        self.process_button = ttk.Button(button_frame, text="开始处理", command=self.start_process, style="Accent.TButton", width=15)
        self.process_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(button_frame, text="停止处理", command=self.stop_process, style="Cancel.TButton", state=tk.DISABLED, width=15)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.clear_log_button = ttk.Button(button_frame, text="清空日志", command=self.clear_log, style="Normal.TButton", width=12)
        self.clear_log_button.pack(side=tk.RIGHT, padx=5)
        
        # 状态和进度
        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=5)
        
        # 状态信息
        self.status_var = tk.StringVar(value="就绪")
        self.status_label = ttk.Label(status_frame, text="状态: ", font=("微软雅黑", 10))
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        status_value_label = ttk.Label(status_frame, textvariable=self.status_var, font=("微软雅黑", 10, "bold"), foreground="#27AE60")
        status_value_label.pack(side=tk.LEFT, padx=5)
        
        # 进度条
        progress_frame = ttk.Frame(main_frame)
        progress_frame.pack(fill=tk.X, pady=5)
        
        progress_label = ttk.Label(progress_frame, text="进度: ", font=("微软雅黑", 10))
        progress_label.pack(side=tk.LEFT, padx=5)
        
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var, length=100, mode="determinate", style="Custom.Horizontal.TProgressbar")
        self.progress_bar.pack(fill=tk.X, padx=5)
        
        # 日志输出
        log_frame = ttk.LabelFrame(main_frame, text="处理日志", padding="10", relief=tk.GROOVE)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=8)
        
        self.log_text = scrolledtext.ScrolledText(log_frame, height=18, wrap=tk.WORD, font=("Consolas", 9), bg="#F8F9FA", fg="#333333")
        self.log_text.pack(fill=tk.BOTH, expand=True)
        
        # 设置日志文本的标签
        self.log_text.tag_config("info", foreground="#3498DB")
        self.log_text.tag_config("success", foreground="#27AE60")
        self.log_text.tag_config("error", foreground="#E74C3C")
        self.log_text.tag_config("warning", foreground="#F39C12")
    
    def setup_config_tab(self):
        """设置配置界面"""
        config_frame = ttk.Frame(self.config_tab, padding="10")
        config_frame.pack(fill=tk.BOTH, expand=True)
        
        # 视频参数
        video_frame = ttk.LabelFrame(config_frame, text="视频参数", padding="15", relief=tk.GROOVE)
        video_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(video_frame, text="分辨率: ", font=("微软雅黑", 10)).grid(row=0, column=0, sticky=tk.W, pady=3, padx=5)
        self.resolution_var = tk.StringVar(value=self.config["resolution"])
        ttk.Entry(video_frame, textvariable=self.resolution_var, width=25, font=("微软雅黑", 10)).grid(row=0, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(video_frame, text="（格式: 宽度:高度）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=0, column=2, sticky=tk.W, pady=3)
        
        ttk.Label(video_frame, text="帧率: ", font=("微软雅黑", 10)).grid(row=1, column=0, sticky=tk.W, pady=3, padx=5)
        self.fps_var = tk.StringVar(value=str(self.config["fps"]))
        ttk.Entry(video_frame, textvariable=self.fps_var, width=25, font=("微软雅黑", 10)).grid(row=1, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(video_frame, text="（推荐: 30）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=1, column=2, sticky=tk.W, pady=3)
        
        ttk.Label(video_frame, text="码率: ", font=("微软雅黑", 10)).grid(row=2, column=0, sticky=tk.W, pady=3, padx=5)
        self.bitrate_var = tk.StringVar(value=self.config["bitrate"])
        ttk.Entry(video_frame, textvariable=self.bitrate_var, width=25, font=("微软雅黑", 10)).grid(row=2, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(video_frame, text="（例如: 5M）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=2, column=2, sticky=tk.W, pady=3)
        
        ttk.Label(video_frame, text="编码器: ", font=("微软雅黑", 10)).grid(row=3, column=0, sticky=tk.W, pady=3, padx=5)
        self.encoder_var = tk.StringVar(value=self.config["encoder"])
        ttk.Entry(video_frame, textvariable=self.encoder_var, width=25, font=("微软雅黑", 10)).grid(row=3, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(video_frame, text="（推荐: libx264）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=3, column=2, sticky=tk.W, pady=3)
        
        ttk.Label(video_frame, text="CRF值: ", font=("微软雅黑", 10)).grid(row=4, column=0, sticky=tk.W, pady=3, padx=5)
        self.crf_var = tk.StringVar(value=str(self.config["crf"]))
        ttk.Entry(video_frame, textvariable=self.crf_var, width=25, font=("微软雅黑", 10)).grid(row=4, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(video_frame, text="（18-28，值越小质量越好）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=4, column=2, sticky=tk.W, pady=3)
        
        ttk.Label(video_frame, text="预设: ", font=("微软雅黑", 10)).grid(row=5, column=0, sticky=tk.W, pady=3, padx=5)
        self.preset_var = tk.StringVar(value=self.config["preset"])
        preset_combobox = ttk.Combobox(video_frame, textvariable=self.preset_var, values=["ultrafast", "superfast", "veryfast", "faster", "fast", "medium", "slow", "slower", "veryslow"], width=23, font=("微软雅黑", 10))
        preset_combobox.grid(row=5, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(video_frame, text="（medium平衡速度和质量）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=5, column=2, sticky=tk.W, pady=3)
        
        # 音频参数
        audio_frame = ttk.LabelFrame(config_frame, text="音频参数", padding="15", relief=tk.GROOVE)
        audio_frame.pack(fill=tk.X, pady=8)
        
        ttk.Label(audio_frame, text="音频编码器: ", font=("微软雅黑", 10)).grid(row=0, column=0, sticky=tk.W, pady=3, padx=5)
        self.audio_encoder_var = tk.StringVar(value=self.config["audio_encoder"])
        ttk.Entry(audio_frame, textvariable=self.audio_encoder_var, width=25, font=("微软雅黑", 10)).grid(row=0, column=1, sticky=tk.W, pady=3, padx=5)
        ttk.Label(audio_frame, text="（推荐: aac）", font=("微软雅黑", 9, "italic"), foreground="#999999").grid(row=0, column=2, sticky=tk.W, pady=3)
        
        # 保存按钮
        button_frame = ttk.Frame(config_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        style = ttk.Style()
        style.configure("Save.TButton", foreground="#FFFFFF", background="#27AE60", font=("微软雅黑", 10, "bold"))
        style.map("Save.TButton", foreground=[("pressed", "#FFFFFF"), ("active", "#FFFFFF")], background=[("pressed", "#229954"), ("active", "#2ECC71")])
        
        self.save_config_button = ttk.Button(button_frame, text="保存配置", command=self.save_config, style="Save.TButton", width=15)
        self.save_config_button.pack(side=tk.LEFT, padx=10)
    
    def setup_log_tab(self):
        """设置日志界面"""
        log_frame = ttk.Frame(self.log_tab, padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)
        
        # 日志文件列表
        log_list_frame = ttk.LabelFrame(log_frame, text="日志文件", padding="15", relief=tk.GROOVE)
        log_list_frame.pack(fill=tk.X, pady=8)
        
        self.log_files_var = tk.StringVar()
        self.log_files_listbox = tk.Listbox(log_list_frame, listvariable=self.log_files_var, height=6, font=("微软雅黑", 9), bg="#F8F9FA", fg="#333333")
        self.log_files_listbox.pack(fill=tk.X, side=tk.LEFT, expand=True, padx=5)
        
        scrollbar = ttk.Scrollbar(log_list_frame, orient=tk.VERTICAL, command=self.log_files_listbox.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=5)
        self.log_files_listbox.config(yscrollcommand=scrollbar.set)
        
        self.log_files_listbox.bind("<<ListboxSelect>>", self.load_log_file)
        
        # 日志内容
        log_content_frame = ttk.LabelFrame(log_frame, text="日志内容", padding="10", relief=tk.GROOVE)
        log_content_frame.pack(fill=tk.BOTH, expand=True, pady=8)
        
        self.log_content_text = scrolledtext.ScrolledText(log_content_frame, height=22, wrap=tk.WORD, font=("Consolas", 9), bg="#F8F9FA", fg="#333333")
        self.log_content_text.pack(fill=tk.BOTH, expand=True)
        
        # 按钮框架
        button_frame = ttk.Frame(log_frame)
        button_frame.pack(fill=tk.X, pady=8)
        
        # 刷新日志按钮
        style = ttk.Style()
        style.configure("Refresh.TButton", font=("微软雅黑", 10))
        
        self.refresh_log_button = ttk.Button(button_frame, text="刷新日志列表", command=self.refresh_log_list, style="Refresh.TButton", width=15)
        self.refresh_log_button.pack(side=tk.LEFT, padx=5)
        
        # 清空日志按钮
        self.clear_log_button = ttk.Button(button_frame, text="清空日志内容", command=self.clear_log_content, style="Refresh.TButton", width=15)
        self.clear_log_button.pack(side=tk.LEFT, padx=5)
        
        # 初始加载日志列表
        self.refresh_log_list()
    
    def check_directories(self):
        """检查目录结构"""
        directories = ["原始素材", "预处理素材", "成品素材", "日志"]
        for dir_name in directories:
            if not os.path.exists(dir_name):
                os.makedirs(dir_name)
                self.log(f"创建目录: {dir_name}")
    
    def check_ffmpeg(self):
        """检查FFmpeg是否安装"""
        # 尝试多个可能的FFmpeg路径
        ffmpeg_paths = [
            "ffmpeg",  # 环境变量中的ffmpeg
            "C:\\ffmpeg\\bin\\ffmpeg.exe",  # 常见安装路径
            "C:\\Program Files\\ffmpeg\\bin\\ffmpeg.exe",  # 常见安装路径
            "D:\\ffmpeg\\bin\\ffmpeg.exe",  # 常见安装路径
            "D:\\Program Files\\ffmpeg\\bin\\ffmpeg.exe"  # 常见安装路径
        ]
        
        for ffmpeg_path in ffmpeg_paths:
            try:
                result = subprocess.run([ffmpeg_path, "-version"], capture_output=True, text=True, encoding="utf-8", timeout=5)
                if result.returncode == 0:
                    self.ffmpeg_path = ffmpeg_path
                    self.log(f"FFmpeg 已安装: {ffmpeg_path}")
                    return True
            except Exception:
                pass
        
        self.log("FFmpeg 未安装或无法访问")
        messagebox.showwarning("警告", "FFmpeg 未安装或无法访问，请先安装FFmpeg并添加到环境变量")
        return False
    
    def browse_input_dir(self):
        """浏览输入目录"""
        dir_path = filedialog.askdirectory(title="选择原始素材目录")
        if dir_path:
            self.input_dir_var.set(dir_path)
            self.config["input_dir"] = dir_path
    
    def browse_output_dir(self):
        """浏览输出目录"""
        dir_path = filedialog.askdirectory(title="选择成品素材目录")
        if dir_path:
            self.output_dir_var.set(dir_path)
            self.config["output_dir"] = dir_path
    
    def start_process(self):
        """开始处理"""
        # 检查输入目录
        input_dir = self.input_dir_var.get()
        if not os.path.exists(input_dir):
            messagebox.showerror("错误", "原始素材目录不存在")
            return
        
        # 检查输入文件
        videos = [f for f in os.listdir(input_dir) if f.endswith(".mp4")]
        if not videos:
            messagebox.showerror("错误", "原始素材目录中没有MP4文件")
            return
        
        # 检查是否已经有转换的文件存在
        output_dir = self.output_dir_var.get()
        if not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)
        
        # 检查是否有已存在的文件
        existing_files = []
        for video in videos:
            output_path = os.path.join(output_dir, video)
            if os.path.exists(output_path):
                existing_files.append(video)
        
        # 如果有已存在的文件，让用户选择
        videos_to_process = videos  # 默认处理所有文件
        
        if existing_files:
            import tkinter.messagebox as messagebox
            msg = f"成品素材目录中已经存在 {len(existing_files)} 个文件\n\n是否重新处理所有文件？\n\n选择'是'：重新处理所有文件（包括已存在的）\n选择'否'：只处理剩余的新文件（跳过已存在的）"
            
            # 使用askyesno对话框
            result = messagebox.askyesno("提示", msg)
            
            if not result:
                # 用户选择只处理剩余的新文件
                videos_to_process = []
                for video in videos:
                    output_path = os.path.join(output_dir, video)
                    if not os.path.exists(output_path):
                        videos_to_process.append(video)
                
                # 检查是否有文件需要处理
                if not videos_to_process:
                    messagebox.showerror("提示", "所有文件都已经处理过了")
                    return
                
                # 显示处理信息
                self.log(f"跳过已存在的文件：{len(existing_files)} 个")
                for file in existing_files:
                    self.log(f"- {file}")
                self.log(f"开始处理 {len(videos_to_process)} 个新视频")
            else:
                # 用户选择重新处理所有文件
                self.log(f"重新处理所有文件，包括 {len(existing_files)} 个已存在的文件")
        else:
            # 没有已存在的文件，处理所有文件
            self.log(f"开始处理 {len(videos)} 个视频")
        
        # 更新要处理的视频列表
        videos = videos_to_process
        total = len(videos)
        
        # 重置停止标志
        self.stop_flag = False
        
        # 更新状态
        self.status_var.set("处理中...")
        self.process_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        # 开始处理线程
        self.process_thread = threading.Thread(target=self.process_videos, args=(input_dir, videos))
        self.process_thread.daemon = True
        self.process_thread.start()
    
    def stop_process(self):
        """停止处理"""
        # 设置停止标志
        self.stop_flag = True
        self.status_var.set("停止中...")
        
        # 禁用按钮
        self.stop_button.config(state=tk.DISABLED)
        
        # 等待线程结束
        if self.process_thread and self.process_thread.is_alive():
            self.process_thread.join(timeout=5)  # 5秒超时
        
        # 更新状态
        self.status_var.set("已停止")
        self.process_button.config(state=tk.NORMAL)
    
    def process_videos(self, input_dir, videos):
        """处理视频"""
        try:
            # 测试模式
            if self.test_mode_var.get():
                videos = videos[:3]
                self.log("测试模式: 只处理前3个视频")
            
            total = len(videos)
            self.log(f"开始处理 {total} 个视频")
            
            for i, video_name in enumerate(videos, 1):
                # 检查是否需要停止
                if self.stop_flag:
                    self.log("处理已停止")
                    break
                
                self.log(f"处理视频 {i}/{total}: {video_name}")
                
                # 更新进度
                progress = (i / total) * 100
                self.progress_var.set(progress)
                self.status_var.set(f"处理中... {i}/{total}")
                
                # 生成输出文件名（保持原始文件名）
                output_name = video_name
                output_path = os.path.join(self.output_dir_var.get(), output_name)
                input_path = os.path.join(input_dir, video_name)
                
                # 生成随机参数（不改变语速，只调整音调和音量）
                import random
                scale_factor = 0.99 + random.randint(0, 2) / 100
                x_offset = random.randint(-2, 2)
                y_offset = random.randint(-2, 2)
                brightness = -2 + random.randint(0, 4)
                speed = 1.0  # 保持语速不变
                # pitch参数范围：0.99-1.01（1表示原始音高）
                pitch = 0.99 + random.randint(0, 2) / 100
                # 音量调整范围：0.98-1.02
                volume = 0.98 + random.randint(0, 4) / 100
                
                # 首先获取输入视频的分辨率（兼容旧版FFmpeg）
                probe_cmd = [
                    self.ffmpeg_path,
                    "-i", input_path
                ]
                
                probe_result = subprocess.run(probe_cmd, capture_output=True, text=True, encoding="utf-8")
                input_width, input_height = 1080, 1920  # 默认值
                
                try:
                    import re
                    # 从输出中解析分辨率
                    if probe_result.stderr:
                        # 改进的正则表达式，匹配视频流信息中的分辨率
                        match = re.search(r'Video:.*?,\s*(\d+)x(\d+)(?:\s*\[|$)', probe_result.stderr)
                        if match:
                            input_width = int(match.group(1))
                            input_height = int(match.group(2))
                            self.log(f"输入视频分辨率: {input_width}x{input_height}")
                        else:
                            # 备选方案：查找1440x1080等常见模式
                            match = re.search(r'(\d+)x(\d+)\s+\[SAR', probe_result.stderr)
                            if match:
                                input_width = int(match.group(1))
                                input_height = int(match.group(2))
                                self.log(f"输入视频分辨率: {input_width}x{input_height}")
                            else:
                                self.log("无法获取输入视频分辨率，使用默认值")
                    else:
                        self.log("无法获取输入视频分辨率，使用默认值")
                except Exception as e:
                    self.log(f"获取分辨率失败: {e}")
                
                # 保持原始视频的分辨率和方向
                output_width, output_height = input_width, input_height
                
                # 计算缩放参数
                scale_factor = 0.99 + random.randint(0, 2) / 100  # 0.99-1.01
                
                # 计算缩放后的尺寸（确保是偶数）
                scaled_width = int(input_width * scale_factor)
                scaled_height = int(input_height * scale_factor)
                
                # 确保宽度和高度都是偶数（H.264编码器要求）
                scaled_width = scaled_width if scaled_width % 2 == 0 else scaled_width + 1
                scaled_height = scaled_height if scaled_height % 2 == 0 else scaled_height + 1
                
                # 确保填充尺寸不小于原始输入尺寸且为偶数
                pad_width = max(input_width, scaled_width + 4)
                pad_height = max(input_height, scaled_height + 4)
                
                # 确保填充尺寸也是偶数
                pad_width = pad_width if pad_width % 2 == 0 else pad_width + 1
                pad_height = pad_height if pad_height % 2 == 0 else pad_height + 1
                
                # 计算居中偏移（确保是整数）
                base_x_offset = (pad_width - scaled_width) // 2
                base_y_offset = (pad_height - scaled_height) // 2
                x_offset = max(0, base_x_offset + random.randint(-1, 1))  # 确保不为负数
                y_offset = max(0, base_y_offset + random.randint(-1, 1))  # 确保不为负数
                
                # 检查FFmpeg是否支持rubberband滤镜
                has_rubberband = False
                try:
                    probe_cmd = [self.ffmpeg_path, "-filters"]
                    probe_result = subprocess.run(probe_cmd, capture_output=True, text=True, encoding="utf-8")
                    has_rubberband = "rubberband" in probe_result.stdout
                except:
                    pass
                
                # 构建FFmpeg命令
                ffmpeg_cmd = [
                    self.ffmpeg_path,
                    "-i", input_path,
                    "-vf", f"scale={scaled_width}:{scaled_height},pad={pad_width}:{pad_height}:{x_offset}:{y_offset},eq=brightness={brightness/100}"
                ]
                
                if has_rubberband:
                    # 使用rubberband实现变调，保持语速不变
                    ffmpeg_cmd.extend(["-filter_complex", f"[0:a]rubberband=tempo=1.0:pitch={pitch},volume={volume}"])
                else:
                    # 备选方案：只调整音量，保持音频不变（确保字幕同步）
                    ffmpeg_cmd.extend(["-filter_complex", f"[0:a]volume={volume}"])
                
                ffmpeg_cmd.extend([
                    "-c:v", "libx264",
                    "-preset", "medium",
                    "-crf", "23",
                    "-c:a", "aac",
                    "-b:a", "128k",
                    "-r", "30",
                    "-b:v", "5M",
                    "-y",
                    output_path
                ])
                
                # 执行命令
                self.log(f"执行命令: {' '.join(ffmpeg_cmd)}")
                result = subprocess.run(ffmpeg_cmd, capture_output=True, text=True, encoding="utf-8")
                
                if result.returncode == 0:
                    self.log(f"处理成功: {output_name}")
                else:
                    error_msg = result.stderr if result.stderr else "无错误输出"
                    stdout_msg = result.stdout if result.stdout else "无标准输出"
                    self.log(f"处理失败，返回码: {result.returncode}")
                    self.log(f"错误输出: {error_msg}")
                    self.log(f"标准输出: {stdout_msg}")
                
                # 记录日志
                self.log_to_file(video_name, output_name, scale_factor, x_offset, y_offset, brightness, speed)
                
                # 防止过快处理
                time.sleep(1)
            
            # 处理完成
            self.log("处理完成")
            self.status_var.set("处理完成")
            messagebox.showinfo("信息", "视频处理完成")
            
        except Exception as e:
            self.log(f"处理失败: {e}")
            self.status_var.set("处理失败")
            messagebox.showerror("错误", f"处理失败: {e}")
        finally:
            # 重置状态
            self.process_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.progress_var.set(0)
    
    def log_to_file(self, input_name, output_name, scale_factor, x_offset, y_offset, brightness, speed):
        """记录处理日志"""
        log_file = os.path.join("日志", f"process_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
        
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"输入文件: {input_name}\n")
            f.write(f"输出文件: {output_name}\n")
            f.write(f"缩放因子: {scale_factor}\n")
            f.write(f"位移: ({x_offset}, {y_offset})\n")
            f.write(f"亮度调整: {brightness}%\n")
            f.write(f"音频速度: {speed}\n")
            f.write("\n")
    
    def log(self, message):
        """记录日志"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
    
    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)
    
    def save_config(self):
        """保存配置"""
        try:
            # 更新配置
            self.config.update({
                "resolution": self.resolution_var.get(),
                "fps": int(self.fps_var.get()),
                "bitrate": self.bitrate_var.get(),
                "encoder": self.encoder_var.get(),
                "audio_encoder": self.audio_encoder_var.get(),
                "crf": int(self.crf_var.get()),
                "preset": self.preset_var.get()
            })
            
            # 保存到文件
            with open("config.json", "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
            
            self.log("配置保存成功")
            messagebox.showinfo("信息", "配置保存成功")
        except Exception as e:
            self.log(f"保存配置失败: {e}")
            messagebox.showerror("错误", f"保存配置失败: {e}")
    
    def refresh_log_list(self):
        """刷新日志列表"""
        try:
            log_dir = "日志"
            if os.path.exists(log_dir):
                log_files = [f for f in os.listdir(log_dir) if f.endswith(".log")]
                log_files.sort(reverse=True)  # 按时间倒序
                self.log_files_var.set(log_files)
        except Exception as e:
            self.log(f"刷新日志列表失败: {e}")
    
    def load_log_file(self, event):
        """加载日志文件"""
        try:
            selection = self.log_files_listbox.curselection()
            if selection:
                index = selection[0]
                log_file = self.log_files_listbox.get(index)
                log_path = os.path.join("日志", log_file)
                
                with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                
                self.log_content_text.delete(1.0, tk.END)
                self.log_content_text.insert(tk.END, content)
        except Exception as e:
            self.log(f"加载日志文件失败: {e}")
    
    def clear_log_content(self):
        """清空日志内容"""
        self.log_content_text.delete(1.0, tk.END)
        self.log_content_text.insert(tk.END, "日志内容已清空\n")
    
    def setup_about_tab(self):
        """设置关于界面"""
        about_frame = ttk.Frame(self.about_tab, padding="20")
        about_frame.pack(fill=tk.BOTH, expand=True)
        
        # 标题
        title_label = ttk.Label(about_frame, text="视频去重工具", font=("微软雅黑", 16, "bold"))
        title_label.pack(pady=15)
        
        # 版本信息
        version_label = ttk.Label(about_frame, text="版本: 1.0.0", font=("微软雅黑", 11))
        version_label.pack(pady=5)
        
        # 功能介绍
        intro_frame = ttk.LabelFrame(about_frame, text="功能介绍", padding="15", relief=tk.GROOVE)
        intro_frame.pack(fill=tk.X, pady=10)
        
        intro_text = """
        本工具用于视频去重处理，通过以下方式对视频进行多维度改造：
        
        1. 视频特征：轻微缩放、位移、亮度调整
        2. 音频特征：调整音高和音量（保持语速不变）
        3. 文件特征：修改文件指纹
        
        处理后的视频保持原始内容不变，仅做最小必要改动以避免重复检测。
        """
        intro_label = ttk.Label(intro_frame, text=intro_text, font=("微软雅黑", 10), justify=tk.LEFT, wraplength=500)
        intro_label.pack(anchor=tk.W)
        
        # 技术说明
        tech_frame = ttk.LabelFrame(about_frame, text="技术说明", padding="15", relief=tk.GROOVE)
        tech_frame.pack(fill=tk.X, pady=10)
        
        tech_text = """
        核心技术：
        - 使用FFmpeg进行视频和音频处理
        - 使用rubberband滤镜保持音频同步
        - 多维度特征改造，最小改动原则
        - 批量处理和进度跟踪
        
        依赖项：
        - Python 3.10+
        - FFmpeg 6.0+
        - Tkinter（UI界面）
        """
        tech_label = ttk.Label(tech_frame, text=tech_text, font=("微软雅黑", 10), justify=tk.LEFT, wraplength=500)
        tech_label.pack(anchor=tk.W)
        
        # 版权信息
        copyright_label = ttk.Label(about_frame, text="© 2026 视频去重工具", font=("微软雅黑", 10, "italic"), foreground="#666666")
        copyright_label.pack(pady=20)

if __name__ == "__main__":
    # 设置中文编码
    if os.name == 'nt':
        os.system('chcp 65001')
    
    # 创建主窗口
    root = tk.Tk()
    
    # 设置样式
    style = ttk.Style()
    if 'clam' in style.theme_names():
        style.theme_use('clam')
    
    # 创建应用
    app = VideoProcessUI(root)
    
    # 运行主循环
    root.mainloop()
