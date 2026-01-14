# Python 3.6+ 安装步骤（Windows系统）

## 1. 下载Python安装包

1. 访问Python官方下载页面：
   https://www.python.org/downloads/

2. 点击「Download Python 3.12.x」按钮（或最新版本）
   - 注意：请选择适合您系统的版本
   - Windows 64位系统选择「Windows installer (64-bit)」
   - Windows 32位系统选择「Windows installer (32-bit)」

## 2. 安装Python

1. 双击下载的安装包文件（如 `python-3.12.0-amd64.exe`）

2. **重要**：在安装界面勾选「Add Python 3.12 to PATH」选项
   - 这将自动添加Python到系统环境变量

3. 点击「Install Now」开始安装
   - 等待安装完成（通常需要1-2分钟）

4. 安装完成后，点击「Close」关闭安装窗口

## 3. 验证安装

1. 打开命令提示符（Win+R → 输入 `cmd` → 回车）

2. 执行以下命令验证Python版本：
   ```bash
   python --version
   ```
   或
   ```bash
   python3 --version
   ```

3. 执行以下命令验证pip（Python包管理器）：
   ```bash
   pip --version
   ```

4. 如果显示版本信息，则安装成功

## 4. 解决常见问题

### 问题1：命令提示符中输入python无响应
- **原因**：Python未添加到环境变量
- **解决方案**：
  1. 右键点击「此电脑」→「属性」→「高级系统设置」→「环境变量」
  2. 在「系统变量」中找到「Path」，点击「编辑」
  3. 点击「新建」，添加Python安装路径（通常是 `C:\Users\用户名\AppData\Local\Programs\Python\Python312` 和 `C:\Users\用户名\AppData\Local\Programs\Python\Python312\Scripts`）
  4. 点击「确定」保存，重启命令提示符

### 问题2：pip命令不可用
- **解决方案**：
  1. 确保Python安装时勾选了「Add Python to PATH」
  2. 或手动添加Scripts目录到环境变量

### 问题3：安装权限不足
- **解决方案**：
  1. 右键点击安装包，选择「以管理员身份运行」

## 5. 安装完成后

安装完成后，您可以运行我们的视频去重处理UI程序：

```bash
# 在命令提示符中进入程序目录
cd "C:\Users\Administrator\Downloads\抖音\十分钟读一本书"

# 运行UI程序
python video_process_ui.py
```

## 6. 额外提示

- **推荐版本**：Python 3.10+（兼容性最好）
- **定期更新**：Python会定期发布安全更新，请保持版本更新
- **虚拟环境**：对于大型项目，建议使用虚拟环境隔离依赖

如果您在安装过程中遇到任何问题，请参考Python官方文档或搜索相关解决方案。
