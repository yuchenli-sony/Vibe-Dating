from fastapi import FastAPI, Response
import uvicorn
import argparse
from typing import Dict
from driver.connectors.tnd_conn import TinderConnector
from driver.driver import start_driver
import AI_logic.respond
import AI_logic.opener
import AI_logic.airtable
from dotenv import load_dotenv, find_dotenv
from importlib import reload
import os


load_dotenv(find_dotenv())
use_tindebielik = os.getenv('USE_TINDEBIELIK')

if use_tindebielik:
    import AI_logic.respond_tindebielik

app = FastAPI()
parser = argparse.ArgumentParser()
parser.add_argument('-he', '--head', action='store_true',
                    help='selenium in head (non-headless) option')
args = parser.parse_args()


@app.get('/')
def check_driver_state():
    response = "Driver up and running" if dating_connector.driver else "Driver not running"
    return response


@app.get('/start_tnd')
def load_main_page_tnd():
    print("main page request arrived")
    global dating_connector
    dating_connector = tinder_connector
    dating_connector.load_main_page()
    return 200



@app.get('/respond/{girl_nr}')
def respond_nr(girl_nr: int = None):
    print("msgs request arrived")
    messages = dating_connector.get_msgs(girl_nr)
    name_age = dating_connector.get_name_age()
    if not use_tindebielik:
        response = AI_logic.respond.respond_to_girl(name_age, messages)
    else:
        response = AI_logic.respond_tindebielik.respond_to_girl_tindebielik(name_age, messages)
    send_messages_endpoint(payload={'message': response})
    return 200


@app.get('/respond')
def respond():
    return respond_nr()

@app.get('/respond_all')
def respond_to_all():
    print("respond all request arrived")
    new_messages_nr = dating_connector.count_new_messages()
    for i in range(new_messages_nr):
        respond()

    return 200


@app.get('/opener')
def write_opener():
    print("opener request arrived")
    name, bio = dating_connector.get_bio()
    message = AI_logic.opener.generate_opener(name, bio)
    send_messages_endpoint({'message': message})
    return 200


# function to send predefined nr of openers
@app.get('/batch_openers/{nr_openers}')
def write_openers(nr_openers: int = None):
    print("batch of openers request arrived")
    for i in range(nr_openers):
        name, bio = dating_connector.get_bio()
        message = AI_logic.opener.generate_opener(name, bio)
        send_messages_endpoint({'message': message})
    return 200


@app.get('/opener/{girl_nr}')
def write_opener(girl_nr: int = None):
    print("opener request arrived")
    name, bio = dating_connector.get_bio(girl_nr)
    message = AI_logic.opener.generate_opener(name, bio)
    send_messages_endpoint({'message': message})
    return 200


@app.get('/rise')
def rise_girls():
    print("Rise request arrived")
    dating_connector.rise_girls()
    return 200


@app.get('/clear_base')
def remove_expired():
    print("Clear base request arrived")
    AI_logic.airtable.remove_expired_girls()
    return 200


@app.post("/send_message")
def send_messages_endpoint(payload: Dict[str, str]):
    print("message request arrived")
    dating_connector.send_messages(payload['message'])
    return 200


@app.get("/close")
def close_app():
    dating_connector.close_app()
    return 200


# use that endpoint to reload AI modules after providing changes on propmts or AI modules code
# without restarting whole application
@app.get('/reload')
async def reload_modules():
    reload(AI_logic.respond)
    reload(AI_logic.opener)
    reload(AI_logic.airtable)

    return {"message": "Modules reloaded"}


@app.get('/swipe_right')
def swipe_right_once():
    """
    向右滑动（like）一次
    """
    print(f"向右滑动请求到达，次数: 1")
    try:
        successful_swipes = dating_connector.swipe_right_multiple(1)
        return {
            "status": "success",
            "requested_count": 1,
            "successful_swipes": successful_swipes
        }
    except Exception as e:
        print(f"❌ 滑动错误: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }


@app.get('/swipe_right/{count}')
def swipe_right_multiple(count: int):
    """
    连续向右滑动（like）指定次数
    
    Args:
        count: 滑动次数
    """
    print(f"向右滑动请求到达，次数: {count}")
    try:
        successful_swipes = dating_connector.swipe_right_multiple(count)
        return {
            "status": "success",
            "requested_count": count,
            "successful_swipes": successful_swipes
        }
    except Exception as e:
        print(f"❌ 滑动错误: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }


@app.get('/download_profile')
def download_current_profile():
    """
    下载当前Tinder推荐页面上显示的个人资料数据
    包括姓名、年龄、bio、looking for和所有照片
    """
    print("下载个人资料请求到达")
    try:
        result = dating_connector.download_profile_data()
        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        print(f"❌ 下载错误: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }


@app.get('/extract_profile')
def extract_profile_data():
    """
    只提取个人资料数据，不下载照片
    返回JSON格式的结构化数据
    """
    print("提取个人资料数据请求到达")
    try:
        profile_data = dating_connector.extract_current_profile_data()
        return {
            "status": "success",
            "data": profile_data
        }
    except Exception as e:
        print(f"❌ 提取错误: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }


@app.get('/download_profile_from_matches/{girl_nr}')
def download_profile_from_matches(girl_nr: int):
    """
    从Matches列表中打开指定女孩的个人资料并下载所有数据
    
    Args:
        girl_nr: Matches列表中的女孩编号（从1开始）
    
    Returns:
        dict: 包含下载结果的响应
    """
    print(f"从Matches列表下载个人资料请求到达，girl_nr={girl_nr}")
    try:
        # 先导航到该女孩的个人资料详情页
        print(f"正在打开Matches列表中的第{girl_nr}个女孩的个人资料...")
        name, bio = dating_connector.get_bio(girl_nr)
        print(f"✅ 已打开 {name} 的个人资料页面")
        
        # 等待页面完全加载
        import time
        time.sleep(3)
        
        # 提取并下载完整数据
        result = dating_connector.download_profile_data()
        
        return {
            "status": "success",
            "message": f"成功下载 {name} 的个人资料数据",
            "data": result
        }
    except Exception as e:
        print(f"❌ 从Matches下载错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "error": str(e)
        }


@app.get('/download_profile_screenshot')
def download_profile_from_screenshot():
    """
    通过截图使用Gemini提取个人资料数据（推荐方法）
    打开Tinder手机网页版，截取整个屏幕，然后使用Gemini分析提取所有数据
    
    Returns:
        dict: 包含提取的数据和截图路径的响应
    """
    print("通过截图提取个人资料数据请求到达")
    try:
        result = dating_connector.download_profile_from_screenshot()
        return {
            "status": "success",
            "message": "成功通过截图提取个人资料数据",
            "data": result
        }
    except Exception as e:
        print(f"❌ 截图提取错误: {str(e)}")
        import traceback
        traceback.print_exc()
        return {
            "status": "error",
            "error": str(e)
        }


@app.get('/extract_profile_screenshot')
def extract_profile_from_screenshot():
    """
    只提取数据不保存（通过截图和Gemini）
    
    Returns:
        dict: 提取的个人资料数据
    """
    print("通过截图提取个人资料数据请求到达（不保存）")
    try:
        profile_data = dating_connector.extract_profile_from_screenshot()
        return {
            "status": "success",
            "data": profile_data
        }
    except Exception as e:
        print(f"❌ 截图提取错误: {str(e)}")
        return {
            "status": "error",
            "error": str(e)
        }


if __name__ == '__main__':
    driver = start_driver(args.head)
    tinder_connector = TinderConnector(driver)
    #badoo_connector = BadooConnector(driver)
    #bumble_connector = BumbleConnector(driver)
    dating_connector = tinder_connector
    uvicorn.run(app, host='127.0.0.1', port=8216)
