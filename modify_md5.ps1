#!/usr/bin/env powershell

# MD5值修改脚本
# 功能：快速修改视频文件的MD5值，规避初筛
# 作者：Trae AI Assistant
# 日期：2026-01-14

# 配置参数
$config = @{
    "input_dir" = "原始素材"
    "output_dir" = "预处理素材"
    "log_dir" = "日志"
    "encoder" = "libx264"
    "audio_encoder" = "aac"
    "crf" = 23
    "preset" = "medium"
}

# 创建日志文件
$log_file = Join-Path $config.log_dir ("md5_modify_" + (Get-Date -Format "yyyyMMdd_HHmmss") + ".log")
"===== MD5值修改日志 =====" | Out-File -FilePath $log_file -Append
"开始时间: $(Get-Date)" | Out-File -FilePath $log_file -Append

# 计算文件MD5
function Get-FileMD5($file_path) {
    if ($IsWindows) {
        return (CertUtil -hashfile $file_path MD5 | Select-Object -Skip 1 | Select-Object -First 1).Trim()
    } else {
        return (md5sum $file_path | ForEach-Object { $_ -split ' ' } | Select-Object -First 1)
    }
}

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

# 修改MD5值函数
function Modify-MD5 {
    param(
        [string]$input_file,
        [string]$output_file
    )
    
    # 方法1：重新编码+裁剪1帧（最可靠）
    $ffmpeg_cmd = "ffmpeg -i `"$input_file`" -vf `"trim=start_frame=1`" -c:v $($config.encoder) -preset $($config.preset) -crf $($config.crf) -c:a $($config.audio_encoder) -y `"$output_file`""
    
    try {
        Invoke-Expression $ffmpeg_cmd
        return $true
    } catch {
        Write-Host "修改失败: $($_.Exception.Message)" -ForegroundColor Red
        return $false
    }
}

# 批量处理
function Batch-ModifyMD5 {
    param(
        [string]$input_dir,
        [string]$output_dir
    )
    
    $videos = Get-ChildItem -Path $input_dir -Filter "*.mp4" -File
    
    if ($videos.Count -eq 0) {
        Write-Host "错误: 输入目录中没有MP4文件" -ForegroundColor Red
        return
    }
    
    Write-Host "找到 $($videos.Count) 个视频文件，开始修改MD5值" -ForegroundColor Green
    
    $count = 1
    foreach ($video in $videos) {
        Write-Host "处理文件 $count/$($videos.Count): $($video.Name)" -ForegroundColor Cyan
        
        # 生成输出文件名（保持原始文件名）
        $output_name = $video.Name
        $output_path = Join-Path $output_dir $output_name
        
        # 记录原始MD5
        $original_md5 = Get-FileMD5 $video.FullName
        "原始文件: $($video.Name), MD5: $original_md5" | Out-File -FilePath $log_file -Append
        
        # 修改MD5
        if (Modify-MD5 -input_file $video.FullName -output_file $output_path) {
            # 计算新MD5
            $new_md5 = Get-FileMD5 $output_path
            "修改后: $output_name, MD5: $new_md5" | Out-File -FilePath $log_file -Append
            "状态: 成功" | Out-File -FilePath $log_file -Append
            "`