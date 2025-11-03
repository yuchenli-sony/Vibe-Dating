# 如何使用截图+Gemini提取个人资料数据

这是一个更简单、更可靠的方法来收集Tinder个人资料数据！使用Gemini AI直接从屏幕截图提取信息，不需要复杂的XPath选择器。

## 🎯 工作原理

1. **打开Tinder手机网页版** - 模拟移动设备视图
2. **截取整个页面** - 包括所有滚动内容
3. **发送给Gemini** - 使用AI视觉能力分析截图
4. **提取结构化数据** - Gemini自动识别并提取所有信息

## 📋 优势

- ✅ **更可靠** - 不依赖XPath选择器，即使Tinder更新界面也能工作
- ✅ **更完整** - AI可以看到页面上所有可见的信息
- ✅ **更简单** - 只需截图，不需要复杂的元素定位
- ✅ **更准确** - Gemini可以理解图标、验证标记等视觉元素

## 🚀 使用方法

### 方法一：使用API端点（最简单）

1. **启动服务器**
   ```bash
   python main.py --head
   ```

2. **打开Tinder并导航到个人资料**
   - 访问：`http://127.0.0.1:8216/start_tnd`
   - 等待页面加载完成
   - 在Firefox窗口中：
     - 导航到个人资料页面（推荐页或Matches详情页）
     - 确保个人资料完全加载
     - **重要**：可以向下滚动查看所有信息（About me, Essentials, Lifestyle, Interests）

3. **通过截图提取数据**
   
   **选项A：提取并保存所有数据**
   - 访问：`http://127.0.0.1:8216/download_profile_screenshot`
   - 这会：
     - 截取整个页面
     - 发送给Gemini分析
     - 保存JSON数据和截图到 `downloaded_profiles/` 目录
   
   **选项B：只提取数据（不保存）**
   - 访问：`http://127.0.0.1:8216/extract_profile_screenshot`
   - 返回JSON格式的数据，显示在浏览器中

### 方法二：从Matches列表自动打开并提取

如果知道女孩在Matches列表中的位置（例如第3个）：

1. 访问：`http://127.0.0.1:8216/start_tnd`
2. 访问：`http://127.0.0.1:8216/download_profile_from_matches/3`
   - 这会自动打开第3个女孩的个人资料
   - 然后使用截图方法提取数据

### 方法三：使用移动设备视图（推荐用于手机网页版）

如果你想专门使用手机网页版视图：

```python
from driver.driver import start_driver_mobile
from driver.connectors.tnd_conn import TinderConnector

# 启动移动设备模拟的浏览器
driver = start_driver_mobile(head=True, device_name="iPhone 12 Pro")

# 初始化连接器
connector = TinderConnector(driver)

# 加载Tinder
connector.load_main_page()

# 导航到个人资料页面（手动或使用代码）

# 通过截图提取数据
result = connector.download_profile_from_screenshot()
```

## 📊 提取的数据包括

- ✅ **基本信息**：姓名、年龄、验证状态
- ✅ **About me**：个人简介
- ✅ **Essentials**：
  - 照片验证状态
  - 距离
  - 身高
  - 工作/职业
  - 居住地
  - 代词
  - 语言
- ✅ **Lifestyle**：
  - 宠物
  - 饮酒习惯
  - 锻炼频率
  - 睡眠习惯
- ✅ **Interests**：所有兴趣标签
- ✅ **完整截图**：保存为PNG文件

## 💾 保存的数据

使用 `download_profile_screenshot` 后，数据会保存到：

```
downloaded_profiles/
└── Felina_22_20250101_120000/
    ├── profile_data.json          # 所有结构化数据
    └── full_page_screenshot.png   # 完整页面截图
```

## 🔧 配置要求

确保你已经：

1. **安装了必要的依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **设置了Gemini API密钥**
   - 在 `.env` 文件中设置：`GOOGLE_API_KEY=your_api_key_here`
   - 获取API密钥：https://ai.google.dev/

3. **测试Gemini API**
   ```bash
   python test_gemini_api.py
   ```

## 📝 使用技巧

### 1. 确保页面完全加载
- 等待所有照片加载完成
- 向下滚动查看所有信息
- 确保能看到完整的个人资料内容

### 2. 滚动页面
- 如果页面很长，截图会自动滚动捕获所有内容
- 当前版本会捕获最后一个视窗的截图
- 确保你想看的信息都在页面上

### 3. 使用手机视图
- 手机网页版通常布局更简洁
- 使用 `start_driver_mobile()` 启动移动设备模拟
- 窗口大小会自动设置为移动设备尺寸（如iPhone 12 Pro: 390x844）

### 4. 检查提取结果
- 如果某些字段为 `null`，可能是：
  - 该信息在页面上不存在
  - 截图不够清晰
  - Gemini无法识别某些特殊格式

## 🆚 对比：截图方法 vs 传统方法

| 特性 | 截图+Gemini | 传统XPath方法 |
|------|------------|--------------|
| 可靠性 | ✅ 高（不受页面结构变化影响） | ⚠️ 低（依赖XPath选择器） |
| 完整性 | ✅ 高（AI看到所有内容） | ⚠️ 中等（只能提取找到的元素） |
| 速度 | ⚠️ 稍慢（需要API调用） | ✅ 快（直接提取） |
| 维护 | ✅ 几乎不需要 | ⚠️ 需要更新XPath |
| 准确性 | ✅ 高（AI理解上下文） | ⚠️ 中等（可能遗漏信息） |

## 🐛 故障排除

**问题：Gemini分析失败**
- 检查API密钥是否正确设置
- 运行 `python test_gemini_api.py` 测试API
- 检查网络连接
- 查看终端错误信息

**问题：截图不完整**
- 确保页面完全加载
- 等待所有内容加载完成
- 可以手动向下滚动后再截图

**问题：提取的数据不准确**
- 检查截图是否清晰
- 确保页面上的文本可读
- 可以尝试重新截图

**问题：某些字段为null**
- 检查页面上是否确实存在该信息
- 尝试滚动页面确保信息可见
- 某些信息可能在页面的其他部分

## 💡 最佳实践

1. **先测试API**
   ```bash
   python test_gemini_api.py
   ```

2. **在清晰可见的个人资料页面上使用**
   - 确保个人信息完全显示
   - 向下滚动查看所有部分

3. **保存截图**
   - 截图会自动保存，可以事后查看
   - 用于验证提取的数据是否正确

4. **结合两种方法**
   - 截图方法用于完整提取
   - 传统方法用于快速提取特定字段

## 🎉 示例

完整的提取流程：

```python
# 1. 启动服务器
python main.py --head

# 2. 在浏览器中：
#    - 访问 http://127.0.0.1:8216/start_tnd
#    - 导航到Felina 22的个人资料页面
#    - 确保所有信息可见

# 3. 提取数据
#    - 访问 http://127.0.0.1:8216/download_profile_screenshot
#    - 等待几秒钟（Gemini分析需要时间）
#    - 查看返回的JSON数据

# 4. 检查结果
#    - 查看 downloaded_profiles/ 目录
#    - 打开 profile_data.json 查看提取的数据
#    - 查看 full_page_screenshot.png 验证截图
```

现在你可以轻松提取Felina 22或其他任何人的完整个人资料数据了！🎊

