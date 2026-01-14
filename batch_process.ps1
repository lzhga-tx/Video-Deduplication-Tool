#!/usr/bin/env powershell

# 批量视频去重处理脚本
# 功能：多维度改造视频（文件指纹+视觉+音频+文本）
# 作者：Trae AI Assistant
# 日期：2026-01-14

# 配置参数
$config = @{
    "input_dir" = "原始素材"
    "preprocess_dir" = "预处理素材"
    "output_dir" = "成品素材"
    "log_dir" = "日志"
    "resolution" = "1080:1920"
    "fps" = 30
    "bitrate" = "5M"
    "encoder" = "libx264"
    "audio_encoder" = "aac"
    "crf" = 23
    "preset" = "medium"
}

# 创建目录
foreach ($dir in $config.input_dir, $config.preprocess_dir, $config.output_dir, $config.log_dir) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
}

# 创建日志文件
$log_file = Join-Path $config.log_dir ("process_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log")
"===== 批量视频去重处理日志 =====" | Out-File -FilePath $log_file -Append
"开始时间: $(Get-Date)" | Out-File -FilePath $log_file -Append
"配置参数: $(ConvertTo-Json $config)" | Out-File -FilePath $log_file -Append

# 检查FFmpeg是否安装
function Test-FFmpeg {
    try {
        ffmpeg -version | Out-Null
        return $true
    } catch {
        return $false
    }
}

# 检查FFmpeg是否支持rubberband滤镜
function Test-Rubberband {
    try {
        $result = ffmpeg -filters 2>&1 | Select-String "rubberband"
        return $result -ne $null
    } catch {
        return $false
    }
}

if (-not (Test-FFmpeg)) {
    Write-Host "错误: 未找到FFmpeg，请先安装FFmpeg并添加到环境变量" -ForegroundColor Red
    exit 1
}

# 计算文件MD5
function Get-FileMD5($file_path) {
    if ($IsWindows) {
        return (CertUtil -hashfile $file_path MD5 | Select-Object -Skip 1 | Select-Object -First 1).Trim()
    } else {
        return (md5sum $file_path | ForEach-Object { $_ -split ' ' } | Select-Object -First 1)
    }
}

# 批量处理函数
function Process-Videos {
    param(
        [string]$input_dir,
        [string]$output_dir,
        [bool]$test_mode = $false
    )
    
    $videos = Get-ChildItem -Path $input_dir -Filter "*.mp4" -File
    
    if ($test_mode) {
        $videos = $videos | Select-Object -First 3
        Write-Host "测试模式: 只处理前3个视频" -ForegroundColor Yellow
    }
    
    if ($videos.Count -eq 0) {
        Write-Host "错误: 输入目录中没有MP4文件" -ForegroundColor Red
        return
    }
    
    Write-Host "找到 $($videos.Count) 个视频文件，开始批量处理" -ForegroundColor Green
    
    $count = 1
    foreach ($video in $videos) {
        Write-Host "处理视频 $count/$($videos.Count): $($video.Name)" -ForegroundColor Green
        
        # 生成输出文件名（保持原始文件名）
        $output_name = $video.Name
        $output_path = Join-Path $output_dir $output_name
        
        # 记录原始文件信息
        $original_md5 = Get-FileMD5 $video.FullName
        "原始文件: $($video.Name), MD5: $original_md5" | Out-File -FilePath $log_file -Append
        
        # 多维度改造
        try {
            # 生成随机参数（最小改动原则，不改变语速）
            $scale_factor = 0.99 + (Get-Random -Minimum 0 -Maximum 3) / 100  # 0.99-1.01
            $x_offset = (Get-Random -Minimum -2 -Maximum 3)  # -2到2像素
            $y_offset = (Get-Random -Minimum -2 -Maximum 3)  # -2到2像素
            $brightness = -2 + (Get-Random -Minimum 0 -Maximum 5)  # -2到2%
            $speed = 1.0  # 保持语速不变
            $pitch = 0.99 + (Get-Random -Minimum 0 -Maximum 3) / 100  # 0.99-1.01（1表示原始音高）
            $volume = 0.98 + (Get-Random -Minimum 0 -Maximum 5) / 100  # 0.98-1.02
            
            # 构建FFmpeg命令
            $ffmpeg_cmd = "ffmpeg -i `"$($video.FullName)`" "
            $ffmpeg_cmd += "-vf `"scale=iw*$scale_factor:ih*$scale_factor,pad=max(iw\,ceil((iw*$scale_factor+4)/2)*2):max(ih\,ceil((ih*$scale_factor+4)/2)*2):$x_offset:$y_offset,eq=brightness=$($brightness/100)`" "
            
            # 检查是否支持rubberband滤镜
            if (Test-Rubberband) {
                # 使用rubberband实现变调，保持语速不变
                $ffmpeg_cmd += "-filter_complex `"[0:a]rubberband=tempo=1.0:pitch=$pitch,volume=$volume`" "
            } else {
                # 备选方案：只调整音量，保持音频不变（确保字幕同步）
                $ffmpeg_cmd += "-filter_complex `"[0:a]volume=$volume`" "
            }
            
            $ffmpeg_cmd += "-c:v $($config.encoder) -preset $($config.preset) -crf $($config.crf) "
            $ffmpeg_cmd += "-c:a $($config.audio_encoder) -b:a 128k "
            $ffmpeg_cmd += "-r $($config.fps) -b:v $($config.bitrate) "
            $ffmpeg_cmd += "-y `"$output_path`""
            
            Write-Host "执行命令: $ffmpeg_cmd" -ForegroundColor Cyan
            
            # 执行FFmpeg命令
            $process = Start-Process -FilePath "powershell.exe" -ArgumentList "-Command", $ffmpeg_cmd -NoNewWindow -Wait -PassThru
            
            if ($process.ExitCode -eq 0) {
                # 计算新MD5
                $new_md5 = Get-FileMD5 $output_path
                "处理成功: $output_name, 新MD5: $new_md5" | Out-File -FilePath $log_file -Append
                Write-Host "处理成功: $output_name" -ForegroundColor Green
            } else {
                "处理失败: $($video.Name), 退出码: $($process.ExitCode)" | Out-File -FilePath $log_file -Append
                Write-Host "处理失败: $($video.Name)" -ForegroundColor Red
            }
            
        } catch {
            "处理异常: $($video.Name), 错误: $($_.Exception.Message)" | Out-File -FilePath $log_file -Append
            Write-Host "处理异常: $($_.Exception.Message)" -ForegroundColor Red
        }
        
        $count++
        Write-Host "-" * 60
    }
    
    # 输出统计
    "结束时间: $(Get-Date)" | Out-File -FilePath $log_file -Append
    Write-Host "批量处理完成！" -ForegroundColor Green
    Write-Host "日志文件: $log_file" -ForegroundColor Cyan
}

# 主函数
function Main {
    param(
        [switch]$test_mode
    )
    
    Write-Host "批量视频去重处理工具"
    Write-Host "=" * 60
    Write-Host "输入目录: $($config.input_dir)"
    Write-Host "输出目录: $($config.output_dir)"
    Write-Host "日志目录: $($config.log_dir)"
    Write-Host "=" * 60
    
    # 开始处理
    Process-Videos -input_dir $config.input_dir -output_dir $config.output_dir -test_mode $test_mode
}

# 执行主函数
if ($args -contains "-test") {
    Main -test_mode
} else {
    Main
}
