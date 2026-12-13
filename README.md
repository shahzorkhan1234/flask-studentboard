# Student Daily Check-in Board

A tiny website with a **Python backend**, an **HTML/CSS front end**, and a
**real database**. Anyone who signs it is saved for everyone to see — because
the data lives on the server, not in one browser.

## The four parts

| File | Job |
|------|-----|
| `templates/index.html` | The page people see (front end) |
| `static/style.css` | How the page looks (front end) |
| `app.py` | The Python server: routes + database (back end) |
| `config.py` | The **feature switch**: decides where data is stored |
| local file **or** Turso | The database (storage) |

## Where is the data stored? (the feature switch)

The old guestbook kept its data in a file *inside* the app. That file got
erased every time Render restarted. Now `config.py` holds a **switch**
that chooses the storage location automatically:

- **No Turso secrets set** → data goes in a local file (`local.db`).
  Perfect for practicing on your own computer.
- **Turso secrets set** → data goes to **Turso**, a free cloud database
  that *remembers forever*, even when Render restarts.

The important part: **the SQL in `app.py` is exactly the same either
way.** Turso is SQLite, so everything you learned on w3schools still
works. Only the *location* changes.

## Run it on your own computer

```bash
pip install -r requirements.txt
python app.py
```

Then open the link it prints (usually http://127.0.0.1:5000).

## How the pieces talk to each other

1. You open `/` → `app.py` reads students and recent check-ins → fills in `index.html` → browser shows it.
2. You add a student or check in → the matching route saves it → page reloads.
3. Use **Add sample data** to add the two example students and randomized check-ins for the last seven days.

## Deploy it live (Render)

1. Push this folder to a GitHub repo.
2. Open [Render's Git provider instructions](https://render.com/docs/git-provider) and sign in to Render.
3. When Render asks to connect GitHub, choose **Connect GitHub** and authorize Render to access your GitHub account.
4. If GitHub asks which repositories Render can access, choose **Only select repositories** and add this guestbook repository, or choose **All repositories** if that is appropriate for your account.
5. Return to Render and choose **New → Web Service**. Select **Connect a repository** and choose this GitHub repository.
6. If the repository does not appear, open your Render account settings, reconnect GitHub, and update the repository access permissions.
7. Build command: `pip install -r requirements.txt`
8. Start command: `gunicorn app:app`
9. Deploy. You get a public URL to share.

At this point the site works, but it's still using the throwaway local
file — restart it and the check-ins vanish. Fix that with Turso below.

## Give it a permanent memory with Turso

### 1. Make a free Turso database

1. Go to **turso.tech** and sign up (you can use your GitHub account).
2. Create a new **database**. Name it something like `studentboard`.

### 2. Get your two secrets

A cloud database needs two things so only *your* app can open it:

- **Database URL** — the address of your database (starts with `libsql://`).
- **Auth token** — like a password.

In your Turso database's page:

1. Copy the **Database URL**.
2. Create a **token** (look for "Create Token" / "Generate Token") and
   copy it. ⚠️ You usually see a token only once — copy it right away.

Never put these in your code or on GitHub — they are passwords.

### 3. Add the secrets to Render

1. On render.com, open your web service → **Environment** tab.
2. Add two **Environment Variables**:

   | Key | Value |
   |-----|-------|
   | `TURSO_DATABASE_URL` | the `libsql://…` URL you copied |
   | `TURSO_AUTH_TOKEN` | the token you copied |

3. Click **Save Changes**. Render redeploys automatically.

That's it — `config.py` sees the secrets and flips the switch to Turso on
its own. No code change needed.

### 4. Prove it remembers

1. Open your live site and add a student check-in.
2. On Render, click **Manual Deploy → Deploy latest commit** (this
   restarts the app — what used to erase everything).
3. Reload the site. **Your check-in is still there.** 🎉

### Practicing against Turso from your own computer (optional)

With no secrets set, `python app.py` uses the local file. To use the real
Turso database from your laptop, set the secrets in your terminal first:

```bash
export TURSO_DATABASE_URL="libsql://your-database-url"
export TURSO_AUTH_TOKEN="your-token"
python app.py
```

(On Windows use `set` instead of `export`.)

## Expand it with GitHub Copilot — try these prompts

- "Add a delete button next to each check-in"
- "Add a column to store the time each person checked in"
- "Only show the 10 most recent check-ins"
- "Add a text box to search check-ins by student name"
- "Give each check-in a random background color"

Change one thing, run it, see what happens. That's the whole game.
