# TinderGPT - Your Automatic Dating Assistant

<div align="center">
  <img src="/images/readme.gif" width="650" alt="TinderGPT Demo">
</div>

**TinderGPT** is an AI-powered automation tool that helps you manage your Tinder conversations with minimal effort. Simply like the profiles that interest you, and TinderGPT will handle the rest: initiating conversations, building rapport, and even arranging dates.

## ✨ Features

- 🤖 **AI-Powered Conversations** - Uses Google Gemini AI to generate natural, engaging messages
- 📱 **Automatic Messaging** - Sends opening messages and continues conversations automatically
- 📊 **Profile Data Extraction** - Collects comprehensive profile data including photos, bio, interests, and more
- 🖼️ **Screenshot Analysis** - Advanced screenshot-based extraction using Gemini Vision
- 💾 **Profile Management** - Saves profile data and conversation history
- 📱 **Mobile Notifications** - Get notified when matches respond
- 🔄 **Memory System** - Remembers conversation context using Airtable

## 📋 Table of Contents

- [Prerequisites](#prerequisites)
- [Installation](#installation)
  - [Step 1: Clone the Repository](#step-1-clone-the-repository)
  - [Step 2: Set Up Python Environment](#step-2-set-up-python-environment)
  - [Step 3: Install Dependencies](#step-3-install-dependencies)
  - [Step 4: Create Firefox Profile](#step-4-create-firefox-profile)
  - [Step 5: Configure Environment Variables](#step-5-configure-environment-variables)
- [Configuration](#configuration)
  - [Google Gemini API](#google-gemini-api)
  - [Airtable Setup](#airtable-setup)
  - [Pushbullet (Optional)](#pushbullet-optional)
- [Usage](#usage)
  - [Starting the Server](#starting-the-server)
  - [Basic Operations](#basic-operations)
  - [Profile Data Collection](#profile-data-collection)
- [API Endpoints](#api-endpoints)
- [Advanced Features](#advanced-features)
  - [Screenshot-Based Extraction](#screenshot-based-extraction)
  - [Mobile Device Simulation](#mobile-device-simulation)
- [Troubleshooting](#troubleshooting)
- [Best Practices](#best-practices)

## 🔧 Prerequisites

Before you begin, ensure you have:

- **Python 3.9+** installed
- **Firefox browser** installed
- **Google Gemini API key** ([Get one here](https://ai.google.dev/))
- **Airtable account** (for conversation memory)
- **Internet connection**

## 📦 Installation

### Step 1: Clone the Repository

```bash
git clone https://github.com/GregorD1A1/TinderGPT
cd TinderGPT
```

### Step 2: Set Up Python Environment

Create a virtual environment to isolate dependencies:

**On macOS/Linux:**
```bash
python3 -m venv env
source env/bin/activate
```

**On Windows:**
```bash
python -m venv env
env\Scripts\activate
```

You should see `(env)` in your terminal prompt, indicating the virtual environment is active.

### Step 3: Install Dependencies

Install all required packages:

```bash
pip install -r requirements.txt
```

This will install:
- FastAPI & Uvicorn (web server)
- Selenium (browser automation)
- Google Generative AI libraries
- LangChain (AI framework)
- And other dependencies

### Step 4: Create Firefox Profile

TinderGPT uses a dedicated Firefox profile to maintain login sessions.

1. Open Firefox browser
2. Navigate to `about:profiles` in the address bar
3. Click **"Create a New Profile"**
4. In the profile creation window:
   - **Name**: Enter any name (e.g., "TinderGPT")
   - **Folder location**: Choose `<your-project-path>/TinderGPT/driver/FirefoxProfile`
   - ⚠️ **Important**: Set the name first, then choose the folder. Changing the name after selecting the folder will change the folder path.

5. After creation:
   - Set your default profile back (if it changed)
   - Click **"Launch profile in new browser"** under the newly created profile

6. **Log in to Tinder**:
   - Navigate to `tinder.com` in the opened browser
   - Log in to your Tinder account
   - Close any popups (location permissions, Tinder Gold offers, etc.)
   - Check the "Messages" tab and close any popups there too
   - Keep the browser logged in (don't close it)

![Firefox Profile Creation](images/Profile_creation.png)

### Step 5: Configure Environment Variables

1. Rename `.env.template` to `.env`
2. Open `.env` with a text editor
3. Fill in the following:

```env
# Language for TinderGPT responses (without parentheses)
LANGUAGE=English

# Your city
CITY=YourCity

# Google Gemini API Key
GOOGLE_API_KEY=your_google_api_key_here

# Airtable Configuration
AIRTABLE_TOKEN=your_airtable_token
AIRTABLE_WORKSPACE_ID=your_workspace_id

# Pushbullet (Optional - for phone notifications)
PUSHBULLET_API_KEY=your_pushbullet_key
```

## ⚙️ Configuration

### Google Gemini API

1. Visit [Google AI Studio](https://ai.google.dev/)
2. Sign in with your Google account
3. Click **"Get API Key"**
4. Create a new API key or use existing one
5. Copy the API key and paste it in `.env` as `GOOGLE_API_KEY=your_key_here`

**Test your API key:**
```bash
python test_gemini_api.py
```

This will verify that:
- ✅ API key is valid
- ✅ Direct API calls work
- ✅ LangChain integration works
- ✅ Multi-modal (image) processing works

### Airtable Setup

Airtable stores conversation history and profile data across devices.

1. **Create Account**: Go to [airtable.com](https://airtable.com) and sign up
2. **Get Access Token**:
   - Click your profile icon
   - Go to **"Developer Hub"**
   - Click **"Personal access tokens"**
   - Create a new token:
     - Name: "TinderGPT"
     - Scopes: Select all available options
     - Scope: Choose **"All current and future bases in all current and future workspaces"**
   - Copy the token and add to `.env` as `AIRTABLE_TOKEN=your_token`

3. **Get Workspace ID**:
   - Go to main page → **"All workspaces"**
   - Click on **"My first workspace"**
   - In the browser address bar, you'll see the workspace ID
   - ⚠️ **Important**: The question mark `?` at the end is NOT part of the ID
   - Copy the ID and add to `.env` as `AIRTABLE_WORKSPACE_ID=your_workspace_id`

![Airtable Workspace](images/Airtable_workspace.png)

### Pushbullet (Optional)

For phone notifications when matches respond:

1. Go to [pushbullet.com](https://www.pushbullet.com)
2. Create an account and install the mobile app
3. Go to **"My Account"** → Create access token
4. Add to `.env` as `PUSHBULLET_API_KEY=your_key`
5. Connect Pushbullet app on your phone with your computer

## 🚀 Usage

### Starting the Server

1. **Activate virtual environment** (if not already active):
   ```bash
   source env/bin/activate  # macOS/Linux
   # or
   env\Scripts\activate     # Windows
   ```

2. **Start TinderGPT server**:
   ```bash
   python main.py --head
   ```
   
   The `--head` flag runs the browser in visible mode (non-headless) so you can see what's happening.

3. **Wait for server to start**:
   - You'll see: `INFO: Uvicorn running on http://127.0.0.1:8216`
   - A Firefox window will open automatically

### Basic Operations

#### 1. Open Tinder

In your web browser, visit:
```
http://127.0.0.1:8216/start_tnd
```

- Wait for response **"200"** (may take 10-20 seconds)
- ⚠️ **Important**: Don't send next requests until previous one completes

#### 2. Send Opening Message

Visit:
```
http://127.0.0.1:8216/opener
```

This will:
- Open your latest match's profile
- Generate an AI-powered opening message
- Send it automatically

#### 3. Respond to Messages

When a match responds, visit:
```
http://127.0.0.1:8216/respond
```

This will:
- Open the first unread message
- Generate a contextual response
- Send it automatically

**Advanced**: Respond to a specific match:
```
http://127.0.0.1:8216/respond/3
```
(Replace `3` with the match number from your conversations list)

### Profile Data Collection

TinderGPT can extract comprehensive profile data using two methods:

#### Method 1: Screenshot-Based Extraction (Recommended) 🖼️

**Advantages:**
- ✅ More reliable (doesn't break when Tinder updates)
- ✅ Captures everything visible on screen
- ✅ Works with mobile web version

**Steps:**
1. Navigate to the profile page (in Firefox window)
2. Ensure all information is visible (scroll down if needed)
3. Visit:
   ```
   http://127.0.0.1:8216/download_profile_screenshot
   ```

This will:
- Take a full-page screenshot
- Send it to Gemini AI for analysis
- Extract all profile data
- Save to `downloaded_profiles/` directory

**What gets extracted:**
- Name, age, verification status
- Bio and "About me"
- Essentials (distance, height, job, location, pronouns, languages)
- Lifestyle (pets, drinking, workout, sleeping habits)
- Interests
- Full page screenshot

#### Method 2: Traditional XPath Extraction

Visit:
```
http://127.0.0.1:8216/download_profile
```

This method uses XPath selectors to extract data directly from page elements.

#### Method 3: Extract from Matches List

Automatically open and extract data from a specific match:
```
http://127.0.0.1:8216/download_profile_from_matches/3
```

(Replace `3` with the match number in your Matches list)

## 📡 API Endpoints

### Core Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Check if server is running |
| `/start_tnd` | GET | Open Tinder in browser |
| `/opener` | GET | Send opening message to latest match |
| `/opener/{girl_nr}` | GET | Send opening message to specific match |
| `/respond` | GET | Respond to first unread message |
| `/respond/{girl_nr}` | GET | Respond to specific match |
| `/respond_all` | GET | Respond to all unread messages |

### Profile Data Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/download_profile` | GET | Extract and download profile data (XPath method) |
| `/download_profile_screenshot` | GET | Extract profile data using screenshot + Gemini |
| `/download_profile_from_matches/{nr}` | GET | Open match and extract data |
| `/extract_profile` | GET | Extract data only (no download) |
| `/extract_profile_screenshot` | GET | Extract via screenshot (no save) |

### Utility Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/reload` | GET | Reload AI prompts without restarting server |

## 🎯 Advanced Features

### Screenshot-Based Extraction

This feature uses Google Gemini Vision to analyze screenshots and extract data.

**Benefits:**
- No dependency on XPath selectors
- Captures visual elements (icons, badges)
- More resilient to UI changes
- Can extract information from mobile web version

**Usage:**
```bash
# 1. Navigate to profile in Firefox window
# 2. Ensure all content is visible
# 3. Call the endpoint:
http://127.0.0.1:8216/download_profile_screenshot
```

**Output:**
```
downloaded_profiles/
└── ProfileName_20250101_120000/
    ├── profile_data.json          # All extracted data
    └── full_page_screenshot.png   # Full page screenshot
```

### Mobile Device Simulation

Simulate mobile device views for better mobile web experience:

```python
from driver.driver import start_driver_mobile
from driver.connectors.tnd_conn import TinderConnector

# Start mobile browser
driver = start_driver_mobile(head=True, device_name="iPhone 12 Pro")

# Use as normal
connector = TinderConnector(driver)
```

Supported devices:
- iPhone 12 Pro (390x844)
- Samsung Galaxy S21 (360x800)

## 🐛 Troubleshooting

### Common Issues

#### 1. "TimeoutException" or "NoSuchElementException"

**Symptoms**: Errors when using `/opener` or `/respond`

**Solutions**:
1. **Check login status**:
   - Look at Firefox window
   - Ensure you're logged into Tinder
   - Check for login page

2. **Wait for page load**:
   - After `/start_tnd` returns 200, wait 10-20 seconds
   - Ensure Tinder page is fully loaded
   - Look for navigation tabs (Matches, Messages)

3. **Manual navigation test**:
   - Click "Matches" tab manually in Firefox
   - If matches are visible, page is loaded
   - Try endpoint again

4. **Check terminal output**:
   - Look for "Current URL" in terminal
   - Should show `tinder.com` (not login page)

#### 2. Gemini API Errors

**Symptoms**: "API_KEY_INVALID" or "403" errors

**Solutions**:
1. Test API key:
   ```bash
   python test_gemini_api.py
   ```

2. Check `.env` file:
   - Ensure `GOOGLE_API_KEY=` has no extra spaces
   - Verify key is correct

3. Check API quota:
   - Visit [Google AI Studio](https://ai.google.dev/)
   - Check if quota is exceeded

#### 3. Profile Extraction Fails

**Symptoms**: Empty data or extraction errors

**Solutions**:
1. **For screenshot method**:
   - Ensure page is fully loaded
   - Scroll down to see all content
   - Check screenshot in `screenshots/` folder

2. **For XPath method**:
   - Tinder may have updated UI
   - Try screenshot method instead
   - Check browser console for errors

3. **Check profile visibility**:
   - Ensure you can see the profile in Firefox window
   - Profile must be fully loaded

#### 4. Firefox Profile Issues

**Symptoms**: Browser doesn't open or login lost

**Solutions**:
1. Verify profile path:
   - Should be: `TinderGPT/driver/FirefoxProfile`
   - Check if folder exists

2. Re-login to Tinder:
   - Open Firefox profile manually
   - Navigate to tinder.com
   - Log in again
   - Keep browser open

#### 5. Airtable Connection Errors

**Symptoms**: "AIRTABLE_TOKEN invalid" errors

**Solutions**:
1. Verify token:
   - Check token in Airtable Developer Hub
   - Ensure it hasn't expired
   - Regenerate if needed

2. Check workspace ID:
   - Verify ID in browser address bar
   - Remove any trailing characters

## 💡 Best Practices

### 1. Profile Data Collection

- **Use screenshot method** for most reliable extraction
- **Scroll through profile** before extracting to capture all info
- **Wait for images to load** before taking screenshots
- **Review extracted data** in JSON files to verify accuracy

### 2. Message Automation

- **Monitor conversations** - Check messages regularly
- **Review AI responses** - Ensure they make sense
- **Adjust prompts** if needed (in `AI_logic/prompts/`)
- **Use `/reload`** to test prompt changes without restart

### 3. Maintenance

- **Keep dependencies updated**:
  ```bash
  pip install --upgrade -r requirements.txt
  ```

- **Test API regularly**:
  ```bash
  python test_gemini_api.py
  ```

- **Backup profile data** from `downloaded_profiles/`

- **Monitor Airtable** for conversation history

### 4. Ethics & Legal

⚠️ **Important**: When going on dates arranged by TinderGPT:

- **Inform your match** that you're using AI assistance
- **Be transparent** about automation
- **Respect boundaries** and consent
- **Follow Tinder's Terms of Service**

## 📁 Project Structure

```
TinderGPT/
├── AI_logic/              # AI conversation logic
│   ├── prompts/          # AI prompt templates
│   ├── opener.py         # Opening message generation
│   ├── respond.py        # Response generation
│   └── profile_evaluator.py  # Profile analysis
├── driver/               # Browser automation
│   ├── connectors/       # Platform connectors (Tinder, Bumble, etc.)
│   └── FirefoxProfile/   # Firefox profile data
├── downloaded_profiles/  # Extracted profile data
├── screenshots/          # Screenshot storage
├── main.py              # Main server application
├── test_gemini_api.py   # API testing script
└── requirements.txt     # Python dependencies
```

## 🧪 Testing

### Test Gemini API

```bash
python test_gemini_api.py
```

Expected output:
```
✅ API密钥检查: ✅ 通过
✅ 直接API调用: ✅ 通过
✅ LangChain调用: ✅ 通过
✅ 多模态调用: ✅ 通过

🎉 所有测试通过！Gemini API工作正常！
```

### Test Profile Extraction

1. Start server: `python main.py --head`
2. Open Tinder: `http://127.0.0.1:8216/start_tnd`
3. Navigate to a profile
4. Extract: `http://127.0.0.1:8216/download_profile_screenshot`
5. Check `downloaded_profiles/` for results

## 📝 Additional Documentation

- **[HOW_TO_COLLECT_PROFILE_DATA.md](HOW_TO_COLLECT_PROFILE_DATA.md)** - Detailed guide for collecting profile data
- **[HOW_TO_USE_SCREENSHOT_EXTRACTION.md](HOW_TO_USE_SCREENSHOT_EXTRACTION.md)** - Screenshot extraction guide

## 🤝 Contributing

Contributions are welcome! Areas for improvement:

- Improving AI prompts and conversation quality
- Adding support for other dating platforms
- Enhancing profile data extraction
- UI improvements
- Bug fixes and optimizations

When improving prompts or scripts in `AI_logic/`, use:
```
http://127.0.0.1:8216/reload
```
This reloads changes without restarting the server.

## 📄 License

See [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Google Gemini AI for conversation generation
- Airtable for data storage
- Selenium for browser automation

## ⚠️ Disclaimer

This tool is for educational purposes. Use responsibly and ethically. Always inform your matches if you're using automation. Respect Tinder's Terms of Service and user privacy.

---

**Happy Dating! 🎉**

For issues or questions, please open an issue on GitHub.

