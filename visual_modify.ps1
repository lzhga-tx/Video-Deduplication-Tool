#!/usr/bin/env powershell

# 视觉特征改造脚本
# 功能：对视频进行视觉特征改造（缩放+位移+亮度调整）
# 作者：Trae AI Assistant
# 日期：2026-01-14

# 配置参数
$config = @{
    "input_dir" = "预处理素材"
    "output_dir" = "成品素材"
    "log_dir" = "日志"
    "resolution" = "1080:1920"
    "encoder" = "libx264"
    "preset" = "medium"
    "crf" = 23
}

# 创建目录
foreach ($dir in $config.input_dir, $config.output_dir, $config.log_dir) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
}

# 创建日志文件
$log_file = Join-Path $config.log_dir ("visual_modify_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log")
"===== 视觉特征改造日志 =====" | Out-File -FilePath $log_file -Append
"开始时间: $(Get-Date)" | Out-File -FilePath $log_file -Append

# 检查FFmpeg是否安装
function Test-FFmpeg {
    try {
        ffmpeg -version | Out-Null
        return $true
    } catch {
        return $false
    }
}

if (-not (Test-FFmpeg)) {
    Write-Host "错误: 未找到FFmpeg，请先安装FFmpeg并添加到环境变量" -ForegroundColor Red
    exit 1
}

# 视觉特征改造函数
function Modify-Visual {
    param(
        [string]$input_file,
        [string]$output_file
    )
    
    # 生成随机参数（最小改动原则）
    $scale_factor = 0.99 + (Get-Random -Minimum 0 -Maximum 3) / 100  # 0.99-1.01
    $x_offset = (Get-Random -Minimum -2 -Maximum 3)  # -2到2像素
    $y_offset = (Get-Random -Minimum -2 -Maximum 3)  # -2到2像素
    $brightness = -2 + (Get-Random -Minimum 0 -Maximum 5)  # -2到2%
    $contrast = 0.99 + (Get-Random -Minimum 0 -Maximum 3) / 100  # 0.99-1.01
    
    # 构建FFmpeg命令
    $ffmpeg_cmd = "ffmpeg -i `"$input_file`" "
    $ffmpeg_cmd += "-vf `"scale=iw*$scale_factor:ih*$scale_factor,pad=max(iw\\,ceil((iw*$scale_factor+4)/2)*2):max(ih\\,ceil((ih*$scale_factor+4)/2)*2):$x_offset:$y_offset,eq=brightness=$($brightness/100):contrast=$contrast`" "
    $ffmpeg_cmd += "-c:v $($config.encoder) -preset $($config.preset) -crf $($config.crf) "
    $ffmpeg_cmd += "-c:a copy "
    $ffmpeg_cmd += "-y `"$output_file`""
    
    try {
        Write-Host "执行命令: $ffmpeg_cmd" -ForegroundColor Cyan
        $process = Start-Process -FilePath "powershell.exe" -ArgumentList "-Command", $ffmpeg_cmd -NoNewWindow -Wait -PassThru
        return $process.ExitCode -eq 0
    } catch {
        Write-Host "修改失败: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# 批量处理
function Batch-ModifyVisual {
    param(
        [string]$input_dir,
        [string]$output_dir
    )
    
    $videos = Get-ChildItem -Path $input_dir -Filter "*.mp4" -File
    
    if ($videos.Count -eq 0) {
        Write-Host "错误: 输入目录中没有MP4文件" -ForegroundColor Red
        return
    }
    
    Write-Host "找到 $($videos.Count) 个视频文件，开始视觉特征改造" -ForegroundColor Green
    
    $count = 1
    foreach ($video in $videos) {
        Write-Host "处理文件 $count/$($videos.Count): $($video.Name)" -ForegroundColor Cyan
        
        # 生成输出文件名（保持原始文件名）
        $output_name = $video.Name
        $output_path = Join-Path $output_dir $output_name
        
        # 执行视觉特征改造
        if (Modify-Visual -input_file $video.FullName -output_file $output_path) {
            "修改成功: $output_name" | Out-File -FilePath $log_file -Append
            Write-Host "修改成功: $output_name" -ForegroundColor Green
        } else {
            "修改失败: $($video.Name)" | Out-File -FilePath $log_file -Append
            Write-Host "修改失败: $($video.Name)" -ForegroundColor Red
        }
        
        $count++
        Write-Host "-" * 60
    }
    
    # 输出统计
    "结束时间: $(Get-Date)" | Out-File -FilePath $log_file -Append
    Write-Host "视觉特征改造完成！" -ForegroundColor Green
    Write-Host "日志文件: $log_file" -ForegroundColor Cyan
}

# 执行批量处理
Batch-ModifyVisual -input_dir $config.input_dir -output_dir $config.output_dir
