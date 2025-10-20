# MixVideo - 图片处理与 AI 视频生成工具

一个基于 Python 的自动化图片处理和 AI 视频生成工具，可以自动抠图、图片拼接，并通过智谱 AI 的 CogVideoX API 生成动态视频。

## ✨ 功能特性

- **智能抠图**：使用 AI 模型（rembg）自动移除图片背景
- **图片拼接**：将两张抠图后的图片左右拼接，支持自定义间距和背景色
- **AI 视频生成**：调用智谱 AI CogVideoX-3 模型，从静态图片生成动态视频
- **自动化流程**：一键完成从图片处理到视频下载的全流程
- **任务轮询**：自动等待视频生成完成并下载

## 📋 环境要求

- Python 3.7+
- 智谱 AI API 密钥（用于视频生成）

## 🚀 安装步骤

### 1. 克隆或下载项目

```bash
git clone <your-repo-url>
cd mixvideo
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

依赖包包括：
- `Pillow>=10.0.0` - 图像处理库
- `rembg>=2.0.50` - AI 背景移除工具
- `requests>=2.31.0` - HTTP 请求库

## 📖 使用说明

### 基础使用

1. **配置 API 密钥**

   在 `mixvideo.py` 中修改第 281 行的 `ZHIPU_API_KEY` 为您的智谱 AI API 密钥：

   ```python
   ZHIPU_API_KEY = "your_api_key_here"
   ```

2. **配置输入图片路径**

   修改以下路径变量（第 283-294 行）：

   ```python
   original_person = r"picture\test.png"      # 原始人物图片
   original_drawing = r"picture\pink.png"     # 原始手绘图片
   person_nobg = r"picture\test.png"          # 人物抠图输出路径
   drawing_nobg = r"picture\pink_nobg.png"    # 手绘抠图输出路径
   combined_image = r"picture\combined_image-test.png"  # 合成图片路径
   output_video = r"picture\output_video-test.mp4"      # 视频输出路径
   ```

3. **运行脚本**

   ```bash
   python mixvideo.py
   ```

### 处理流程

脚本会自动执行以下 5 个步骤：

1. **步骤 1/5**：处理人物图片（抠图）
2. **步骤 2/5**：处理手绘图片（抠图）
3. **步骤 3/5**：合成图片（左右拼接）
4. **步骤 4/5**：提交视频生成任务
5. **步骤 5/5**：等待视频生成并下载

## 🛠️ 核心函数说明

### 1. `remove_background(input_image_path, output_image_path)`

使用 AI 模型自动移除图片背景。

**参数：**
- `input_image_path`：原始图片路径
- `output_image_path`：抠图后保存的路径

**返回：**成功返回 `True`，失败返回 `False`

### 2. `combine_images_side_by_side(person_image_path, drawing_image_path, output_path, padding=20, background_color=(255, 255, 255))`

将两张图片左右拼接。

**参数：**
- `person_image_path`：左侧人物图片路径（PNG 格式）
- `drawing_image_path`：右侧手绘图片路径（PNG 格式）
- `output_path`：合成后图片保存路径
- `padding`：两图之间的间距（像素），默认 20
- `background_color`：背景颜色（RGB 元组），默认白色 `(255, 255, 255)`

### 3. `generate_video_from_image(api_key, image_path, prompt="", quality="quality", with_audio=True, size="1920x1080", fps=30, duration=5)`

调用智谱 AI CogVideoX API 生成视频。

**参数：**
- `api_key`：智谱 API 密钥
- `image_path`：输入图片路径
- `prompt`：视频描述文本（可选）
- `quality`：输出质量，`"quality"`（质量优先）或 `"speed"`（速度优先）
- `with_audio`：是否生成 AI 音效，默认 `True`
- `size`：视频分辨率，默认 `"1920x1080"`
- `fps`：视频帧率（30 或 60），默认 30
- `duration`：视频时长（5 或 10 秒），默认 5

**返回：**成功返回任务 ID，失败返回 `None`

### 4. `wait_for_video_generation(api_key, task_id, max_wait_time=300, check_interval=10)`

轮询等待视频生成完成。

**参数：**
- `api_key`：智谱 API 密钥
- `task_id`：视频生成任务 ID
- `max_wait_time`：最大等待时间（秒），默认 300（5 分钟）
- `check_interval`：检查间隔（秒），默认 10

**返回：**成功返回视频 URL，失败或超时返回 `None`

### 5. `download_video(video_url, output_path)`

从 URL 下载视频文件。

**参数：**
- `video_url`：视频下载 URL
- `output_path`：本地保存路径

**返回：**成功返回 `True`，失败返回 `False`

## ⚙️ 视频生成参数配置

您可以在第 316-325 行自定义视频生成参数：

```python
task_id = generate_video_from_image(
    api_key=ZHIPU_API_KEY,
    image_path=combined_image,
    prompt="生视频：图中小女孩转向自己的画的涂鸦看到涂鸦在跳舞，她开心的紧紧拥抱涂鸦，充满欢乐。",
    quality="quality",        # 质量优先模式
    with_audio=True,          # 生成音效
    size="1920x1080",         # 1080p 分辨率
    fps=30,                   # 30 帧/秒
    duration=5                # 5 秒时长
)
```

### 可选参数值：

- **quality**: `"quality"` | `"speed"`
- **size**: `"1920x1080"` | `"1280x720"` 等
- **fps**: `30` | `60`
- **duration**: `5` | `10`（秒）

## 📝 注意事项

1. **API 密钥安全**：请不要将包含真实 API 密钥的代码提交到公共仓库
2. **API 配额限制**：注意智谱 AI 的 API 调用频率限制（可能会遇到 429 错误）
3. **网络连接**：需要稳定的网络连接以访问智谱 AI API
4. **首次运行**：rembg 首次运行时会自动下载 AI 模型（约 170MB），请耐心等待
5. **图片格式**：建议使用 PNG 或 JPG 格式的图片
6. **视频生成时间**：根据 API 服务器负载，视频生成可能需要 1-5 分钟

## 🔧 常见问题

### 1. rembg 模型下载失败

如果首次运行时模型下载失败，可以手动下载模型文件并放置到对应目录。

### 2. API 速率限制（429 错误）

如果遇到 `429 Too Many Requests` 错误，请稍后重试或检查您的 API 配额。

### 3. 视频生成超时

默认最大等待时间为 5 分钟，可以在 `wait_for_video_generation()` 函数中调整 `max_wait_time` 参数。

## 📄 输出示例

运行成功后，`picture` 目录下会生成：

- `people_nobg.png` - 抠图后的人物图片
- `pink_nobg.png` - 抠图后的手绘图片
- `combined_image-test.png` - 左右拼接后的合成图片
- `output_video-test.mp4` - 最终生成的视频文件

## 🌟 应用场景

- 儿童绘画作品动画化
- 产品展示视频生成
- 社交媒体创意内容制作
- 教育演示视频制作

## 📜 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**开发者提示**：请确保妥善保管您的 API 密钥，避免泄露。

