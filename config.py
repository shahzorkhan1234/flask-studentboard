"""
Configuration — the one place that decides WHERE our data is stored.

This is the "feature switch". The app can store its data in two places:

  1. A local SQLite file  (great for learning on your own computer)
  2. Turso                (a free cloud database that remembers forever)

You don't edit this file to switch. Instead, the switch flips
automatically based on whether the Turso secrets exist:

  - No Turso secrets set  -> use the local file  (local.db)
  - Turso secrets set     -> use Turso

That way the same code runs on your laptop AND on Render, and you never
put passwords in your code. On Render you add the two secrets in the
Environment tab (see README) and the app starts using Turso on its own.
"""
import os

# The two secrets. They are read from "environment variables" so they
# never live in the code. On your computer you can set them in the
# terminal; on Render you set them in the Environment tab.
TURSO_DATABASE_URL = os.environ.get("TURSO_DATABASE_URL")
TURSO_AUTH_TOKEN = os.environ.get("TURSO_AUTH_TOKEN")

# THE SWITCH: are we using Turso? Yes, only if the URL is present.
USE_TURSO = bool(TURSO_DATABASE_URL)

# Where the local file lives when we are NOT using Turso.
LOCAL_DB_FILE = "local.db"
