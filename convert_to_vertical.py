#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
横屏转竖屏视频转换工具
功能：将横屏视频转换为竖屏（1080x1920），视频内容居中，上下添加模糊背景
作者：Trae AI Assistant
日期：2026-01-14
"""

import os
import subprocess
import argparse
from datetime import datetime

class VerticalConverter:
    def __init__(self, input_dir, output_dir, ffmpeg_path=None):
        """初始化转换器"""
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.ffmpeg_path = ffmpeg_path or "ffmpeg"
        
        # 确保输出目录存在
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        # 检查FFmpeg
        self.check_ffmpeg()
    
    def check_ffmpeg(self):
        """检查FFmpeg是否可用"""
        try:
            result = subprocess.run(
                [self.ffmpeg_path, "-version"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0:
                print("✓ FFmpeg 已安装并可用")
                return True
            else:
                print("✗ FFmpeg 未安装或无法访问")
                return False
        except Exception as e:
            print(f"✗ 检查FFmpeg失败: {e}")
            return False
    
    def get_video_info(self, video_path):
        """获取视频信息（兼容旧版FFmpeg）"""
        cmd = [
            self.ffmpeg_path,
            "-i", video_path
        ]
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=10
            )
            
            # 从输出中解析分辨率
            import re
            match = re.search(r'Video:\s.*?\s(\d+)x(\d+)', result.stderr)
            if match:
                width = int(match.group(1))
                height = int(match.group(2))
                return width, height
        except Exception as e:
            print(f"获取视频信息失败: {e}")
        
        return None, None
    
    def convert_to_vertical(self, input_path, output_path):
        """将横屏视频转换为竖屏"""
        # 获取视频信息
        width, height = self.get_video_info(input_path)
        if not width or not height:
            print(f"✗ 无法获取视频信息: {os.path.basename(input_path)}")
            return False
        
        print(f"处理视频: {os.path.basename(input_path)} ({width}x{height})")
        
        # 目标竖屏分辨率
        target_width = 1080
        target_height = 1920
        
        # 计算缩放比例
        if width > height:
            # 横屏视频
            scale_factor = target_width / width
            new_height = int(height * scale_factor)
            
            # 确保高度是偶数
            if new_height % 2 != 0:
                new_height += 1
            
            # 计算上下填充高度
            pad_height = (target_height - new_height) // 2
            
            # 确保总高度正确
            if (new_height + 2 * pad_height) != target_height:
                pad_height += 1
        else:
            # 竖屏视频，直接缩放
            scale_factor = target_width / width
            new_height = int(height * scale_factor)
            
            if new_height > target_height:
                # 如果高度超过目标，按高度缩放
                scale_factor = target_height / height
                new_width = int(width * scale_factor)
                
                # 确保宽度是偶数
                if new_width % 2 != 0:
                    new_width += 1
                
                pad_width = (target_width - new_width) // 2
                
                # FFmpeg命令（竖屏视频处理）
                cmd = [
                    self.ffmpeg_path,
                    "-i", input_path,
                    "-vf", f"scale={new_width}:{target_height},pad={target_width}:{target_height}:{pad_width}:0",
                    "-c:v", "libx264",
                    "-preset", "medium",
                    "-crf", "23",
                    "-c:a", "aac",
                    "-b:a", "128k",
                    "-y",
                    output_path
                ]
            else:
                # 高度不足，添加上下填充
                pad_height = (target_height - new_height) // 2
                
                # FFmpeg命令（竖屏视频处理）
                cmd = [
                    self.ffmpeg_path,
                    "-i", input_path,
                    "-vf", f"scale={target_width}:{new_height},pad={target_width}:{target_height}:0:{pad_height}",
                    "-c:v", "libx264",
                    "-preset", "medium",
                    "-crf", "23",
                    "-c:a", "aac",
                    "-b:a", "128k",
                    "-y",
                    output_path
                ]
            
            # 执行命令
            try:
                print(f"执行转换: {os.path.basename(input_path)} -> {os.path.basename(output_path)}")
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=600  # 10分钟超时
                )
                if result.returncode == 0:
                    print(f"✓ 转换成功: {os.path.basename(output_path)}")
                    return True
                else:
                    print(f"✗ 转换失败: {result.stderr}")
                    return False
            except Exception as e:
                print(f"✗ 转换过程中出错: {e}")
                return False
        
        # 构建FFmpeg命令（横屏视频处理，添加模糊背景）
        cmd = [
            self.ffmpeg_path,
            "-i", input_path,
            "-filter_complex", (
                f"[0:v]scale={target_width}:{new_height}[scaled];"
                f"[0:v]scale={target_width}:{target_height},blur=10[bg];"
                f"[bg][scaled]overlay=0:{pad_height}[out]"
            ),
            "-map", "[out]",
            "-map", "0:a",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", "23",
            "-c:a", "aac",
            "-b:a", "128k",
            "-y",
            output_path
        ]
        
        # 执行命令
        try:
            print(f"执行转换: {os.path.basename(input_path)} -> {os.path.basename(output_path)}")
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=600  # 10分钟超时
            )
            if result.returncode == 0:
                print(f"✓ 转换成功: {os.path.basename(output_path)}")
                return True
            else:
                print(f"✗ 转换失败: {result.stderr}")
                return False
        except Exception as e:
            print(f"✗ 转换过程中出错: {e}")
            return False
    
    def batch_convert(self):
        """批量转换目录中的所有视频"""
        # 获取所有视频文件
        video_extensions = [".mp4", ".mov", ".avi", ".mkv", ".wmv"]
        videos = []
        
        for root, dirs, files in os.walk(self.input_dir):
            for file in files:
                if any(file.lower().endswith(ext) for ext in video_extensions):
                    videos.append(os.path.join(root, file))
        
        if not videos:
            print("✗ 未找到视频文件")
            return
        
        print(f"找到 {len(videos)} 个视频文件")
        print("=" * 60)
        
        # 批量转换
        success_count = 0
        fail_count = 0
        
        for i, video_path in enumerate(videos, 1):
            print(f"\n[{i}/{len(videos)}]")
            
            # 生成输出文件名（保持原始文件名）
            output_name = os.path.basename(video_path)
            output_path = os.path.join(self.output_dir, output_name)
            
            # 转换视频
            if self.convert_to_vertical(video_path, output_path):
                success_count += 1
            else:
                fail_count += 1
            
            print("-" * 60)
        
        # 输出统计
        print("\n" + "=" * 60)
        print(f"转换完成！")
        print(f"成功: {success_count}")
        print(f"失败: {fail_count}")
        print(f"总处理: {len(videos)}")
        print(f"输出目录: {self.output_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="横屏转竖屏视频转换工具")
    parser.add_argument(
        "-i", "--input",
        default="原始素材",
        help="输入视频目录 (默认: 原始素材)"
    )
    parser.add_argument(
        "-o", "--output",
        default="竖屏素材",
        help="输出视频目录 (默认: 竖屏素材)"
    )
    parser.add_argument(
        "-f", "--ffmpeg",
        help="FFmpeg可执行文件路径 (默认: 使用环境变量中的ffmpeg)"
    )
    
    args = parser.parse_args()
    
    print("横屏转竖屏视频转换工具")
    print("=" * 60)
    print(f"输入目录: {args.input}")
    print(f"输出目录: {args.output}")
    if args.ffmpeg:
        print(f"FFmpeg路径: {args.ffmpeg}")
    print("=" * 60)
    
    # 初始化转换器
    converter = VerticalConverter(
        input_dir=args.input,
        output_dir=args.output,
        ffmpeg_path=args.ffmpeg
    )
    
    # 批量转换
    converter.batch_convert()
