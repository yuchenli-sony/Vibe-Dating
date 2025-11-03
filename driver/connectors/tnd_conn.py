from selenium.webdriver.support.ui import WebDriverWait as Wait
from selenium.webdriver.support import expected_conditions as ExpCon
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from AI_logic.airtable import girls_to_rise, upsert_record
from AI_logic.misc import translate_rise_msg
import time
import random
import os
import sys
import requests
import json
import re
import base64
from pathlib import Path


class TinderConnector():
    def __init__(self, driver):
        self.driver = driver
        # xpathes
        self.message_tab_xpath = "//aside[1]/nav[2]/div[1]/div[1]/div[1]/div[1]/div[2]/div[1]/div[2]/button[1]"
        self.match_tab_xpath = "//aside[1]/nav[2]/div[1]/div[1]/div[1]/div[1]/div[2]/div[1]/div[1]/button[1]"
        self.new_msg_flag_xpath = "//a[1]/div[1]/div[1]/div[2]"
        "/html[1]/body[1]/div[1]/div[1]/div[1]/div[1]/aside[1]/nav[2]/div[1]/div[1]/div[1]/div[3]/div[2]/div[3]/ul[1]/li[1]/a[1]/div[1]/div[1]/div[2]"
        "/html[1]/body[1]/div[1]/div[1]/div[1]/div[1]/aside[1]/nav[2]/div[1]/div[1]/div[1]/div[3]/div[2]/div[3]/ul[1]/li[2]/a[1]/div[1]/div[1]/div[2]"
        self.icons_xpath = "//div[1]/div[1]/div[3]/div[1]/ul[1]/li['.']/a[1]/div[1]/div[1]"
        self.messages_xpath = "//main[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[2]/div['.']/div[1]/div[2]"
        self.written_girl_bio_xpath = "//main[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[2]/div[1]/div[1]/div[1]/div[1]/div[2]"
        self.unwritten_girl_full_bio_xpath = "//div[1]/div[1]/div[1]/div[1]/div[2]/div[1]/div[1]/div[1]/div[1]/div[2]"
        self.unwritten_girl_short_bio_xpath = "//div[1]/div[2]/div[1]/div[1]/div[1]/div[1]/div[2]/section[1]/div[1]"
        self.written_girl_name_age_xpath = "//div[2]/div[1]/div[1]/div[1]/div[1]/div[2]/div[1]/div[1]/div[1]"
        self.main_page_element_for_wait = "//main[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[3]"
        self.text_area_xpath = "//div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[3]/form[1]/textarea[1]"
        self.return_to_main_page_xpath = "//div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/a[1]/button[1]/*"
        self.name_xpath = "//div[1]/div[2]/div[1]/div[1]/div[1]/div[1]/h1[1]/span[1]"
        self.close_tnd_gold_enforser_xpath = "/html[1]/body[1]/div[2]/main[1]/div[1]/div[1]/div[3]/button[2]/span[1]"
        self.not_opened_girls_css_selector = 'ul > li.P\(8px\)'
        # Swipe相关XPath - Tinder的like按钮（心形图标）
        self.like_button_xpath = "//button[contains(@aria-label, 'Like') or contains(@aria-label, '喜欢') or contains(@title, 'Like')]"
        self.nope_button_xpath = "//button[contains(@aria-label, 'Nope') or contains(@aria-label, '不喜欢') or contains(@title, 'Nope')]"
        # 卡片容器XPath - 用于拖动操作
        self.card_container_xpath = "//main[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[1]/div[3]"

        current_dir = os.path.dirname(os.path.realpath(__file__))
        self.project_dir = os.path.dirname(os.path.dirname(current_dir))

        self.translate_rise_msg_if_needed()

    def load_main_page(self):
        self.driver.get("https://tinder.com")
        print('Waiting for the main page to load')
        try:
            Wait(self.driver, 120).until(
                ExpCon.presence_of_element_located((By.XPATH, self.main_page_element_for_wait)))
        except TimeoutException:
            time.sleep(random.uniform(0, 10))

        # delay to let gold enforser to appear
        time.sleep(random.uniform(2, 3))
        if self.driver.find_elements('xpath', self.close_tnd_gold_enforser_xpath):
            self.driver.find_element('xpath', self.close_tnd_gold_enforser_xpath).click()
            print('Tinder gold enforcer closed')


    def close_app(self):
        print('Closing Tinder')
        self.driver.get("about:blank")

    def send_messages(self, messages):
        text_field = self.driver.find_element('xpath', self.text_area_xpath)
        for message in messages:
            print('Thinking about what to write...')
            time.sleep(random.uniform(3, 6))
            text_field.send_keys(message)
            print('Typing...')
            time.sleep(random.uniform(6, 11))
            text_field.send_keys(Keys.RETURN)
        print('Messages sent')
        time.sleep(random.uniform(1, 4))
        # return to main page
        self.driver.find_element('xpath', self.return_to_main_page_xpath).click()
        time.sleep(random.uniform(1, 4))

    # girl_nr is number of girl from the top of the list of message history
    def get_msgs(self, girl_nr=None):
        self.enter_messages(girl_nr)
        messages = self.driver.find_elements('xpath', self.messages_xpath)
        print('messages found')
        # cut off last 8 messages
        messages = messages[-8:]

        message_prompt = align_messages(messages)

        return message_prompt

    def enter_messages(self, girl_nr=None):
        print('trying to get messages')
        # open message tab
        self.driver.find_element('xpath', self.message_tab_xpath).click()
        time.sleep(random.uniform(1, 1.5))
        # entering message history based on number
        numbered_girl_xpath = f"//div[1]/div[1]/div[3]/div[2]/div[3]/ul[1]/li[{girl_nr}]"
        if girl_nr:
            self.driver.find_element('xpath', numbered_girl_xpath).click()
        else:
            self.driver.find_element('xpath', self.new_msg_flag_xpath).click()

        # waiting to all message load
        Wait(self.driver, 30).until(ExpCon.presence_of_element_located((By.XPATH, self.written_girl_bio_xpath)))
        print('message history entered')
        time.sleep(random.uniform(1.5, 4))

    def count_new_messages(self):
        # open message tab
        self.driver.find_element('xpath', self.message_tab_xpath).click()
        time.sleep(random.uniform(1, 2))

        return len(self.driver.find_elements('xpath', self.new_msg_flag_xpath))

    def count_not_opened_girls(self):
        self.driver.find_element('xpath', self.match_tab_xpath).click()
        time.sleep(random.uniform(2, 4))

        number_of_girls = self.driver.find_elements(By.CSS_SELECTOR, self.not_opened_girls_css_selector)
        number_of_girls = len(number_of_girls) - 2

        return number_of_girls

    # gets name_age from opened written girl
    def get_name_age(self):
        name_age = self.driver.find_element('xpath', self.written_girl_name_age_xpath).text
        print(f'Got name_age: {name_age}')
        return name_age

    def get_bio(self, girl_nr=1):
        print('get bio function')
        print(f"Current URL: {self.driver.current_url}")
        
        # First check if we're on Tinder at all
        if "tinder.com" not in self.driver.current_url:
            raise Exception(f"Not on Tinder page! Current URL: {self.driver.current_url}. Please run /start_tnd first.")
        
        # Wait a bit for page to be fully loaded
        time.sleep(random.uniform(2, 3))
        
        try:
            # Try multiple strategies to find the match tab
            match_tab = None
            
            # Strategy 1: Try the original XPath
            try:
                match_tab = Wait(self.driver, 15).until(
                    ExpCon.element_to_be_clickable((By.XPATH, self.match_tab_xpath))
                )
                print("Found match tab using original XPath")
            except TimeoutException:
                # Strategy 2: Try alternative XPath (button containing "Matches" text)
                try:
                    match_tab = Wait(self.driver, 5).until(
                        ExpCon.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Matches') or contains(text(), '匹配')]"))
                    )
                    print("Found match tab using text-based XPath")
                except TimeoutException:
                    # Strategy 3: Try finding by aria-label or other attributes
                    try:
                        match_tab = Wait(self.driver, 5).until(
                            ExpCon.element_to_be_clickable((By.XPATH, "//button[contains(@aria-label, 'Match') or contains(@aria-label, '匹配')]"))
                        )
                        print("Found match tab using aria-label")
                    except TimeoutException:
                        # Check if we might already be on the matches page
                        if "matches" in self.driver.current_url.lower() or self.driver.find_elements('xpath', self.icons_xpath):
                            print("Already on matches page or matches are visible")
                            match_tab = None  # We might already be there
                        else:
                            raise TimeoutException("Could not find match tab with any strategy")
            
            # Click if we found the tab and we're not already on matches page
            if match_tab:
                match_tab.click()
                print("Clicked match tab")
                time.sleep(random.uniform(2, 4))
            else:
                print("Skipping match tab click (already on matches page)")
                time.sleep(random.uniform(1, 2))
                
        except (TimeoutException, NoSuchElementException) as e:
            error_msg = (
                f"Error: Could not find or click match tab.\n"
                f"Current URL: {self.driver.current_url}\n"
                f"Possible reasons:\n"
                f"1. Tinder page hasn't fully loaded - wait 10-20 seconds after /start_tnd\n"
                f"2. You're not logged into Tinder - check the browser window\n"
                f"3. Tinder page structure has changed - XPath selectors need updating\n"
                f"4. You might need to navigate to matches manually in the browser first"
            )
            print(error_msg)
            raise Exception(error_msg) from e
        icons = self.driver.find_elements('xpath', self.icons_xpath)
        if len(icons) == 1:
            print('No girls to start a conversation with')
            return
        # number in square brackets is a number of girl to write (from 1)
        icons[girl_nr].click()
        time.sleep(3)
        Wait(self.driver, 45).until(ExpCon.presence_of_element_located((By.XPATH, self.name_xpath)))
        name = self.driver.find_element('xpath', self.name_xpath).text
        # choose short or long bio dependant it short is long enough
        try:
            bio = self.driver.find_element('xpath', self.unwritten_girl_short_bio_xpath).text
        except NoSuchElementException:
            bio = self.driver.find_element('xpath', self.unwritten_girl_full_bio_xpath).text
        else:
            if len(bio) < 50:
                bio = self.driver.find_element('xpath', self.unwritten_girl_full_bio_xpath).text

        return name, bio

    def rise_girls(self):
        # open message tab
        self.driver.find_element('xpath', self.message_tab_xpath).click()
        time.sleep(random.uniform(1, 1.5))

        self.translate_rise_msg_if_needed()
        with open(f'{self.project_dir}/AI_logic/cached_messages/rise_msg.txt', 'r', encoding='utf-8') as file:
            rise_msg = file.read()
            print(rise_msg)

        to_rise = girls_to_rise()
        for girl_nr in range(11, 20):
            print(girl_nr)
            self.enter_messages(girl_nr)
            name_age = self.get_name_age()

            if name_age in to_rise:
                print(f'Rising {name_age}')
                self.send_messages([rise_msg])
                upsert_record(name_age, not_to_rise=True)
                time.sleep(random.uniform(1, 2))

        print("All girls rised")

    def translate_rise_msg_if_needed(self):
        if not os.path.isfile(f'{self.project_dir}/AI_logic/cached_messages/rise_msg.txt'):
            with open(f'{self.project_dir}/AI_logic/cached_messages/rise_msg_orig.txt', 'r', encoding='utf-8') as file:
                orig_rise_msg = file.read()
            rise_msg = translate_rise_msg(orig_rise_msg)
            with open(f'{self.project_dir}/AI_logic/cached_messages/rise_msg.txt', 'w', encoding='utf-8') as file:
                file.write(rise_msg)

    def swipe_right(self):
        """
        向右滑动（like）当前个人资料
        尝试多种方法：1) 键盘右箭头 2) 点击like按钮 3) 拖动卡片
        """
        print('执行向右滑动（like）...')
        
        # 确保在主页面
        if "tinder.com" not in self.driver.current_url:
            raise Exception("不在Tinder页面！请先运行 /start_tnd")
        
        # 等待页面加载
        time.sleep(random.uniform(1, 2))
        
        try:
            # 方法1: 尝试使用键盘右箭头键（Tinder网页版支持）
            try:
                body = self.driver.find_element(By.TAG_NAME, 'body')
                body.send_keys(Keys.ARROW_RIGHT)
                print('✅ 使用键盘右箭头键执行like')
                time.sleep(random.uniform(1, 2))
                return True
            except Exception as e:
                print(f'⚠️ 键盘方法失败: {str(e)}')
            
            # 方法2: 尝试点击like按钮
            try:
                like_buttons = self.driver.find_elements(By.XPATH, self.like_button_xpath)
                if like_buttons:
                    like_buttons[0].click()
                    print('✅ 点击like按钮执行like')
                    time.sleep(random.uniform(1, 2))
                    return True
            except Exception as e:
                print(f'⚠️ 按钮点击方法失败: {str(e)}')
            
            # 方法3: 尝试使用ActionChains拖动卡片（模拟滑动）
            try:
                card_container = self.driver.find_element(By.XPATH, self.card_container_xpath)
                actions = ActionChains(self.driver)
                # 从中心向右拖动
                actions.click_and_hold(card_container)
                actions.move_by_offset(400, 0)  # 向右移动400像素
                actions.release()
                actions.perform()
                print('✅ 使用拖动操作执行like')
                time.sleep(random.uniform(1, 2))
                return True
            except Exception as e:
                print(f'⚠️ 拖动方法失败: {str(e)}')
            
            print('❌ 所有like方法都失败了')
            return False
            
        except Exception as e:
            print(f'❌ swipe_right错误: {str(e)}')
            return False

    def swipe_right_multiple(self, count=5):
        """
        连续向右滑动（like）指定次数
        
        Args:
            count: 滑动次数，默认5次
        """
        print(f'开始连续向右滑动 {count} 次...')
        
        successful_swipes = 0
        
        for i in range(count):
            print(f'\n第 {i+1}/{count} 次滑动...')
            
            if self.swipe_right():
                successful_swipes += 1
                # 等待下一个个人资料加载
                time.sleep(random.uniform(2, 4))
            else:
                print(f'⚠️ 第 {i+1} 次滑动失败，继续尝试...')
                time.sleep(random.uniform(1, 2))
        
        print(f'\n✅ 完成！成功滑动 {successful_swipes}/{count} 次')
        return successful_swipes

    def extract_current_profile_data(self):
        """
        从当前Tinder页面提取完整的个人资料数据
        支持推荐页面（主页面）和Matches详情页面
        
        Returns:
            dict: 包含name, age, bio, looking_for, photo_urls, about_me, essentials, lifestyle, interests的结构化数据
        """
        print('开始提取当前个人资料数据...')
        
        # 确保在Tinder页面
        if "tinder.com" not in self.driver.current_url:
            raise Exception("不在Tinder页面！请先运行 /start_tnd")
        
        # 检测页面类型
        is_matches_detail = "/app/matches" in self.driver.current_url or "/messages" in self.driver.current_url
        is_main_swipe = "/app/recs" in self.driver.current_url or self.driver.current_url.endswith("tinder.com/app") or self.driver.current_url.endswith("tinder.com/")
        
        print(f'当前页面类型: {"Matches详情页" if is_matches_detail else "推荐页面" if is_main_swipe else "未知页面"}')
        
        # 等待页面加载
        time.sleep(random.uniform(2, 3))
        
        profile_data = {
            "name": None,
            "age": None,
            "name_age": None,
            "verified": False,
            "bio": None,
            "about_me": None,
            "looking_for": None,
            "essentials": {
                "photo_verified": False,
                "distance": None,
                "height": None,
                "job": None,
                "location": None,
                "pronouns": None,
                "languages": []
            },
            "lifestyle": {
                "pets": None,
                "drinking": None,
                "workout": None,
                "sleeping": None
            },
            "interests": [],
            "photo_urls": [],
            "photo_paths": []
        }
        
        try:
            # 提取姓名和年龄 - 尝试多种XPath策略
            try:
                name_age_text = None
                
                # 首先尝试Matches详情页的XPath（如果检测到是Matches页面）
                if is_matches_detail:
                    try:
                        name_element = Wait(self.driver, 5).until(
                            ExpCon.presence_of_element_located((By.XPATH, self.name_xpath))
                        )
                        name_age_text = name_element.text.strip()
                        print(f'✅ 从Matches详情页提取姓名年龄: {name_age_text}')
                    except TimeoutException:
                        pass  # 继续尝试其他方法
                
                # 如果还没找到，尝试通用XPath
                if not name_age_text:
                    name_xpaths = [
                        "//main[1]//h1[1]",
                        "//h1[contains(@class, 'name') or contains(@class, 'Name')]",
                        "//*[contains(@class, 'name')]//h1",
                        "//div[contains(@class, 'profile')]//h1",
                        self.name_xpath,  # 也尝试Matches详情页的XPath
                    ]
                    
                    for xpath in name_xpaths:
                        try:
                            elements = self.driver.find_elements(By.XPATH, xpath)
                            if elements and elements[0].text.strip():
                                name_age_text = elements[0].text.strip()
                                break
                        except:
                            continue
                
                if name_age_text:
                    profile_data["name_age"] = name_age_text
                    # 尝试分离姓名和年龄
                    parts = name_age_text.split(',')
                    if len(parts) >= 2:
                        profile_data["name"] = parts[0].strip()
                        try:
                            profile_data["age"] = int(parts[1].strip())
                        except:
                            profile_data["age"] = None
                    else:
                        # 尝试从字符串中提取数字作为年龄
                        age_match = re.search(r'\d+', name_age_text)
                        if age_match:
                            profile_data["age"] = int(age_match.group())
                            profile_data["name"] = name_age_text.replace(age_match.group(), '').strip().rstrip(',').strip()
                        else:
                            profile_data["name"] = name_age_text
                            profile_data["age"] = None
                    print(f'✅ 提取姓名年龄: {name_age_text}')
                    
                    # 检查是否有已验证标记
                    try:
                        verified_elements = self.driver.find_elements(By.XPATH, "//*[contains(@class, 'verified') or contains(@aria-label, 'Verified') or contains(@title, 'Verified')]")
                        if verified_elements:
                            profile_data["verified"] = True
                            print('✅ 发现已验证标记')
                    except:
                        pass
            except Exception as e:
                print(f'⚠️ 提取姓名年龄失败: {str(e)}')
            
            # 提取About me
            try:
                about_me_xpaths = [
                    "//div[contains(text(), 'About me')]/following-sibling::div[1]",
                    "//section[contains(@aria-label, 'About me')]//div",
                    "//*[contains(text(), 'About me')]/../following-sibling::div[1]",
                ]
                for xpath in about_me_xpaths:
                    try:
                        elements = self.driver.find_elements(By.XPATH, xpath)
                        for elem in elements:
                            text = elem.text.strip()
                            if text and len(text) > 3:
                                profile_data["about_me"] = text
                                print(f'✅ 提取About me: {text[:50]}...')
                                break
                        if profile_data["about_me"]:
                            break
                    except:
                        continue
            except Exception as e:
                print(f'⚠️ 提取About me失败: {str(e)}')
            
            # 提取Bio - 尝试多种策略
            try:
                # 如果是Matches详情页，先尝试Matches专用的XPath
                if is_matches_detail:
                    try:
                        # 尝试短bio
                        try:
                            bio_elem = self.driver.find_element(By.XPATH, self.unwritten_girl_short_bio_xpath)
                            bio_text = bio_elem.text.strip()
                            if len(bio_text) >= 50:
                                profile_data["bio"] = bio_text
                                print(f'✅ 从Matches详情页提取Bio（短）: {bio_text[:50]}...')
                            else:
                                # 如果短bio不够，尝试完整bio
                                raise NoSuchElementException("Short bio too short")
                        except:
                            bio_elem = self.driver.find_element(By.XPATH, self.unwritten_girl_full_bio_xpath)
                            profile_data["bio"] = bio_elem.text.strip()
                            print(f'✅ 从Matches详情页提取Bio（完整）: {profile_data["bio"][:50]}...')
                    except:
                        pass  # 继续尝试通用方法
                
                # 如果还没找到，尝试通用XPath
                if not profile_data["bio"]:
                    bio_xpaths = [
                        "//div[contains(@class, 'bio')]//div",
                        "//section[contains(@class, 'bio')]//div",
                        "//div[contains(@class, 'text')]//div",
                        "//*[contains(@data-testid, 'bio')]",
                        self.unwritten_girl_short_bio_xpath,
                        self.unwritten_girl_full_bio_xpath,
                    ]
                    
                    for xpath in bio_xpaths:
                        try:
                            elements = self.driver.find_elements(By.XPATH, xpath)
                            for elem in elements:
                                text = elem.text.strip()
                                if text and len(text) > 10:  # 过滤太短的文本
                                    profile_data["bio"] = text
                                    print(f'✅ 提取Bio: {text[:50]}...')
                                    break
                            if profile_data["bio"]:
                                break
                        except:
                            continue
            except Exception as e:
                print(f'⚠️ 提取Bio失败: {str(e)}')
            
            # 提取Looking for信息
            try:
                looking_for_xpaths = [
                    "//div[contains(text(), 'Looking for')]/following-sibling::div[1]",
                    "//div[contains(text(), '寻找')]/following-sibling::div[1]",
                    "//span[contains(text(), 'Looking for')]/following-sibling::div[1]",
                    "//*[contains(text(), 'Looking for')]",
                ]
                
                for xpath in looking_for_xpaths:
                    try:
                        elements = self.driver.find_elements(By.XPATH, xpath)
                        for elem in elements:
                            text = elem.text.strip()
                            if 'Looking for' in text or '寻找' in text:
                                if ':' in text:
                                    profile_data["looking_for"] = text.split(':', 1)[1].strip()
                                else:
                                    # 尝试获取父元素或兄弟元素
                                    try:
                                        parent = elem.find_element(By.XPATH, "./following-sibling::div[1]")
                                        profile_data["looking_for"] = parent.text.strip()
                                    except:
                                        profile_data["looking_for"] = text.replace('Looking for', '').replace('寻找', '').strip()
                                print(f'✅ 提取Looking for: {profile_data["looking_for"]}')
                                break
                        if profile_data["looking_for"]:
                            break
                    except:
                        continue
            except Exception as e:
                print(f'⚠️ 提取Looking for失败: {str(e)}')
            
            # 提取Essentials信息
            try:
                # 查找所有包含Essentials的部分
                essentials_text = None
                essentials_section = None
                
                # 尝试找到Essentials标题
                essentials_xpaths = [
                    "//*[contains(text(), 'Essentials')]",
                    "//*[contains(text(), '基本信息')]",
                ]
                
                for xpath in essentials_xpaths:
                    try:
                        elem = self.driver.find_element(By.XPATH, xpath)
                        # 尝试找到父section或容器
                        try:
                            essentials_section = elem.find_element(By.XPATH, "./ancestor::section[1]")
                        except:
                            try:
                                essentials_section = elem.find_element(By.XPATH, "./ancestor::div[contains(@class, 'section')][1]")
                            except:
                                # 如果都失败，使用元素本身
                                essentials_section = elem
                        if essentials_section:
                            break
                    except:
                        continue
                
                # 提取各项Essential信息
                if essentials_section:
                    try:
                        # 尝试获取元素的文本内容
                        all_text = essentials_section.text
                    except:
                        # 如果失败，使用page_source
                        all_text = self.driver.page_source
                else:
                    # 如果没有找到专门的部分，从整个页面提取
                    all_text = self.driver.page_source
                
                # Photo Verified
                if 'Photo and ID Verified' in all_text or '照片和ID已验证' in all_text or 'Verified' in all_text:
                    profile_data["essentials"]["photo_verified"] = True
                
                # Distance (距离)
                distance_patterns = [
                    r'(\d+)\s*miles?\s*away',
                    r'(\d+)\s*英里',
                    r'(\d+)\s*km?\s*away',
                    r'(\d+)\s*公里'
                ]
                for pattern in distance_patterns:
                    match = re.search(pattern, all_text, re.IGNORECASE)
                    if match:
                        profile_data["essentials"]["distance"] = match.group(0)
                        break
                
                # Height (身高)
                height_patterns = [
                    r'(\d+)\s*cm',
                    r'(\d+)\s*ft\s*(\d+)\s*in',
                    r'(\d+)\'(\d+)"'
                ]
                for pattern in height_patterns:
                    match = re.search(pattern, all_text)
                    if match:
                        profile_data["essentials"]["height"] = match.group(0)
                        break
                
                # Job (工作) - 查找包含"at"或工作相关的文本
                job_patterns = [
                    r'at\s+([^.\n]+)',
                    r'([A-Z][a-z]+\s+at\s+[A-Z][a-z]+)',
                    r'(Starbucks|Google|Microsoft|Amazon|Apple|Facebook)',
                ]
                for pattern in job_patterns:
                    match = re.search(pattern, all_text)
                    if match:
                        profile_data["essentials"]["job"] = match.group(1) if len(match.groups()) > 0 else match.group(0)
                        break
                
                # Location (居住地)
                location_patterns = [
                    r'Lives?\s+in\s+([A-Z][a-z\s]+)',
                    r'居住[于在地]\s*([^\n]+)',
                ]
                for pattern in location_patterns:
                    match = re.search(pattern, all_text)
                    if match:
                        profile_data["essentials"]["location"] = match.group(1)
                        break
                
                # Pronouns (代词)
                pronoun_patterns = [
                    r'(She/Her|He/Him|They/Them)',
                    r'([A-Z][a-z]+/[A-Z][a-z]+)',
                ]
                for pattern in pronoun_patterns:
                    match = re.search(pattern, all_text)
                    if match:
                        profile_data["essentials"]["pronouns"] = match.group(1)
                        break
                
                # Languages (语言)
                if 'Spanish' in all_text:
                    profile_data["essentials"]["languages"].append('Spanish')
                if 'English' in all_text:
                    profile_data["essentials"]["languages"].append('English')
                if 'Chinese' in all_text or '中文' in all_text:
                    profile_data["essentials"]["languages"].append('Chinese')
                
                # 检查是否提取到任何Essentials信息
                essentials_found = (
                    profile_data["essentials"]["photo_verified"] or
                    profile_data["essentials"]["distance"] or
                    profile_data["essentials"]["height"] or
                    profile_data["essentials"]["job"] or
                    profile_data["essentials"]["location"] or
                    profile_data["essentials"]["pronouns"] or
                    len(profile_data["essentials"]["languages"]) > 0
                )
                if essentials_found:
                    print(f'✅ 提取Essentials信息')
            except Exception as e:
                print(f'⚠️ 提取Essentials失败: {str(e)}')
            
            # 提取Lifestyle信息
            try:
                lifestyle_xpaths = [
                    "//*[contains(text(), 'Lifestyle')]",
                    "//*[contains(text(), '生活方式')]",
                ]
                
                lifestyle_section = None
                for xpath in lifestyle_xpaths:
                    try:
                        elem = self.driver.find_element(By.XPATH, xpath)
                        # 尝试找到父section或容器
                        try:
                            lifestyle_section = elem.find_element(By.XPATH, "./ancestor::section[1]")
                        except:
                            try:
                                lifestyle_section = elem.find_element(By.XPATH, "./ancestor::div[contains(@class, 'section')][1]")
                            except:
                                # 如果都失败，使用元素本身
                                lifestyle_section = elem
                        if lifestyle_section:
                            break
                    except:
                        continue
                
                if lifestyle_section:
                    try:
                        lifestyle_text = lifestyle_section.text
                    except:
                        lifestyle_text = self.driver.page_source
                else:
                    lifestyle_text = self.driver.page_source
                
                # Pets
                if 'Cat' in lifestyle_text:
                    profile_data["lifestyle"]["pets"] = "Cat"
                elif 'Dog' in lifestyle_text:
                    profile_data["lifestyle"]["pets"] = "Dog"
                
                # Drinking
                if 'On special occasions' in lifestyle_text:
                    profile_data["lifestyle"]["drinking"] = "On special occasions"
                elif 'Socially' in lifestyle_text:
                    profile_data["lifestyle"]["drinking"] = "Socially"
                elif 'Never' in lifestyle_text:
                    profile_data["lifestyle"]["drinking"] = "Never"
                
                # Workout
                if 'Often' in lifestyle_text and 'workout' in lifestyle_text.lower():
                    profile_data["lifestyle"]["workout"] = "Often"
                elif 'Sometimes' in lifestyle_text:
                    profile_data["lifestyle"]["workout"] = "Sometimes"
                
                # Sleeping
                if 'Early bird' in lifestyle_text:
                    profile_data["lifestyle"]["sleeping"] = "Early bird"
                elif 'Night owl' in lifestyle_text:
                    profile_data["lifestyle"]["sleeping"] = "Night owl"
                
                if any(profile_data["lifestyle"].values()):
                    print(f'✅ 提取Lifestyle信息')
            except Exception as e:
                print(f'⚠️ 提取Lifestyle失败: {str(e)}')
            
            # 提取Interests (兴趣标签)
            try:
                interests_xpaths = [
                    "//*[contains(text(), 'Interests')]/following-sibling::div[1]//button",
                    "//*[contains(text(), '兴趣')]/following-sibling::div[1]//button",
                    "//section[contains(@aria-label, 'Interests')]//button",
                    "//div[contains(@class, 'interest')]//button",
                    "//button[contains(@class, 'tag') or contains(@class, 'badge')]",
                ]
                
                interests = []
                for xpath in interests_xpaths:
                    try:
                        elements = self.driver.find_elements(By.XPATH, xpath)
                        for elem in elements:
                            text = elem.text.strip()
                            if text and len(text) > 1 and text not in interests:
                                interests.append(text)
                        if interests:
                            break
                    except:
                        continue
                
                profile_data["interests"] = interests
                if interests:
                    print(f'✅ 提取 {len(interests)} 个兴趣标签: {", ".join(interests[:5])}{"..." if len(interests) > 5 else ""}')
            except Exception as e:
                print(f'⚠️ 提取Interests失败: {str(e)}')
            
            # 提取照片URL - 尝试多种方法
            try:
                photo_urls = []
                
                # 方法1: 从img标签的src属性提取
                img_tags = self.driver.find_elements(By.TAG_NAME, 'img')
                for img in img_tags:
                    src = img.get_attribute('src')
                    if src and src.startswith('http'):
                        # 过滤掉logo和小图标
                        if any(x in src.lower() for x in ['logo', 'icon', 'avatar', 'default']):
                            continue
                        # 检查是否是图片URL
                        if any(ext in src.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']) or 'image' in src.lower():
                            if src not in photo_urls:
                                photo_urls.append(src)
                
                # 方法2: 从background-image样式中提取
                all_elements = self.driver.find_elements(By.XPATH, "//*[@style]")
                for element in all_elements:
                    style = element.get_attribute('style')
                    if 'background-image' in style or 'backgroundImage' in style:
                        urls = re.findall(r'url\(["\']?([^"\']+)["\']?\)', style)
                        for url in urls:
                            if url.startswith('http') and url not in photo_urls:
                                photo_urls.append(url)
                
                # 方法3: 从data属性提取
                data_elements = self.driver.find_elements(By.XPATH, "//*[@data-src or @data-testid='photo']")
                for elem in data_elements:
                    src = elem.get_attribute('data-src')
                    if src and src.startswith('http') and src not in photo_urls:
                        photo_urls.append(src)
                
                # 去重并过滤
                photo_urls = list(set(photo_urls))
                photo_urls = [url for url in photo_urls if url and url.startswith('http')]
                
                profile_data["photo_urls"] = photo_urls
                print(f'✅ 找到 {len(photo_urls)} 张照片')
                
            except Exception as e:
                print(f'⚠️ 提取照片失败: {str(e)}')
            
            return profile_data
        
        except Exception as e:
            print(f'❌ 提取个人资料数据错误: {str(e)}')
            return profile_data

    def download_profile_data(self, output_dir="downloaded_profiles"):
        """
        下载当前个人资料的所有数据（包括图片）并保存为结构化数据
        
        Args:
            output_dir: 输出目录，默认为"downloaded_profiles"
        
        Returns:
            dict: 包含所有提取的数据和下载路径的信息
        """
        print('\n📥 开始下载个人资料数据...')
        
        # 提取数据
        profile_data = self.extract_current_profile_data()
        
        if not profile_data.get("name_age") and not profile_data.get("name"):
            raise Exception("无法提取姓名，请确保在Tinder个人资料页面（推荐页面或Matches详情页）。如果在Matches列表中，请先点击进入个人资料详情页。")
        
        # 创建安全的文件夹名称
        name_age = profile_data.get("name_age") or profile_data.get("name") or "Unknown"
        safe_name = "".join(c for c in name_age if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name.replace(' ', '_')[:50]
        
        # 添加时间戳避免重名
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        safe_name = f"{safe_name}_{timestamp}"
        
        # 创建输出目录
        output_path = Path(self.project_dir) / output_dir / safe_name
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 下载照片
        downloaded_photos = []
        if profile_data.get("photo_urls"):
            print(f'\n📷 开始下载 {len(profile_data["photo_urls"])} 张照片...')
            session = requests.Session()
            
            for i, photo_url in enumerate(profile_data["photo_urls"][:9]):  # 最多下载9张
                try:
                    print(f'  下载照片 {i+1}/{len(profile_data["photo_urls"][:9])}...')
                    response = session.get(photo_url, timeout=15, headers={
                        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                    })
                    
                    if response.status_code == 200:
                        # 保存照片
                        photo_path = output_path / f"photo_{i+1}.jpg"
                        with open(photo_path, 'wb') as f:
                            f.write(response.content)
                        downloaded_photos.append(str(photo_path))
                        print(f'  ✅ 保存: {photo_path.name}')
                    else:
                        print(f'  ⚠️ 下载失败，状态码: {response.status_code}')
                    
                    time.sleep(random.uniform(0.5, 1))  # 避免请求过快
                    
                except Exception as e:
                    print(f'  ❌ 下载照片 {i+1} 失败: {str(e)}')
        
        # 保存结构化数据为JSON
        json_data = {
            "name": profile_data.get("name"),
            "age": profile_data.get("age"),
            "name_age": profile_data.get("name_age"),
            "verified": profile_data.get("verified", False),
            "bio": profile_data.get("bio"),
            "about_me": profile_data.get("about_me"),
            "looking_for": profile_data.get("looking_for"),
            "essentials": profile_data.get("essentials", {}),
            "lifestyle": profile_data.get("lifestyle", {}),
            "interests": profile_data.get("interests", []),
            "photo_urls": profile_data.get("photo_urls"),
            "downloaded_photos": downloaded_photos,
            "extracted_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        json_path = output_path / "profile_data.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        print(f'\n✅ 数据已保存到: {output_path}')
        print(f'   - JSON数据: {json_path}')
        print(f'   - 照片数量: {len(downloaded_photos)}')
        
        return {
            "profile_data": json_data,
            "output_directory": str(output_path),
            "json_path": str(json_path),
            "photos_downloaded": len(downloaded_photos)
        }

    def take_full_page_screenshot(self):
        """
        截取整个页面的截图（包括滚动部分）
        
        Returns:
            bytes: 截图的PNG字节数据
        """
        print("📸 正在截取整个页面...")
        
        # 获取页面总高度
        total_height = self.driver.execute_script("return document.body.scrollHeight")
        viewport_height = self.driver.execute_script("return window.innerHeight")
        
        # 如果需要滚动，截取多个部分并拼接
        if total_height > viewport_height:
            print(f"页面高度: {total_height}px, 视窗高度: {viewport_height}px")
            screenshots = []
            scroll_position = 0
            
            while scroll_position < total_height:
                # 滚动到指定位置
                self.driver.execute_script(f"window.scrollTo(0, {scroll_position});")
                time.sleep(0.5)  # 等待页面稳定
                
                # 截取当前视窗
                screenshot = self.driver.get_screenshot_as_png()
                screenshots.append((scroll_position, screenshot))
                
                # 移动到下一段
                scroll_position += viewport_height
            
            # 滚动回顶部
            self.driver.execute_script("window.scrollTo(0, 0);")
            
            # 拼接截图（简化版本：返回最后一张完整截图，或第一张）
            if screenshots:
                return screenshots[-1][1]  # 返回最后一张
        else:
            # 页面不需要滚动，直接截图
            screenshot = self.driver.get_screenshot_as_png()
            return screenshot
    
    def extract_profile_from_screenshot(self, use_gemini=True):
        """
        通过截图使用Gemini提取个人资料数据
        
        Args:
            use_gemini: 是否使用Gemini分析，如果False则返回截图
        
        Returns:
            dict: 提取的个人资料数据，或包含截图路径的字典
        """
        print("\n🤖 使用Gemini从截图提取个人资料数据...")
        
        # 1. 截取页面
        screenshot_png = self.take_full_page_screenshot()
        
        # 2. 将截图转换为base64
        screenshot_base64 = base64.b64encode(screenshot_png).decode('utf-8')
        
        if not use_gemini:
            # 如果只是保存截图
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            screenshot_path = Path(self.project_dir) / "screenshots" / f"tinder_profile_{timestamp}.png"
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(screenshot_path, 'wb') as f:
                f.write(screenshot_png)
            
            return {
                "screenshot_path": str(screenshot_path),
                "screenshot_base64": screenshot_base64
            }
        
        # 3. 使用Gemini分析截图
        try:
            from google import genai
            
            api_key = os.getenv('GOOGLE_API_KEY')
            if not api_key:
                raise ValueError("GOOGLE_API_KEY未在.env文件中设置")
            
            # 初始化Gemini客户端
            try:
                client = genai.Client(api_key=api_key)
            except TypeError:
                os.environ['GOOGLE_API_KEY'] = api_key
                client = genai.Client()
            
            # 构建提示词
            prompt = """请仔细分析这张Tinder个人资料截图，提取所有可见的信息。

请返回JSON格式，包含以下字段：
{
    "name": "姓名",
    "age": 年龄（数字）,
    "name_age": "完整姓名和年龄字符串",
    "verified": true/false（是否有验证标记）,
    "bio": "个人简介文本",
    "about_me": "About me部分的内容",
    "looking_for": "Looking for信息（如果有）",
    "essentials": {
        "photo_verified": true/false,
        "distance": "距离信息（如果有）",
        "height": "身高（如果有）",
        "job": "工作/职业（如果有）",
        "location": "居住地（如果有）",
        "pronouns": "代词（如果有）",
        "languages": ["语言列表"]
    },
    "lifestyle": {
        "pets": "宠物（Cat/Dog等，如果有）",
        "drinking": "饮酒习惯（如果有）",
        "workout": "锻炼频率（如果有）",
        "sleeping": "睡眠习惯（如果有）"
    },
    "interests": ["兴趣标签列表"],
    "notes": "其他重要信息或备注"
}

请仔细查看截图中的所有文本和图标，确保提取完整准确的信息。只返回JSON，不要包含其他文字。"""
            
            print("正在发送截图到Gemini进行分析...")
            
            # 解码图片数据
            image_data = base64.b64decode(screenshot_base64)
            
            # 调用Gemini API
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        prompt,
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
                        prompt,
                        {
                            "mime_type": "image/png",
                            "data": image_data
                        }
                    ]
                )
            
            response_text = response.text.strip()
            
            # 清理响应文本，提取JSON
            if response_text.startswith("```json"):
                response_text = response_text.replace("```json", "").replace("```", "").strip()
            elif response_text.startswith("```"):
                response_text = response_text.replace("```", "").strip()
            
            # 解析JSON
            profile_data = json.loads(response_text)
            
            print("✅ Gemini成功提取个人资料数据")
            
            # 保存截图以备后用
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            screenshot_path = Path(self.project_dir) / "screenshots" / f"profile_{timestamp}.png"
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(screenshot_path, 'wb') as f:
                f.write(screenshot_png)
            
            profile_data["screenshot_path"] = str(screenshot_path)
            
            return profile_data
            
        except Exception as e:
            print(f"❌ Gemini分析失败: {str(e)}")
            import traceback
            traceback.print_exc()
            
            # 如果分析失败，至少返回截图
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            screenshot_path = Path(self.project_dir) / "screenshots" / f"profile_error_{timestamp}.png"
            screenshot_path.parent.mkdir(parents=True, exist_ok=True)
            
            with open(screenshot_path, 'wb') as f:
                f.write(screenshot_png)
            
            return {
                "error": str(e),
                "screenshot_path": str(screenshot_path),
                "screenshot_base64": screenshot_base64
            }

    def download_profile_from_screenshot(self, output_dir="downloaded_profiles"):
        """
        通过截图提取数据并下载所有信息
        
        Args:
            output_dir: 输出目录
        
        Returns:
            dict: 包含所有提取的数据和下载路径的信息
        """
        print('\n📥 开始通过截图下载个人资料数据...')
        
        # 提取数据
        profile_data = self.extract_profile_from_screenshot()
        
        if "error" in profile_data:
            raise Exception(f"截图分析失败: {profile_data['error']}")
        
        if not profile_data.get("name_age") and not profile_data.get("name"):
            raise Exception("无法从截图中提取姓名，请确保个人资料页面完全加载")
        
        # 创建安全的文件夹名称
        name_age = profile_data.get("name_age") or profile_data.get("name") or "Unknown"
        safe_name = "".join(c for c in name_age if c.isalnum() or c in (' ', '-', '_')).strip()
        safe_name = safe_name.replace(' ', '_')[:50]
        
        # 添加时间戳避免重名
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        safe_name = f"{safe_name}_{timestamp}"
        
        # 创建输出目录
        output_path = Path(self.project_dir) / output_dir / safe_name
        output_path.mkdir(parents=True, exist_ok=True)
        
        # 复制截图到输出目录
        if profile_data.get("screenshot_path"):
            import shutil
            screenshot_source = Path(profile_data["screenshot_path"])
            screenshot_dest = output_path / "full_page_screenshot.png"
            if screenshot_source.exists():
                shutil.copy2(screenshot_source, screenshot_dest)
                profile_data["screenshot_path"] = str(screenshot_dest)
        
        # 保存结构化数据为JSON
        json_data = {
            "name": profile_data.get("name"),
            "age": profile_data.get("age"),
            "name_age": profile_data.get("name_age"),
            "verified": profile_data.get("verified", False),
            "bio": profile_data.get("bio"),
            "about_me": profile_data.get("about_me"),
            "looking_for": profile_data.get("looking_for"),
            "essentials": profile_data.get("essentials", {}),
            "lifestyle": profile_data.get("lifestyle", {}),
            "interests": profile_data.get("interests", []),
            "notes": profile_data.get("notes"),
            "screenshot_path": profile_data.get("screenshot_path"),
            "extracted_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "extraction_method": "gemini_screenshot"
        }
        
        json_path = output_path / "profile_data.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)
        
        print(f'\n✅ 数据已保存到: {output_path}')
        print(f'   - JSON数据: {json_path}')
        print(f'   - 截图: {profile_data.get("screenshot_path", "N/A")}')
        
        return {
            "profile_data": json_data,
            "output_directory": str(output_path),
            "json_path": str(json_path),
            "screenshot_path": profile_data.get("screenshot_path")
        }

# misc functions
def align_messages(messages):
    your_color = 'rgb(255, 255, 255)'
    her_color = 'rgb(33, 38, 46)'
    message_prompt = ''
    for message in messages:
        if message.value_of_css_property('color') == your_color:
            message_prompt += 'You: ' + message.text + '\n'
        elif message.value_of_css_property('color') == her_color:
            message_prompt += 'Girl: ' + message.text + '\n'

    return message_prompt
