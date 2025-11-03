# 如何收集个人资料的完整数据（包括Felina 22）

本指南将告诉你如何收集Tinder个人资料的所有数据，包括：
- ✅ 基本信息（姓名、年龄、验证状态）
- ✅ About me（关于我）
- ✅ Essentials（基本信息：验证、距离、身高、工作、居住地、代词、语言）
- ✅ Lifestyle（生活方式：宠物、饮酒、锻炼、睡眠习惯）
- ✅ Interests（兴趣标签）
- ✅ 所有照片

## 方法一：使用Web API端点（推荐）

### 步骤：

1. **启动TinderGPT服务器**
   ```bash
   cd /Users/dubaiprince/Project/try/TinderGPT
   python main.py --head
   ```

2. **打开Tinder并导航到目标个人资料**
   - 在浏览器中访问：`http://127.0.0.1:8216/start_tnd`
   - 等待页面完全加载（看到"200"响应）
   - **重要**：如果Felina 22在你的Matches（匹配）列表中：
     - 点击"Matches"标签
     - 找到并点击Felina 22的头像
     - 等待她的完整个人资料页面加载
   - 或者，如果她在推荐页面（主页面）：
     - 确保她的个人资料卡片完整显示在屏幕上
     - 可以滚动查看她的所有照片

3. **收集完整数据**
   
   **选项A：下载所有数据（包括照片）**
   - 在浏览器中访问：`http://127.0.0.1:8216/download_profile`
   - 这会将所有数据保存到 `downloaded_profiles/` 目录
   - 数据会保存在以姓名和时间戳命名的文件夹中，例如：`Felina_22_20250101_120000/`
   
   **选项B：只提取数据（不下载照片）**
   - 在浏览器中访问：`http://127.0.0.1:8216/extract_profile`
   - 这会返回JSON格式的数据，显示在浏览器中

### 保存的数据结构

下载完成后，你会在 `downloaded_profiles/` 目录下找到：

```
downloaded_profiles/
└── Felina_22_20250101_120000/
    ├── profile_data.json          # 所有结构化数据
    ├── photo_1.jpg                # 第一张照片
    ├── photo_2.jpg                # 第二张照片
    ├── photo_3.jpg                # 第三张照片
    └── ...                         # 更多照片
```

`profile_data.json` 包含以下完整信息：

```json
{
  "name": "Felina",
  "age": 22,
  "name_age": "Felina 22",
  "verified": true,
  "bio": "...",
  "about_me": "Currently watching Naruto",
  "looking_for": "Short-term, open to",
  "essentials": {
    "photo_verified": true,
    "distance": "83 miles away",
    "height": "163 cm",
    "job": "Starbucks Barista at Starbucks",
    "location": "Monterey",
    "pronouns": "She/Her",
    "languages": ["Spanish"]
  },
  "lifestyle": {
    "pets": "Cat",
    "drinking": "On special occasions",
    "workout": "Often",
    "sleeping": "Early bird"
  },
  "interests": [
    "Environmentalism",
    "Mental Health Awareness",
    "Politics",
    "Coffee",
    "Art"
  ],
  "photo_urls": [...],
  "downloaded_photos": [...],
  "extracted_at": "2025-01-01 12:00:00"
}
```

## 方法二：如果Felina 22在Matches列表中

如果Felina 22已经在你的Matches列表中，你需要先导航到她的个人资料：

1. **使用代码访问Matches列表**
   
   你可以修改代码或使用现有的 `get_bio()` 方法来访问特定匹配：
   
   ```python
   # 在Python脚本中
   from driver.connectors.tnd_conn import TinderConnector
   
   # 假设你已经初始化了connector
   # 找到Felina在Matches列表中的位置（例如第3个）
   name, bio = connector.get_bio(girl_nr=3)  # girl_nr从1开始
   
   # 然后提取完整数据
   profile_data = connector.extract_current_profile_data()
   
   # 下载所有数据
   result = connector.download_profile_data()
   ```

2. **手动导航**
   - 在Firefox窗口中，点击"Matches"标签
   - 找到Felina 22的头像并点击
   - 等待个人资料页面加载
   - 然后访问 `http://127.0.0.1:8216/download_profile`

## 方法三：从推荐页面收集

如果Felina 22在推荐页面（主页面）上：

1. 确保她的个人资料卡片完整显示
2. 可以左右滑动查看所有照片
3. 向下滚动查看完整的About me、Essentials、Lifestyle和Interests部分
4. 访问 `http://127.0.0.1:8216/download_profile`

## 重要提示

⚠️ **确保页面完全加载**
- 等待所有照片加载完成
- 确保可以看到完整的个人资料信息
- 如果某些信息没有显示，尝试向下滚动

⚠️ **照片数量**
- 代码最多下载9张照片
- 如果照片URL提取失败，检查网络连接或Tinder页面结构是否变化

⚠️ **数据提取**
- 如果某些字段显示为 `null`，可能是：
  1. 该信息在个人资料中不存在
  2. Tinder页面结构已更新，需要更新XPath选择器
  3. 页面还没有完全加载

## 故障排除

**问题：无法提取Essentials信息**
- 解决方案：确保页面完全加载，向下滚动查看完整信息

**问题：照片下载失败**
- 解决方案：检查照片URL是否有效，可能是Tinder的CDN链接有时效性

**问题：Interests列表为空**
- 解决方案：确保在页面上能看到兴趣标签，尝试滚动查看

**问题：无法找到个人资料**
- 解决方案：
  1. 确保在正确的Tinder页面上（推荐页面或Matches详情页）
  2. 检查URL是否包含 `tinder.com`
  3. 确保已登录Tinder

## 示例：完整的Python脚本

如果你想要编写一个自动化脚本：

```python
from driver.connectors.tnd_conn import TinderConnector
from driver.start_driver import start_driver
import argparse

# 启动驱动
args = argparse.Namespace(head=True)
driver = start_driver(args.head)

# 初始化连接器
connector = TinderConnector(driver)

# 加载Tinder主页
connector.load_main_page()

# 方法1：如果Felina在推荐页面，直接提取
# profile_data = connector.extract_current_profile_data()
# result = connector.download_profile_data()

# 方法2：如果Felina在Matches列表中，先导航到她
# connector.get_bio(girl_nr=3)  # 假设她是第3个
# profile_data = connector.extract_current_profile_data()
# result = connector.download_profile_data()

# 关闭
connector.close_app()
driver.quit()
```

## 下一步

收集完数据后，你可以：
1. 查看 `downloaded_profiles/` 目录中的JSON文件
2. 查看下载的照片
3. 使用这些数据进行进一步的分析或处理

如果需要批量收集多个个人资料，可以循环调用 `download_profile_data()` 方法。

