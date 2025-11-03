import os
import json
import base64
import requests
import tempfile
from pathlib import Path
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from dotenv import load_dotenv, find_dotenv
from tenacity import retry, stop_after_attempt, wait_fixed

load_dotenv(find_dotenv())

# 初始化Google Gemini模型
evaluator_llm = ChatGoogleGenerativeAI(
    model='gemini-2.0-flash-exp',
    temperature=0.3
)

# 评估提示词模板
EVALUATION_PROMPT = """你是一个专业的约会应用个人资料评估助手。请仔细分析这个Tinder个人资料。

个人资料信息：
- 姓名和年龄：{name_age}
- 个人简介：{bio}

照片分析要求：
请分析提供的照片，考虑以下因素：
1. 外貌吸引力（基于照片质量、个人形象）
2. 生活方式和兴趣（从照片中可见的活动、环境、服装风格等）
3. 照片质量和真实性（是否有过度编辑、是否真实）
4. 整体第一印象

请基于以上信息给出评估结果，返回JSON格式：
{{
    "should_like": true/false,
    "reason": "详细的原因说明（中文）",
    "attractiveness_score": 1-10的分数,
    "confidence": 0.0-1.0的置信度
}}

请只返回JSON，不要包含其他文字。"""


@retry(stop=stop_after_attempt(3), wait=wait_fixed(2))
def evaluate_profile_with_gemini(name_age, bio, photos_base64):
    """
    使用Google Gemini分析个人资料
    
    Args:
        name_age: 姓名和年龄字符串
        bio: 个人简介
        photos_base64: 照片的base64编码列表
    
    Returns:
        dict: 包含should_like, reason, attractiveness_score, confidence
    """
    try:
        # 构建提示词
        prompt_text = EVALUATION_PROMPT.format(
            name_age=name_age or "未知",
            bio=bio or "无个人简介"
        )
        
        # 准备照片内容
        image_parts = []
        for i, photo_base64 in enumerate(photos_base64):
            if photo_base64:
                image_parts.append({
                    "mime_type": "image/jpeg",
                    "data": photo_base64
                })
        
        # 构建消息内容
        content_parts = [prompt_text]
        if image_parts:
            content_parts.extend(image_parts)
        
        # 调用Gemini API
        from google import genai as genai_client
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY未在.env文件中设置")
        
        client = genai_client.Client(api_key=api_key)
        model = client.models.generate_content(
            model='gemini-2.0-flash-exp',
            contents=content_parts
        )
        
        # 解析响应
        response_text = model.text.strip()
        
        # 尝试提取JSON
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()
        elif response_text.startswith("```"):
            response_text = response_text.replace("```", "").strip()
        
        result = json.loads(response_text)
        
        return {
            "should_like": result.get("should_like", False),
            "reason": result.get("reason", "无理由"),
            "attractiveness_score": result.get("attractiveness_score", 5),
            "confidence": result.get("confidence", 0.5)
        }
        
    except Exception as e:
        print(f"❌ Gemini评估错误: {str(e)}")
        # 使用langchain作为备用方案
        return evaluate_with_langchain(name_age, bio, photos_base64)


def evaluate_with_langchain(name_age, bio, photos_base64):
    """
    使用LangChain的ChatGoogleGenerativeAI作为备用方案
    """
    try:
        prompt_text = EVALUATION_PROMPT.format(
            name_age=name_age or "未知",
            bio=bio or "无个人简介"
        )
        
        # 注意：langchain的ChatGoogleGenerativeAI可能不支持多图片，所以只使用文本
        response = evaluator_llm.invoke(prompt_text)
        
        response_text = response.content.strip()
        
        # 尝试提取JSON
        if response_text.startswith("```json"):
            response_text = response_text.replace("```json", "").replace("```", "").strip()
        elif response_text.startswith("```"):
            response_text = response_text.replace("```", "").strip()
        
        result = json.loads(response_text)
        
        return {
            "should_like": result.get("should_like", False),
            "reason": result.get("reason", "无理由"),
            "attractiveness_score": result.get("attractiveness_score", 5),
            "confidence": result.get("confidence", 0.5)
        }
        
    except Exception as e:
        print(f"❌ LangChain评估错误: {str(e)}")
        # 默认返回不喜欢
        return {
            "should_like": False,
            "reason": f"评估失败: {str(e)}",
            "attractiveness_score": 5,
            "confidence": 0.0
        }


def download_image(url, session=None):
    """
    下载图片并转换为base64
    
    Args:
        url: 图片URL
        session: requests session对象
    
    Returns:
        str: base64编码的图片数据，如果失败返回None
    """
    try:
        if session:
            response = session.get(url, timeout=10)
        else:
            response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            # 转换为base64
            image_base64 = base64.b64encode(response.content).decode('utf-8')
            return image_base64
        else:
            print(f"⚠️ 下载图片失败，状态码: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ 下载图片错误: {str(e)}")
        return None


def save_images_locally(photos_base64, name_age, output_dir="downloaded_profiles"):
    """
    将base64图片保存到本地
    
    Args:
        photos_base64: base64编码的图片列表
        name_age: 姓名和年龄（用于文件夹命名）
        output_dir: 输出目录
    
    Returns:
        list: 保存的文件路径列表
    """
    saved_paths = []
    
    try:
        # 清理名称用于文件夹命名
        safe_name = "".join(c for c in name_age if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name.replace(' ', '_')[:50]  # 限制长度
        
        # 创建输出目录
        output_path = Path(output_dir) / safe_name
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 保存每张照片
        for i, photo_base64 in enumerate(photos_base64):
            if photo_base64:
                try:
                    image_data = base64.b64decode(photo_base64)
                    file_path = output_path / f"photo_{i+1}.jpg"
                    
                    with open(file_path, 'wb') as f:
                        f.write(image_data)
                    
                    saved_paths.append(str(file_path))
                    print(f"✅ 保存照片: {file_path}")
                except Exception as e:
                    print(f"❌ 保存照片{i+1}失败: {str(e)}")
        
        return saved_paths
        
    except Exception as e:
        print(f"❌ 保存图片文件夹错误: {str(e)}")
        return saved_paths

