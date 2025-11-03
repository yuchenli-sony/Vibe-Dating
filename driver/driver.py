from selenium import webdriver
from selenium.webdriver.firefox.firefox_profile import FirefoxProfile
from os import path
import platform
import os


def start_driver(head):
    print('Starting driver')
    options = webdriver.FirefoxOptions()
    
    # Set Firefox binary path based on OS
    if platform.system() == 'Darwin':  # macOS
        firefox_binary = '/Applications/Firefox.app/Contents/MacOS/firefox'
        if os.path.exists(firefox_binary):
            options.binary_location = firefox_binary
    elif platform.system() == 'Linux':
        # On Linux, Firefox is usually in PATH
        pass
    elif platform.system() == 'Windows':
        # On Windows, Firefox is usually in Program Files
        firefox_binary = r'C:\Program Files\Mozilla Firefox\firefox.exe'
        if os.path.exists(firefox_binary):
            options.binary_location = firefox_binary
    
    if not head:
        options.add_argument('--headless')
    
    # Load Firefox profile
    script_path = path.dirname(path.abspath(__file__))
    profile_path = path.join(script_path, 'FirefoxProfile')
    
    if path.exists(profile_path):
        profile = FirefoxProfile(profile_path)
        options.profile = profile
    else:
        print(f'Warning: Firefox profile not found at {profile_path}')
    
    try:
        driver = webdriver.Firefox(options=options)
        driver.maximize_window()
        print('Driver activated')
    except Exception as e:
        print(f'Error starting Firefox driver: {e}')
        raise
    
    return driver


def start_driver_mobile(head, device_name="iPhone 12 Pro"):
    """
    启动移动设备模拟的Firefox驱动（用于Tinder手机网页版）
    
    Args:
        head: 是否显示浏览器窗口
        device_name: 设备名称，默认为iPhone 12 Pro
    
    Returns:
        webdriver: 配置好的Firefox WebDriver
    """
    print(f'Starting mobile driver (模拟 {device_name})')
    options = webdriver.FirefoxOptions()
    
    # Set Firefox binary path based on OS
    if platform.system() == 'Darwin':  # macOS
        firefox_binary = '/Applications/Firefox.app/Contents/MacOS/firefox'
        if os.path.exists(firefox_binary):
            options.binary_location = firefox_binary
    elif platform.system() == 'Linux':
        pass
    elif platform.system() == 'Windows':
        firefox_binary = r'C:\Program Files\Mozilla Firefox\firefox.exe'
        if os.path.exists(firefox_binary):
            options.binary_location = firefox_binary
    
    if not head:
        options.add_argument('--headless')
    
    # 设置移动设备用户代理
    mobile_user_agents = {
        "iPhone 12 Pro": "Mozilla/5.0 (iPhone; CPU iPhone OS 14_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0.3 Mobile/15E148 Safari/604.1",
        "Samsung Galaxy S21": "Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36"
    }
    
    user_agent = mobile_user_agents.get(device_name, mobile_user_agents["iPhone 12 Pro"])
    options.set_preference("general.useragent.override", user_agent)
    
    # 设置移动设备窗口大小
    mobile_sizes = {
        "iPhone 12 Pro": (390, 844),
        "Samsung Galaxy S21": (360, 800)
    }
    window_size = mobile_sizes.get(device_name, mobile_sizes["iPhone 12 Pro"])
    options.add_argument(f'--width={window_size[0]}')
    options.add_argument(f'--height={window_size[1]}')
    
    # Load Firefox profile
    script_path = path.dirname(path.abspath(__file__))
    profile_path = path.join(script_path, 'FirefoxProfile')
    
    if path.exists(profile_path):
        profile = FirefoxProfile(profile_path)
        options.profile = profile
    else:
        print(f'Warning: Firefox profile not found at {profile_path}')
    
    try:
        driver = webdriver.Firefox(options=options)
        # 设置窗口大小为移动设备尺寸
        driver.set_window_size(window_size[0], window_size[1])
        print(f'Mobile driver activated (尺寸: {window_size[0]}x{window_size[1]})')
    except Exception as e:
        print(f'Error starting Firefox mobile driver: {e}')
        raise
    
    return driver