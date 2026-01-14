# FFmpeg 安装步骤（Windows系统）

## 1. 下载FFmpeg

1. 访问FFmpeg官方下载页面：
   https://ffmpeg.org/download.html

2. 在「Get packages & executable files」部分，点击「Windows builds from gyan.dev」
   - 这是推荐的Windows构建版本，更新及时且稳定

3. 在新页面中，下载最新版本的FFmpeg：
   - 找到「ffmpeg-release-essentials.zip」
   - 点击链接下载（通常是最大的那个文件）

## 2. 安装FFmpeg

1. **解压下载的ZIP文件**：
   - 右键点击下载的ZIP文件，选择「提取全部」
   - 选择一个安装位置，建议：
     - `C:\ffmpeg`（推荐，路径简单）
     - 或 `D:\Program Files\ffmpeg`

2. **查看解压后的目录结构**：
   - 解压后应该有一个类似 `ffmpeg-6.1-essentials_build` 的文件夹
   - 进入该文件夹，里面应该有 `bin`、`doc`、`presets` 等目录

3. **确认FFmpeg可执行文件**：
   - 进入 `bin` 目录，应该看到以下文件：
     - `ffmpeg.exe`（主要的视频处理工具）
     - `ffplay.exe`（视频播放器）
     - `ffprobe.exe`（视频分析工具）

## 3. 添加FFmpeg到环境变量

### 方法1：图形界面添加（推荐）

1. **打开环境变量设置**：
   - 右键点击「此电脑」→「属性」→「高级系统设置」→「环境变量」

2. **编辑系统变量**：
   - 在「系统变量」部分，找到并选择「Path」变量
   - 点击「编辑」按钮

3. **添加FFmpeg路径**：
   - 点击「新建」按钮
   - 输入FFmpeg的bin目录路径，例如：
     - `C:\ffmpeg\bin`（如果您解压到C盘根目录）
     - 或 `D:\Program Files\ffmpeg\bin`（根据您的实际安装路径）

4. **保存设置**：
   - 点击「确定」关闭所有窗口

### 方法2：命令行添加

1. **以管理员身份运行命令提示符**：
   - 搜索「cmd」，右键点击「命令提示符」，选择「以管理员身份运行」

2. **执行命令添加环境变量**：
   ```cmd
   setx /M PATH "%PATH%;C:\ffmpeg\bin"
   ```
   - 注意：将路径替换为您实际的FFmpeg bin目录路径

3. **重启命令提示符**：
   - 关闭所有命令提示符窗口，重新打开

## 4. 验证安装

1. **打开新的命令提示符**：
   - 重要：必须打开新的命令提示符窗口，环境变量才能生效

2. **执行验证命令**：
   ```cmd
   ffmpeg -version
   ```

3. **检查输出**：
   - 如果显示FFmpeg版本信息，说明安装成功
   - 示例输出：
     ```
     ffmpeg version 6.1 Copyright (c) 2000-2023 the FFmpeg developers
     built with gcc 12.2.0 (Rev10, Built by MSYS2 project)
     configuration: --enable-gpl --enable-version3 --enable-static --disable-w32threads --disable-autodetect --enable-fontconfig --enable-iconv --enable-gnutls --enable-libxml2 --enable-gmp --enable-bzlib --enable-lzma --enable-libsnappy --enable-zlib --enable-librist --enable-libsrt --enable-libssh --enable-libzmq --enable-avisynth --enable-libbluray --enable-libcaca --enable-sdl2 --enable-libaribb24 --enable-libdav1d --enable-libdavs2 --enable-libuavs3d --enable-libxevd --enable-libx264 --enable-libx265 --enable-libxvid --enable-libaom --enable-libopenjpeg --enable-libvpx --enable-mediafoundation --enable-libass --enable-frei0r --enable-libfreetype --enable-libfribidi --enable-libharfbuzz --enable-libopencore-amrnb --enable-libopencore-amrwb --enable-libopenmpt --enable-libopus --enable-libspeex --enable-libvorbis --enable-libvo-amrwbenc --enable-libwavpack --enable-libwebp --enable-lv2 --enable-plugins --enable-postproc --enable-pthreads --enable-libplacebo --enable-librav1e --enable-libsvtav1 --enable-libzimg --enable-libjxl --enable-libvpl --enable-opencl --enable-libcdio --enable-libgme --enable-libmodplug --enable-libshine --enable-libsoxr --enable-libtwolame --enable-libmp3lame --enable-libopencore-amrnb --enable-libopencore-amrwb --enable-libopus --enable-libvorbis --enable-libvo-amrwbenc --enable-libwavpack --enable-libwebp --enable-lv2 --enable-plugins --enable-postproc --enable-pthreads --enable-libplacebo --enable-librav1e --enable-libsvtav1 --enable-libzimg --enable-libjxl --enable-libvpl --enable-opencl --enable-libcdio --enable-libgme --enable-libmodplug --enable-libshine --enable-libsoxr --enable-libtwolame
     libavutil      58. 29.100 / 58. 29.100
     libavcodec     60. 31.102 / 60. 31.102
     libavformat    60. 16.100 / 60. 16.100
     libavdevice    60.  3.100 / 60.  3.100
     libavfilter     9. 12.100 /  9. 12.100
     libswscale      7.  5.100 /  7.  5.100
     libswresample   4. 12.100 /  4. 12.100
     libpostproc    57.  3.100 / 57.  3.100
     ```

## 5. 常见问题解决方案

### 问题1：命令提示符中输入ffmpeg无响应
- **原因**：环境变量未生效
- **解决方案**：
  1. 确认路径正确添加到环境变量
  2. 重启命令提示符
  3. 重启电脑（如果必要）

### 问题2：找不到FFmpeg可执行文件
- **原因**：路径设置错误
- **解决方案**：
  1. 确认FFmpeg的bin目录路径正确
  2. 重新添加环境变量

### 问题3：解压失败或文件损坏
- **解决方案**：
  1. 重新下载FFmpeg安装包
  2. 使用7-Zip等专业解压工具

## 6. 安装完成后

安装完成后，您可以运行我们的视频去重处理UI程序：

```bash
# 在命令提示符中进入程序目录
cd "C:\Users\Administrator\Downloads\抖音\十分钟读一本书"

# 运行UI程序
python video_process_ui.py
```

程序会自动检测FFmpeg是否安装成功，并在日志中显示检测结果。

## 7. 额外提示

- **版本选择**：建议使用最新版本的FFmpeg，兼容性最好
- **定期更新**：FFmpeg会定期发布更新，包含新功能和安全修复
- **路径长度**：安装路径尽量短，避免空格和特殊字符
- **备份**：建议备份FFmpeg安装包，以便日后重新安装

如果您在安装过程中遇到任何问题，请参考FFmpeg官方文档或搜索相关解决方案。
