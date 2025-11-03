from dotenv import load_dotenv, find_dotenv
import os
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Lazy import to avoid compatibility issues
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
    ChatGoogleGenerativeAI = None
    print("Warning: langchain_google_genai not available, will use direct API")


load_dotenv(find_dotenv())
language = os.environ['USE_LANGUAGE']


def translate_rise_msg(message):
    prompt_text = f"Translate message to {language}, leave same style and emoticons. Message is directed to woman.\n\nMessage: {message}"
    
    # Try using direct API first (more reliable)
    try:
        from google import genai
        
        api_key = os.getenv('GOOGLE_API_KEY')
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not set in .env file")
        
        # Initialize Gemini client
        try:
            client = genai.Client(api_key=api_key)
        except TypeError:
            os.environ['GOOGLE_API_KEY'] = api_key
            client = genai.Client()
        
        # Call API directly
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt_text
            )
            return response.text.strip()
        except:
            # Fallback to 2.0-flash-exp
            response = client.models.generate_content(
                model="gemini-2.0-flash-exp",
                contents=prompt_text
            )
            return response.text.strip()
            
    except ImportError:
        # Fallback to LangChain if direct API fails
        if ChatGoogleGenerativeAI is None:
            raise ImportError(
                "Neither google.genai nor langchain_google_genai is available. "
                "Please install: pip install google-genai langchain-google-genai"
            )
        
        prompt = PromptTemplate.from_template(
            "Translate message to {language}, leave same style and emoticons. Message is directed to woman."
            "\n\nMessage: {message}"
        )
        
        # Set API key in environment
        api_key = os.getenv('GOOGLE_API_KEY')
        if api_key:
            os.environ['GOOGLE_API_KEY'] = api_key
        
        try:
            llm = ChatGoogleGenerativeAI(model='gemini-2.0-flash-exp', temperature=0.5)
        except Exception:
            # Try with gemini-pro as fallback
            llm = ChatGoogleGenerativeAI(model='gemini-pro', temperature=0.5)
        
        chain = prompt | llm | StrOutputParser()
        
        try:
            return chain.invoke({'message': message, 'language': language})
        except Exception as e:
            error_str = str(e).lower()
            if 'quota' in error_str or 'exceeded' in error_str or 'api key' in error_str:
                raise Exception(
                "❌ Google Gemini API 错误！\n\n"
                "请检查以下事项：\n"
                "1. 确保在 .env 文件中设置了 GOOGLE_API_KEY\n"
                "2. 登录 https://ai.google.dev/ 检查 API 密钥状态\n"
                "3. 检查 API 密钥是否有足够的配额\n"
                "4. 查看是否超过了使用限制\n\n"
                f"原始错误: {str(e)}"
            ) from e
            raise e

