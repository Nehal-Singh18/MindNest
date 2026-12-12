
# MindNest
#### Video Demo:  <URL HERE>
#### Description:
MindNest is a web app for writing and revising study notes. It is built with
Python, Flask, SQLite, HTML, CSS (Bootstrap) and JavaScript.

Users can register, log in, and add, view and delete their own notes. Each
user's notes are private to their account. Each note has a **Summarise** button
that uses Google's Gemini API to turn it into a few short bullet points, so
revising before exams is quicker.

#### Features
* Lets User add and delete notes
* Lets User to edit already saved notes
* Summarize notes option
* Account creation for people

#### Setup & Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2.A free Gemini API key from [Google AI Studio](https://aistudio.google.com) (only needed for the Summarise button; everything else works without it)

3. Create the database:
   ```bash
   python -c "import sqlite3; sqlite3.connect('users.db').executescript(open('schema.sql').read())"
   ```
4. (Optional) Set your API key. In PowerShell:
   ```bash
   setx GEMINI_API_KEY "your-key-here"
   ```
   Then close and reopen the terminal. If no key is set, the app still runs and the Summarise button shows a message that AI is off.

5. Start the app:
   ```bash
   flask run
   ```

6. Open the local port in your browser, register an account and add a note


#### Usage
1. **Register.** Click *Register*, choose a username and a password of at least
   8 characters, and confirm it. You are then sent to the login page.
   If there's a missing username or password or if the password does not match the confirmed password, you will be redirected to an error apology.

2. **Log in.** Enter your username and password. After logging in you land on
   the home page, which has cards linking to your notes.

3. **Add a note.** Open *My Notes*, type in the text box and click *Add Note*.
   The note appears as a card below the form, newest first.

4. **Summarise a note.** Click *✨ Summarise* on any card. The note is sent to
   Google's Gemini API and a short bullet-point summary appears inside the card.
   This needs `GEMINI_API_KEY` to be set (see Setup). Without it, the button
   shows a message that AI is off, and the rest of the app still works.

5. **Edit a note.** Click on the *text box* to edit the saved notes, and click save in order to save new content

6. **Delete a note.** Click *Delete* on a card to remove it permanently.

7. **Log out.** Click *Log Out* in the navigation bar.

Each user can only see, summarise and delete their own notes.

#### Files
- app.py: The main Flask application. It configures server-side sessions,
  provides a `get_db()` helper that opens `users.db`, and defines every route:
  `/register` and `/login` (which check and hash passwords), `/logout`,
  `/notes` (adds and lists the logged-in user's notes), `/delete/<id>`, and
  `/summarise/<id>`, which sends a note to the Gemini API and returns the
  summary as JSON. Every query on the notes table also checks `user_id`, so users
  can only reach their own notes.
- login.py: It includes the @login_required is a gatekeeper decorator that blocks logged-out users from accessing a specific route, redirecting them to a login page instead. Also includes the apology message generator function
- schema.sql: Sqlite commands to make the tables used in the site to store data (users and notes table) 
- requirements.txt: required dependencies of python. Can be installed using pip install -r requirements.txt
- templates/layout.html: Main layout reference for all the other templates
- templates/index.html, login.html, register.html, notes.html, apology.html: templates used throughout the web app
- static/style.css: custom styles applied on the site to make it look better


#### Design Choices 

1. **Sqlite** is used in this project because it is a lightwieght database and can be easily integrated with python. It gives the web app permanent, structured storage in a single file without needing to install or run a separate database server.
Although SQLite is great for a project this size but isn't meant for many users writing at once.

2. **Hashing passwords** In this project passwords entered by the users are hashed similarly as done in the finance problem set. I hash passwords to protect user data if database is leaked, and also to validate password length on both the browser and server because browser checks can be easily bypassed.

3. **user_id** All users share one `notes` table, so
   `user_id` is the ownership tag. Even the delete route checks it
   (`WHERE id = ? AND user_id = ?`), so changing the number in the URL can't
   delete or summarise someone else's note.

4. **Ai Model** In this project I used the gemini-3.5-flash AI model as it is ideal for a Notes web app because it prioritizes low latency, cost efficiency, and strong text-processing quality for real-time user interactions.

#### AI Use 
I built the login and registration
system, including password hashing, from my own work and the with help from the finance pset.
I used Claude (Anthropic's AI assistant) through this project to check for errors, review design and give suggestions, and the Gemini
API is also a feature of the app itself.

**Examples**

1. **Notes feature.** I asked how to add notes for each user. Claude gave me an
   SQL table, a `/notes` route and a template. I changed it to use my own
   `get_db()` and `login_req`, and fixed typos in my redirects that broke it.
2. **Design and review.** Claude reviewed my `app.py` and found bugs, such as
   the wrong exception for duplicate usernames and a broken script in
   `layout.html`, which I fixed. 
