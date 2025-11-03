#!/usr/bin/env python3
"""
测试Gemini API是否正常工作
"""
import os
import sys
from dotenv import load_dotenv, find_dotenv

# 加载环境变量
load_dotenv(find_dotenv())

def test_gemini_api_key():
    """检查API密钥是否存在"""
    api_key = os.getenv('GOOGLE_API_KEY')
    if not api_key:
        print("❌ 错误: 未找到 GOOGLE_API_KEY")
        print("   请在 .env 文件中设置: GOOGLE_API_KEY=your_api_key_here")
        return False
    
    if api_key.startswith('your_') or len(api_key) < 20:
        print("❌ 警告: API密钥看起来不正确")
        print(f"   当前密钥: {api_key[:10]}...")
        return False
    
    print(f"✅ API密钥已设置: {api_key[:10]}...{api_key[-4:]}")
    return True


def test_gemini_direct_api():
    """测试使用google.genai直接调用API"""
    print("\n" + "="*60)
    print("测试1: 使用google.genai SDK（直接API调用）")
    print("="*60)
    
    try:
        # 尝试使用新的Google GenAI SDK格式
        try:
            from google import genai
            using_new_format = True
        except ImportError:
            # 尝试旧的google-generativeai
            try:
                import google.generativeai as genai
                using_new_format = False
            except ImportError:
                raise ImportError("无法导入google或google-generativeai")
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            print("❌ 跳过测试: 未找到API密钥")
            print("   请在.env文件中设置: GOOGLE_API_KEY=your_api_key_here")
            return False
        
        print("正在初始化Gemini客户端...")
        
        if using_new_format:
            # 使用新的API格式 (from google import genai)
            # 注意：新格式可能需要设置环境变量或使用不同的初始化方式
            try:
                # 尝试使用环境变量或直接初始化
                client = genai.Client(api_key=api_key)
            except TypeError:
                # 如果没有api_key参数，尝试使用环境变量
                os.environ['GOOGLE_API_KEY'] = api_key
                client = genai.Client()
            
            print("正在发送测试请求...")
            print("使用模型: gemini-2.5-flash")
            
            # 尝试使用用户提供的模型名称
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents="请用中文回答：你好，请说'API测试成功'"
                )
                response_text = response.text.strip()
            except Exception as e:
                # 如果2.5-flash不可用，尝试其他版本
                print(f"⚠️ gemini-2.5-flash不可用，尝试gemini-2.0-flash-exp...")
                response = client.models.generate_content(
                    model="gemini-2.0-flash-exp",
                    contents="请用中文回答：你好，请说'API测试成功'"
                )
                response_text = response.text.strip()
        else:
            # 旧的google-generativeai SDK
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            print("正在发送测试请求...")
            response = model.generate_content("请用中文回答：你好，请说'API测试成功'")
            response_text = response.text.strip()
        
        print(f"\n✅ API调用成功！")
        print(f"📝 Gemini回复: {response_text}")
        return True
        
    except ImportError as e:
        print(f"❌ 导入错误: {str(e)}")
        print("   请安装: pip install google-generativeai")
        print("   或者: pip install google-genai (如果是新版本)")
        return False
    except Exception as e:
        print(f"❌ API调用失败: {str(e)}")
        print(f"   错误类型: {type(e).__name__}")
        
        # 详细的错误信息
        error_str = str(e).lower()
        if "api_key" in error_str or "403" in error_str or "401" in error_str:
            print("\n💡 提示: API密钥可能无效或未启用")
            print("   请检查:")
            print("   1. API密钥是否正确设置")
            print("   2. 是否在 https://ai.google.dev/ 启用了Gemini API")
            print("   3. API密钥是否有足够的权限")
        elif "429" in error_str:
            print("\n💡 提示: API配额已用完或被限制")
        elif "model" in error_str or "404" in error_str:
            print("\n💡 提示: 模型名称可能不正确")
            print("   尝试使用: 'gemini-2.5-flash', 'gemini-2.0-flash-exp', 'gemini-1.5-pro'")
        elif "attribute" in error_str or "method" in error_str:
            print("\n💡 提示: API方法可能已更改")
            print("   请检查Google Gemini API文档获取最新用法")
        
        import traceback
        print("\n详细错误信息:")
        traceback.print_exc()
        return False


def test_gemini_langchain():
    """测试使用LangChain调用Gemini"""
    print("\n" + "="*60)
    print("测试2: 使用LangChain (langchain_google_genai)")
    print("="*60)
    
    try:
        from langchain_google_genai import ChatGoogleGenerativeAI
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            print("❌ 跳过测试: 未找到API密钥")
            return False
        
        print("正在初始化LangChain Gemini模型...")
        
        # 尝试不同的初始化方式以避免版本兼容性问题
        try:
            # 方式1: 使用环境变量
            os.environ['GOOGLE_API_KEY'] = api_key
            llm = ChatGoogleGenerativeAI(
                model='gemini-2.0-flash-exp',
                temperature=0.3
            )
        except Exception as e1:
            print(f"⚠️ 方式1失败，尝试方式2: {str(e1)}")
            try:
                # 方式2: 直接传递google_api_key参数
                llm = ChatGoogleGenerativeAI(
                    model='gemini-2.0-flash-exp',
                    temperature=0.3,
                    google_api_key=api_key
                )
            except Exception as e2:
                print(f"⚠️ 方式2失败，尝试方式3: {str(e2)}")
                # 方式3: 使用不同的模型名称
                llm = ChatGoogleGenerativeAI(
                    model='gemini-pro',
                    temperature=0.3
                )
        
        print("正在发送测试请求...")
        response = llm.invoke("请用中文回答：你好，请说'LangChain API测试成功'")
        
        response_text = response.content.strip()
        print(f"\n✅ LangChain API调用成功！")
        print(f"📝 Gemini回复: {response_text}")
        return True
        
    except ImportError as e:
        print(f"❌ 导入错误: {str(e)}")
        print("   请安装: pip install langchain-google-genai")
        print("   如果已安装，尝试: pip install --upgrade langchain-google-genai")
        return False
    except Exception as e:
        print(f"❌ LangChain API调用失败: {str(e)}")
        print(f"   错误类型: {type(e).__name__}")
        
        # 如果是版本兼容性问题，提供解决方案
        if "Modality" in str(e) or "GenerationConfig" in str(e):
            print("\n💡 提示: 这可能是版本兼容性问题")
            print("   尝试以下解决方案:")
            print("   1. pip install --upgrade langchain-google-genai")
            print("   2. pip install --upgrade google-generativeai")
            print("   3. 或使用直接API调用（测试1）替代LangChain")
        
        import traceback
        print("\n详细错误信息:")
        traceback.print_exc()
        return False


def test_gemini_with_image():
    """测试使用图片的API调用"""
    print("\n" + "="*60)
    print("测试3: 使用图片的Gemini API调用（多模态）")
    print("="*60)
    
    try:
        # 尝试使用新的API格式
        try:
            from google import genai
            using_new_format = True
        except ImportError:
            try:
                import google.generativeai as genai
                using_new_format = False
            except ImportError:
                raise ImportError("无法导入google或google-generativeai")
        
        import base64
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            print("❌ 跳过测试: 未找到API密钥")
            return False
        
        # 创建一个简单的测试图片（1x1红色像素）
        # 这是一个最小的有效PNG图片
        test_image_base64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg=="
        
        print("正在初始化Gemini客户端...")
        
        if using_new_format:
            try:
                client = genai.Client(api_key=api_key)
            except TypeError:
                os.environ['GOOGLE_API_KEY'] = api_key
                client = genai.Client()
            
            print("正在发送包含图片的测试请求...")
            
            # 解码base64图片数据
            image_data = base64.b64decode(test_image_base64)
            
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        "请描述这张图片",
                        {
                            "mime_type": "image/png",
                            "data": image_data
                        }
                    ]
                )
            except:
                # 如果2.5-flash不可用，尝试2.0-flash-exp
                response = client.models.generate_content(
                    model="gemini-2.0-flash-exp",
                    contents=[
                        "请描述这张图片",
                        {
                            "mime_type": "image/png",
                            "data": image_data
                        }
                    ]
                )
            response_text = response.text.strip()
        else:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            # 解码图片数据
            image_data = base64.b64decode(test_image_base64)
            
            print("正在发送包含图片的测试请求...")
            response = model.generate_content([
                "请描述这张图片",
                {"mime_type": "image/png", "data": image_data}
            ])
            response_text = response.text.strip()
            print(response_text)
        
        print(f"\n✅ 多模态API调用成功！")
        print(f"📝 Gemini回复: {response_text[:100]}...")
        return True
        
    except Exception as e:
        print(f"❌ 多模态API调用失败: {str(e)}")
        print(f"   错误类型: {type(e).__name__}")
        return False


def main():
    """主测试函数"""
    print("\n" + "="*60)
    print("🧪 Gemini API 测试工具")
    print("="*60)
    
    # 测试结果
    results = {
        "API密钥检查": False,
        "直接API调用": False,
        "LangChain调用": False,
        "多模态调用": False
    }
    
    # 1. 检查API密钥
    print("\n📋 步骤1: 检查API密钥配置")
    results["API密钥检查"] = test_gemini_api_key()
    
    if not results["API密钥检查"]:
        print("\n❌ 测试终止: API密钥未正确配置")
        print("\n💡 如何设置API密钥:")
        print("   1. 访问 https://ai.google.dev/")
        print("   2. 创建API密钥")
        print("   3. 在项目根目录创建 .env 文件")
        print("   4. 添加: GOOGLE_API_KEY=your_api_key_here")
        return
    
    # 2. 测试直接API调用
    results["直接API调用"] = test_gemini_direct_api()
    
    # 3. 测试LangChain调用
    results["LangChain调用"] = test_gemini_langchain()
    
    # 4. 测试多模态（如果前面的测试成功）
    if results["直接API调用"]:
        results["多模态调用"] = test_gemini_with_image()
    
    # 打印总结
    print("\n" + "="*60)
    print("📊 测试结果总结")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"  {test_name}: {status}")
    
    total = sum(results.values())
    total_tests = len(results)
    
    print(f"\n总计: {total}/{total_tests} 测试通过")
    
    if total == total_tests:
        print("\n🎉 所有测试通过！Gemini API工作正常！")
    elif results["直接API调用"] or results["LangChain调用"]:
        print("\n⚠️  部分测试通过，基本功能可用")
    else:
        print("\n❌ API配置或连接有问题，请检查:")
        print("   1. API密钥是否正确")
        print("   2. 网络连接是否正常")
        print("   3. Gemini API是否已启用")
        print("   4. 是否安装了所有依赖: pip install -r requirements.txt")


if __name__ == "__main__":
    main()

