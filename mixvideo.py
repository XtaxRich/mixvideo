from PIL import Image  # 导入 Pillow 库中的 Image 类，用于图像读写与处理
from rembg import remove  # 导入 rembg 库的背景移除功能，用于自动抠图
import os  # 导入 os 模块，用于文件路径操作
import base64  # 导入 base64 模块，用于图片的 Base64 编码
import requests  # 导入 requests 库，用于发送 HTTP API 请求
import time  # 导入 time 模块，用于轮询等待和延时操作
import json  # 导入 json 模块，用于处理 JSON 数据

def remove_background(input_image_path, output_image_path):  # 定义函数：使用 AI 模型自动移除图片背景
    """
    使用 rembg 库自动移除图片背景（抠图）。
    
    :param input_image_path: 原始图片路径
    :param output_image_path: 抠图后保存的路径
    :return: 成功返回 True，失败返回 False
    """
    try:  # 捕获可能的文件或处理异常
        print(f"正在处理: {input_image_path}")  # 输出当前处理的文件信息
        with open(input_image_path, 'rb') as input_file:  # 以二进制只读模式打开原始图片
            input_data = input_file.read()  # 读取图片的二进制数据
        
        output_data = remove(input_data)  # 调用 rembg 的 remove 函数自动移除背景
        
        with open(output_image_path, 'wb') as output_file:  # 以二进制写入模式打开输出文件
            output_file.write(output_data)  # 将抠图结果写入文件
        
        print(f"✓ 抠图完成: {output_image_path}")  # 输出成功信息
        return True  # 返回 True 表示处理成功
    
    except FileNotFoundError:  # 专门处理文件不存在的情况
        print(f"错误：图片文件未找到 - {input_image_path}")  # 输出文件未找到的错误信息
        return False  # 返回 False 表示处理失败
    except Exception as e:  # 兜底处理其它未知异常
        print(f"抠图时发生错误: {e}")  # 打印异常详情，便于排查问题
        return False  # 返回 False 表示处理失败

def combine_images_side_by_side(person_image_path, drawing_image_path, output_path, padding=20, background_color=(255, 255, 255)):  # 定义函数：将两张图片左右拼接
    """
    将两张图片左右拼接在一起。

    :param person_image_path: 左侧人物图片的路径 (应为抠图后的PNG)
    :param drawing_image_path: 右侧手绘图的路径 (应为抠图后的PNG)
    :param output_path: 合成后图片的保存路径
    :param padding: 两张图片之间的间距（像素）
    :param background_color: 画布的背景颜色 (默认是白色)
    """
    try:  # 捕获可能的文件或处理异常
        # 1. 读取两张图片 (确保它们是RGBA模式以处理透明度)
        person_img = Image.open(person_image_path).convert("RGBA")  # 打开左侧人物 PNG 并转为 RGBA（含透明通道）
        drawing_img = Image.open(drawing_image_path).convert("RGBA")  # 打开右侧手绘 PNG 并转为 RGBA（含透明通道）

        # 2. 计算最终画布的尺寸
        final_width = person_img.width + drawing_img.width + padding  # 计算合成图宽度：左宽 + 右宽 + 间距
        final_height = max(person_img.height, drawing_img.height)  # 合成图高度取两张图片的较大值

        # 3. 创建一个新的空白画布
        # 使用 background_color，并通过 'RGBA' 模式确保背景也是这个格式
        combined_image = Image.new('RGBA', (final_width, final_height), background_color)  # 创建空白 RGBA 画布，底色为 background_color

        # 4. 计算并粘贴图片 (实现垂直居中)
        # 粘贴人物图片 (左侧)
        person_y = (final_height - person_img.height) // 2  # 计算人物图 Y 坐标以实现垂直居中
        combined_image.paste(person_img, (0, person_y), person_img) # 第三个参数 person_img 是遮罩，用于处理透明背景

        # 粘贴手绘图 (右侧)
        drawing_y = (final_height - drawing_img.height) // 2  # 计算手绘图 Y 坐标以实现垂直居中
        drawing_x = person_img.width + padding  # 手绘图的 X 坐标为人物图宽度加间距
        combined_image.paste(drawing_img, (drawing_x, drawing_y), drawing_img) # 第三个参数 drawing_img 是遮罩

        # 5. 保存结果
        combined_image.save(output_path, "PNG")  # 将合成结果保存为 PNG 格式
        print(f"图片成功合成并保存至: {output_path}")  # 输出成功提示信息
        return True  # 返回 True 表示处理成功

    except FileNotFoundError:  # 专门处理文件不存在的情况
        print("错误：一个或两个图片文件未找到。")  # 输出文件未找到的错误信息
        return False  # 返回 False 表示处理失败
    except Exception as e:  # 兜底处理其它未知异常
        print(f"处理图片时发生错误: {e}")  # 打印异常详情，便于排查问题
        return False  # 返回 False 表示处理失败

def image_to_base64(image_path):  # 定义函数：将图片文件转换为 Base64 编码字符串
    """
    将图片文件转换为 Base64 编码字符串。
    
    :param image_path: 图片文件路径
    :return: Base64 编码的字符串，失败返回 None
    """
    try:  # 捕获可能的文件或处理异常
        with open(image_path, 'rb') as image_file:  # 以二进制只读模式打开图片文件
            image_data = image_file.read()  # 读取图片的二进制数据
        base64_str = base64.b64encode(image_data).decode('utf-8')  # 将二进制数据编码为 Base64 并转为字符串
        return f"data:image/png;base64,{base64_str}"  # 返回符合 data URI 格式的 Base64 字符串
    except Exception as e:  # 处理异常情况
        print(f"图片转 Base64 时发生错误: {e}")  # 输出错误信息
        return None  # 返回 None 表示转换失败

def generate_video_from_image(api_key, image_path, prompt="", quality="quality", with_audio=True, size="1920x1080", fps=30, duration=5):  # 定义函数：调用智谱 API 从图片生成视频
    """
    调用智谱 AI 的 CogVideoX API 从图片生成视频（异步）。
    
    :param api_key: 智谱 API 密钥
    :param image_path: 输入图片路径
    :param prompt: 视频描述文本（可选）
    :param quality: 输出质量，'quality'（质量优先）或 'speed'（速度优先）
    :param with_audio: 是否生成 AI 音效
    :param size: 视频分辨率
    :param fps: 视频帧率（30 或 60）
    :param duration: 视频时长（5 或 10 秒）
    :return: 成功返回任务 ID，失败返回 None
    """
    try:  # 捕获可能的网络或 API 异常
        # 1. 将图片转换为 Base64 编码
        print(f"正在转换图片为 Base64: {image_path}")  # 输出当前操作信息
        image_base64 = image_to_base64(image_path)  # 调用图片转 Base64 函数
        if not image_base64:  # 检查转换是否成功
            return None  # 转换失败则返回 None
        
        # 2. 构建 API 请求
        url = "https://open.bigmodel.cn/api/paas/v4/videos/generations"  # 智谱视频生成 API 端点
        headers = {  # 设置请求头
            "Authorization": f"Bearer {api_key}",  # 使用 Bearer token 进行身份验证
            "Content-Type": "application/json"  # 指定请求体为 JSON 格式
        }
        
        # 3. 构建请求体
        payload = {  # 创建请求参数字典
            "model": "cogvideox-3",  # 使用 CogVideoX-3 模型
            "image_url": image_base64,  # 传入 Base64 编码的图片
            "quality": quality,  # 设置生成质量
            "with_audio": with_audio,  # 是否生成音效
            "size": size,  # 视频分辨率
            "fps": fps,  # 视频帧率
            "duration": duration  # 视频时长
        }
        
        if prompt:  # 如果提供了文本描述
            payload["prompt"] = prompt  # 将文本描述添加到请求参数中
        
        # 4. 发送 POST 请求
        print(f"正在提交视频生成任务...")  # 输出提示信息
        response = requests.post(url, headers=headers, json=payload, timeout=30)  # 发送 HTTP POST 请求，超时 30 秒
        
        # 5. 处理响应
        if response.status_code == 429:  # 如果遇到速率限制错误
            print(f"✗ API 速率限制（429 Too Many Requests）")  # 输出速率限制提示
            print(f"  提示: 请稍后再试，或检查您的 API 配额")  # 输出解决建议
            try:  # 尝试解析错误详情
                error_detail = response.json()  # 解析错误响应
                print(f"  详细信息: {error_detail}")  # 输出详细错误信息
            except:  # 如果解析失败则忽略
                pass  # 跳过
            return None  # 返回 None 表示失败
        
        response.raise_for_status()  # 如果响应状态码不是 2xx（除了已处理的 429），抛出异常
        
        # 6. 解析成功响应
        result = response.json()  # 将响应解析为 JSON
        task_id = result.get("id")  # 获取任务 ID
        task_status = result.get("task_status")  # 获取任务状态
        
        print(f"✓ 视频生成任务已提交")  # 输出成功信息
        print(f"  任务 ID: {task_id}")  # 输出任务 ID
        print(f"  任务状态: {task_status}")  # 输出任务状态
        
        return task_id  # 返回任务 ID
        
    except requests.exceptions.RequestException as e:  # 处理网络请求异常
        print(f"✗ API 请求失败: {e}")  # 输出错误信息
        if hasattr(e, 'response') and e.response is not None:  # 如果异常包含响应对象
            try:  # 尝试解析响应内容
                error_detail = e.response.json()  # 解析错误 JSON
                print(f"  错误详情: {json.dumps(error_detail, ensure_ascii=False, indent=2)}")  # 输出格式化的错误详情
            except:  # 如果解析失败
                print(f"  响应文本: {e.response.text}")  # 直接输出响应文本
        return None  # 返回 None 表示失败
    except Exception as e:  # 兜底处理其它未知异常
        print(f"生成视频时发生错误: {e}")  # 打印异常详情
        return None  # 返回 None 表示失败

def query_video_task(api_key, task_id):  # 定义函数：查询视频生成任务的状态和结果
    """
    查询智谱 AI 视频生成任务的状态。
    
    :param api_key: 智谱 API 密钥
    :param task_id: 视频生成任务的 ID
    :return: 任务结果字典，包含状态、视频 URL 等信息，失败返回 None
    """
    try:  # 捕获可能的网络或 API 异常
        # 1. 构建查询请求
        url = f"https://open.bigmodel.cn/api/paas/v4/async-result/{task_id}"  # 异步任务查询 API 端点
        headers = {  # 设置请求头
            "Authorization": f"Bearer {api_key}",  # 使用 Bearer token 进行身份验证
            "Content-Type": "application/json"  # 指定内容类型
        }
        
        # 2. 发送 GET 请求
        response = requests.get(url, headers=headers, timeout=30)  # 发送 HTTP GET 请求，超时 30 秒
        response.raise_for_status()  # 如果响应状态码不是 2xx，抛出异常
        
        # 3. 解析响应
        result = response.json()  # 将响应解析为 JSON
        return result  # 返回完整的结果字典
        
    except requests.exceptions.RequestException as e:  # 处理网络请求异常
        print(f"查询任务状态失败: {e}")  # 输出错误信息
        return None  # 返回 None 表示失败
    except Exception as e:  # 兜底处理其它未知异常
        print(f"查询任务时发生错误: {e}")  # 打印异常详情
        return None  # 返回 None 表示失败

def download_video(video_url, output_path):  # 定义函数：下载视频文件到本地
    """
    从 URL 下载视频文件。
    
    :param video_url: 视频的下载 URL
    :param output_path: 本地保存路径
    :return: 成功返回 True，失败返回 False
    """
    try:  # 捕获可能的网络或文件 I/O 异常
        print(f"正在下载视频: {video_url}")  # 输出下载信息
        response = requests.get(video_url, stream=True, timeout=60)  # 发送 GET 请求，使用流式下载，超时 60 秒
        response.raise_for_status()  # 如果响应状态码不是 2xx，抛出异常
        
        with open(output_path, 'wb') as video_file:  # 以二进制写入模式打开输出文件
            for chunk in response.iter_content(chunk_size=8192):  # 分块读取响应内容，每块 8KB
                video_file.write(chunk)  # 将数据块写入文件
        
        print(f"✓ 视频已保存至: {output_path}")  # 输出成功信息
        return True  # 返回 True 表示下载成功
        
    except Exception as e:  # 处理异常情况
        print(f"下载视频时发生错误: {e}")  # 输出错误信息
        return False  # 返回 False 表示下载失败

def wait_for_video_generation(api_key, task_id, max_wait_time=300, check_interval=10):  # 定义函数：轮询等待视频生成完成
    """
    轮询等待视频生成任务完成。
    
    :param api_key: 智谱 API 密钥
    :param task_id: 视频生成任务的 ID
    :param max_wait_time: 最大等待时间（秒），默认 300 秒（5 分钟）
    :param check_interval: 检查间隔（秒），默认 10 秒
    :return: 成功返回视频 URL，失败或超时返回 None
    """
    print(f"\n等待视频生成中（最多等待 {max_wait_time} 秒）...")  # 输出等待提示
    elapsed_time = 0  # 初始化已等待时间为 0
    
    while elapsed_time < max_wait_time:  # 在最大等待时间内循环检查
        result = query_video_task(api_key, task_id)  # 查询任务状态
        
        if result:  # 如果查询成功
            task_status = result.get("task_status")  # 获取任务状态
            print(f"  [{elapsed_time}s] 任务状态: {task_status}")  # 输出当前状态
            
            if task_status == "SUCCESS":  # 如果任务成功完成
                video_result = result.get("video_result", [])  # 获取视频结果列表
                if video_result and len(video_result) > 0:  # 检查是否有视频结果
                    video_url = video_result[0].get("url")  # 获取第一个视频的 URL
                    print(f"✓ 视频生成成功！")  # 输出成功信息
                    return video_url  # 返回视频 URL
                else:  # 如果没有视频结果
                    print("错误：任务成功但未返回视频 URL")  # 输出错误信息
                    return None  # 返回 None
            
            elif task_status == "FAIL":  # 如果任务失败
                print(f"✗ 视频生成失败")  # 输出失败信息
                return None  # 返回 None
            
            # 如果状态是 PROCESSING，继续等待
        
        time.sleep(check_interval)  # 等待指定的检查间隔
        elapsed_time += check_interval  # 累加已等待时间
    
    print(f"✗ 等待超时（已等待 {max_wait_time} 秒）")  # 输出超时信息
    return None  # 返回 None 表示超时

# --- 使用示例 ---
if __name__ == "__main__":  # 仅当直接运行此脚本时执行以下代码
    # 配置参数
    ZHIPU_API_KEY = "591737a79475075826da3c74d1b48efe.w4AnRAtL7ba4ysAZ"  # 智谱 API 密钥
    # 1. 定义原始图片路径
    original_person = r"E:\workspace\mixvideo\picture\test.png"  # 原始人物图片路径（使用原始字符串避免反斜杠转义）
    original_drawing = r"E:\workspace\mixvideo\picture\pink.png"  # 原始手绘图片路径（使用原始字符串避免反斜杠转义）
    
    # 2. 定义抠图后的输出路径
    person_nobg = r"E:\workspace\mixvideo\picture\test.png"  # 人物抠图后的保存路径
    drawing_nobg = r"E:\workspace\mixvideo\picture\pink_nobg.png"  # 手绘抠图后的保存路径
    
    # 3. 定义最终合成图片的路径
    combined_image = r"E:\workspace\mixvideo\picture\combined_image-test.png"  # 输出图片路径（使用原始字符串避免反斜杠转义）
    
    # 4. 定义视频输出路径
    output_video = r"E:\workspace\mixvideo\picture\output_video-test.mp4"  # 最终生成的视频文件路径
    
    print("=" * 60)  # 输出分隔线
    print("开始图片处理与视频生成流程...")  # 输出流程开始提示
    print("=" * 60)  # 输出分隔线
    
    # 5. 对人物图片进行抠图
    print("\n[步骤 1/5] 处理人物图片")  # 输出当前步骤信息
    success1 = remove_background(original_person, person_nobg)  # 调用抠图函数处理人物图片
    
    # 6. 对手绘图片进行抠图
    print("\n[步骤 2/5] 处理手绘图片")  # 输出当前步骤信息
    success2 = remove_background(original_drawing, drawing_nobg)  # 调用抠图函数处理手绘图片
    
    # 7. 如果两张图片都抠图成功，则进行左右拼接
    if success1 and success2:  # 检查两个抠图操作是否都成功
        print("\n[步骤 3/5] 合成图片")  # 输出当前步骤信息
        combine_success = combine_images_side_by_side(person_nobg, drawing_nobg, combined_image)  # 执行左右拼接并保存结果
        
        # 8. 如果图片合成成功，调用 API 生成视频
        if combine_success:  # 检查图片合成是否成功
            print("\n[步骤 4/5] 提交视频生成任务")  # 输出当前步骤信息
            task_id = generate_video_from_image(  # 调用视频生成函数
                api_key=ZHIPU_API_KEY,  # 传入 API 密钥
                image_path=combined_image,  # 传入合成图片路径
                prompt="生视频：图中小女孩转向自己的画的涂鸦看到涂鸦在跳舞，她开心的紧紧拥抱涂鸦，充满欢乐。",  # 视频描述文本
                quality="quality",  # 使用质量优先模式
                with_audio=True,  # 生成 AI 音效
                size="1920x1080",  # 视频分辨率
                fps=30,  # 30 帧每秒
                duration=5  # 5 秒时长
            )
            
            # 9. 如果任务提交成功，等待视频生成完成
            if task_id:  # 检查任务 ID 是否获取成功
                print("\n[步骤 5/5] 等待视频生成并下载")  # 输出当前步骤信息
                video_url = wait_for_video_generation(  # 等待视频生成完成
                    api_key=ZHIPU_API_KEY,  # 传入 API 密钥
                    task_id=task_id,  # 传入任务 ID
                    max_wait_time=300,  # 最多等待 5 分钟
                    check_interval=10  # 每 10 秒检查一次
                )
                
                # 10. 如果获取到视频 URL，下载视频
                if video_url:  # 检查视频 URL 是否获取成功
                    download_success = download_video(video_url, output_video)  # 下载视频到本地
                    
                    if download_success:  # 如果下载成功
                        print("\n" + "=" * 60)  # 输出分隔线
                        print("✓ 所有处理完成！")  # 输出完成提示
                        print(f"✓ 合成图片: {combined_image}")  # 输出合成图片路径
                        print(f"✓ 生成视频: {output_video}")  # 输出生成视频路径
                        print("=" * 60)  # 输出分隔线
                    else:  # 如果下载失败
                        print("\n视频下载失败")  # 输出错误提示
                else:  # 如果视频生成失败或超时
                    print("\n视频生成失败或超时")  # 输出错误提示
            else:  # 如果任务提交失败
                print("\n视频生成任务提交失败")  # 输出错误提示
        else:  # 如果图片合成失败
            print("\n图片合成失败，无法生成视频")  # 输出错误提示
    else:  # 如果有任何一个抠图失败
        print("\n抠图过程中出现错误，无法继续处理。")  # 输出错误提示信息