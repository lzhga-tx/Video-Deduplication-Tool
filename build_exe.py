#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
打包脚本 - 将视频去重功能打包成EXE文件
功能：使用PyInstaller打包，包含Python解释器和FFmpeg
作者：Trae AI Assistant
日期：2026-01-14
"""

import os
import sys
import shutil
import subprocess
from datetime import datetime

class ExeBuilder:
    def __init__(self):
        self.project_root = os.path.dirname(os.path.abspath(__file__))
        self.dist_dir = os.path.join(self.project_root, "dist")
        self.build_dir = os.path.join(self.project_root, "build")
        self.ffmpeg_dir = os.path.join(self.project_root, "ffmpeg")
        self.ffmpeg_exe = os.path.join(self.ffmpeg_dir, "bin", "ffmpeg.exe")
        
    def check_pyinstaller(self):
        """检查PyInstaller是否安装"""
        try:
            subprocess.run(["pyinstaller", "--version"], capture_output=True, text=True, check=True)
            print("✓ PyInstaller 已安装")
            return True
        except (subprocess.SubprocessError, FileNotFoundError):
            print("✗ PyInstaller 未安装，正在安装...")
            try:
                subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)
                print("✓ PyInstaller 安装成功")
                return True
            except subprocess.SubprocessError:
                print("✗ PyInstaller 安装失败")
                return False
    
    def check_ffmpeg(self):
        """检查FFmpeg是否存在"""
        if os.path.exists(self.ffmpeg_exe):
            print("✓ FFmpeg 已存在")
            return True
        else:
            print("✗ FFmpeg 未找到，正在下载...")
            # 这里可以添加下载FFmpeg的代码
            # 由于网络环境差异，建议用户手动下载并解压到指定目录
            print("请手动下载FFmpeg并解压到以下目录:")
            print(f"{self.ffmpeg_dir}")
            print("下载地址: https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip")
            return False
    
    def create_spec_file(self):
        """创建PyInstaller spec文件"""
        # 处理路径中的反斜杠，转换为双反斜杠
        project_root_escaped = self.project_root.replace('\\', '\\\\')
        
        spec_content = """
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

added_files = [
    ('batch_process.ps1', '.'),
    ('modify_md5.ps1', '.'),
    ('visual_modify.ps1', '.'),
    ('audio_modify.ps1', '.'),
    ('convert_to_vertical.py', '.'),
    ('ffmpeg', 'ffmpeg'),
]

a = Analysis(['video_process_ui.py'],
             pathex=['{project_root}'],
             binaries=[],
             datas=added_files,
             hiddenimports=[],
             hookspath=[],
             hooksconfig={},
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [],
          name='视频去重工具',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=False,
          disable_windowed_traceback=False,
          target_arch=None,
          codesign_identity=None,
          entitlements_file=None)

# 创建目录结构
import os
os.makedirs('原始素材', exist_ok=True)
os.makedirs('预处理素材', exist_ok=True)
os.makedirs('成品素材', exist_ok=True)
os.makedirs('日志', exist_ok=True)
""".replace('{project_root}', project_root_escaped)
        
        spec_path = os.path.join(self.project_root, "video_process_ui.spec")
        with open(spec_path, 'w', encoding='utf-8') as f:
            f.write(spec_content)
        print(f"✓ 创建spec文件: {spec_path}")
        return spec_path
    
    def build_exe(self):
        """构建EXE文件"""
        # 检查依赖
        if not self.check_pyinstaller():
            return False
        
        if not self.check_ffmpeg():
            return False
        
        # 创建spec文件
        spec_path = self.create_spec_file()
        
        # 清理旧的构建文件
        for dir_name in [self.dist_dir, self.build_dir]:
            if os.path.exists(dir_name):
                shutil.rmtree(dir_name)
                print(f"✓ 清理旧的构建目录: {dir_name}")
        
        # 运行PyInstaller
        print("\n开始构建EXE文件...")
        try:
            # 使用Python模块的方式运行PyInstaller
            subprocess.run([sys.executable, "-m", "PyInstaller", spec_path, "--noconfirm"], check=True)
            print("✓ EXE文件构建成功")
            
            # 复制必要的文件到dist目录
            self.copy_files()
            
            # 创建使用说明
            self.create_readme()
            
            print("\n" + "=" * 60)
            print("打包完成！")
            print(f"输出目录: {self.dist_dir}")
            print(f"使用说明: {self.dist_dir}\使用说明.txt")
            print("=" * 60)
            return True
        except subprocess.SubprocessError as e:
            print(f"✗ EXE文件构建失败: {e}")
            return False
    
    def copy_files(self):
        """复制必要的文件到dist目录"""
        dist_app_dir = os.path.join(self.dist_dir, "视频去重工具")
        
        # 确保目录存在
        if not os.path.exists(dist_app_dir):
            os.makedirs(dist_app_dir)
        
        # 复制脚本文件
        script_files = [
            "batch_process.ps1",
            "modify_md5.ps1",
            "visual_modify.ps1",
            "audio_modify.ps1",
            "convert_to_vertical.py"
        ]
        
        for script_file in script_files:
            src = os.path.join(self.project_root, script_file)
            dst = os.path.join(dist_app_dir, script_file)
            if os.path.exists(src):
                shutil.copy2(src, dst)
                print(f"✓ 复制文件: {script_file}")
        
        # 复制FFmpeg
        if os.path.exists(self.ffmpeg_dir):
            dst_ffmpeg_dir = os.path.join(dist_app_dir, "ffmpeg")
            shutil.copytree(self.ffmpeg_dir, dst_ffmpeg_dir)
            print("✓ 复制FFmpeg")
    
    def create_readme(self):
        """创建使用说明文件"""
        readme_content = """
视频去重工具使用说明
===================

一、功能介绍
- 批量视频去重处理
- 多维度改造（文件指纹+视觉+音频）
- 保持音频与字幕同步
- 支持横屏转竖屏

二、使用方法
1. 启动软件：双击 "视频去重工具.exe"
2. 添加视频：将视频文件放入 "原始素材" 目录
3. 开始处理：点击 "开始处理" 按钮
4. 查看结果：处理后的视频保存在 "成品素材" 目录

三、目录结构
- 原始素材：存放待处理的视频文件
- 预处理素材：存放中间处理结果
- 成品素材：存放处理完成的视频文件
- 日志：存放处理日志
- ffmpeg：FFmpeg可执行文件

四、注意事项
1. 首次运行会自动创建必要的目录结构
2. 处理过程中会保持原始文件名不变
3. 音频处理会保持语速不变，只调整音调和音量
4. 处理参数采用最小改动原则，确保视频质量

五、常见问题
1. FFmpeg未找到：请确保ffmpeg目录存在且包含ffmpeg.exe
2. 处理失败：检查视频文件是否损坏，或尝试重启软件
3. 音频与字幕不同步：软件已优化处理逻辑，确保同步

六、技术参数
- 视觉改造：0.99-1.01倍缩放，-2到2像素位移，±2%亮度调整
- 音频改造：保持语速不变，0.99-1.01倍音高调整，0.98-1.02倍音量调整
- 文件指纹：重新编码+裁剪1帧，确保MD5值不同

七、联系方式
如有问题，请联系技术支持
"""
        
        readme_path = os.path.join(self.dist_dir, "使用说明.txt")
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(readme_content)
        print("✓ 创建使用说明文件")

if __name__ == "__main__":
    builder = ExeBuilder()
    builder.build_exe()
