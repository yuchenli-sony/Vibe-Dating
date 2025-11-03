<div align="center"><img src="/images/readme.gif" width="650" ></div>

# TinderGPT 
### Your automatic dating assistant

TinderGPT automates the process of writing and arranging dates with girls on Tinder, enabling you to generate romantic meetings with almost zero effort. Your only role is to like the profiles that catch your eye. After that, TinderGPT comes into the play. It initiates a conversation with the girl, using details from her profile, continues by building an emotional bond and highlighting your attractive traits, and finishes by arranging a meeting and giving you a push-up on your phone with her number.


## Installation
While for a regular (production hehe) use it's recommended to use Raspberry Pi, or any other computer that you can leave turned on day and night, I suggest to try application first on your PC. PC installation process is simplier and doesn't requeres having Raspberry Pi, while allow you to test application and decide if you want to use it further.

### PC Installation

2. Go to repository `cd TinderGPT`
3. Create virtual envinronment with `python -m venv env`
4. Activate envinronment with `env\Scripts\activate` on Windows or `source env/bin/activate` on Linux
5. Install dependencies `pip install -r requirements.txt`
6. Create new Firefox profile for application: 
In your Firefox browser (install Firefox if you have no) write `about:profiles` in the search field. The profile management page will open. Click "Create new profile". Proceed on profile creation window. Write name of your profile and choose profile folder to <path>/TinderGPT/driver/FirefoxProfile. Careful here - if you change profile name after choosing profile directory, it'll change you profile directory as well; so write profile name first and after it choose profile directory.
![Firefox profile creation](images/Profile_creation.png)
After profile is created, set up your old profile default again (it sets created profile default by default) an click "Launch profile in the new browser" under newly created profile.
7. Login to tinder. In opened window proceed to tinder.com and login to your account. Here will appear few windows asking about permission to localisation, enebling some features, ask about buying tinder gold. Close all that windows manually as TinderGPT will not manage it by it's own. Check out "messages" tab also and close windows that will appear here.
8. Change name of `.env.template` file to `.env` and open it with text editor.
9. Here we need to fullfil provided fields. After "Language" provide your language (language TinderGPT will write in) without any parenthesis. For example, in my case it looks like: `LANGUAGE=Polish`. Also provide city you living in after "City".
10. Provide your Google AI API key: Go to https://ai.google.dev/ (or Google AI Studio) and generate a Google AI API key. Add it to your `.env` file as `GOOGLE_API_KEY=your_api_key_here`.
11. Airtable:
Now we need to set up Airtable to TinderGPT be available remember informations about girls. Additional plus of Airtable is that memory will be common for diifferent devices if you'll use TInderGPT on more than one computer. Go to airtable.com and create account if you have no. Go to Yor profile icon -> "Developer Hub" -> "Personal access token" and create new token. Write some name, under the "scopes" choose all possible options. Under the scope choose "All current and future bases in all current and future workspaces". Paste it to .env file after "AIRTABLE_TOKEN=".
After to to main page -> "All workspaces" -> click on "My first workspace". When you entered workspace, at the adress bar of your browser you'll find workspace id as shown on the image. IMPORTANT: Question mark at the end is not part of the workspace id.
![Airtable workspace](images/Airtable_workspace.png)
Paste provided id after "AIRTABLE_WORKSPACE_ID=" on `.env` file.
12. Pushbullet: Pushbullet needed to get phone notification every time TinderGPT receives contact from girl. If you just testing application for a first time, you can skip that step for now and return to it later. Go to pushbullet.com, at "My account" create access token and paste it after "PUSHBULLET_API_KEY=". Install pushbullet app on your phone and connect it with computer.
13. Now you set up! 

### PC usage

1. Open TinderGPT folder in terminal. Activate environment as in step 4 of installation.
2. Start TinderGPT using `python main.py --head`. `--head` argument means we are starting it in head mode (non-headless) to see on our screen how it performs.
3. After TinderGPT browser window will appear, you'll see the server is running at `http://127.0.0.1:8216`.
4. Open another browser window and paste `http://127.0.0.1:8216/start_tnd` to open tinder. Wait until you get response "200" in browser, it will take a while. **Important**: Do not send next requests until you get response for a previous one.
5. Use `http://127.0.0.1:8216/opener` to TinderGPT send opening message to last matched girl. **Note**: Make sure you are logged into Tinder and the page is fully loaded before using this endpoint.
6. When girl respond, run `http://127.0.0.1:8216/respond`. TinderGPT will open first unreaded message and will continue conversation. Advanced: You can use `http://127.0.0.1:8216/respond/<girl_nr>`, where instead of <girl_nr> provide nr 1-8 of girl from conversations list. Useful where you occasionally clicked on girl that responded you and unreaded message sign disappeared.
7. Play around the app! When you get known with it, deploy it on raspberry for fully automatic usage.

**Troubleshooting**: 

If you get "TimeoutException" or "NoSuchElementException" errors when using `/opener`:

1. **Check if you're logged in**: 
   - Look at the Firefox window that opened
   - Make sure you see the Tinder main page (swiping interface or matches)
   - If you see a login page, you need to log in first

2. **Wait for page to load**:
   - After `/start_tnd` returns 200, wait 10-20 seconds
   - Make sure the Tinder page is fully loaded in the browser window
   - Look for the navigation tabs (Matches, Messages) at the top

3. **Manual navigation test**:
   - In the Firefox window, manually click on the "Matches" tab
   - If you can see matches, then the page is loaded correctly
   - Try `/opener` again after manually navigating to matches

4. **Check the terminal output**:
   - Look for the "Current URL" message in the terminal
   - Make sure it shows `tinder.com` (not login page)
   - The error message will show what strategy was tried

5. **If nothing works**:
   - Tinder may have updated their page structure
   - The XPath selectors may need to be updated for the current Tinder version
   - Check the browser window to see what the page structure looks like



## Contribution
While application is already working, there still a lot of things to improve. I'm appreciate if you want to contribute to the project. 

While improving prompts, pick-up rules knowledge base or scripts in AI_logic folder, use `localhost:8216/reload` to reload changes immidiatelly without restarting whole the application (which is time-consuming).