# How This Website Works

A beginner architecture lesson for our student check-in board.

## 1. Start with a Static Website

You already know the first version of a website: **HTML + CSS**.

- **HTML** describes the content: headings, paragraphs, forms, and lists.
- **CSS** describes the appearance: colors, spacing, sizes, and layout.
- The browser reads these files and draws the page on your screen.

```mermaid
flowchart LR
    A[HTML file] --> C[Web browser]
    B[CSS file] --> C
    C --> D[Web page on screen]
```

A static website is like a printed poster. Every visitor receives the same files,
unless someone edits the files and publishes a new version.

### What happens when you visit a static site?

1. You type a web address.
2. The browser asks a web server for files.
3. The server sends back HTML and CSS.
4. The browser combines them and displays the page.

```mermaid
sequenceDiagram
    participant Student as Student's browser
    participant Host as Web server
    Student->>Host: Please send index.html
    Host-->>Student: Here is the HTML
    Student->>Host: Please send style.css
    Host-->>Student: Here is the CSS
    Student->>Student: Build and display the page
```

## 2. Why Do We Need Storage?

A static page cannot remember that somebody visited it. To remember information,
we need **storage**.

Examples of information a website might store:

- A student's daily check-in
- A student's score
- A shopping cart
- A login account
- A comment on a video

A website that creates or changes content using information is called a **dynamic
website**. The page can be different for different people or at different times.

```mermaid
flowchart LR
    U[Visitor] --> W[Website]
    W --> S[(Storage)]
    S --> W
    W --> P[New HTML page]
    P --> U
```

For our check-in board, the important difference is:

- Static page: everyone sees a page written in advance.
- Dynamic page: the server reads students and check-ins, then builds the page when it is requested.

### What happens when someone checks in?

```mermaid
sequenceDiagram
    participant Browser
    participant Server
    participant Database
    Browser->>Server: Send student ID and message
    Server->>Database: Save check-in and date
    Database-->>Server: Saved successfully
    Server-->>Browser: Redirect to the board
    Browser->>Browser: Display the new check-in
```

## 3. Why Does Storage Need Server-Side Hosting?

The browser is on the visitor's device. If the browser saved check-ins only
there, each visitor would see different data. One student's check-in would not
be visible to anyone else.

The **server** is a computer connected to the internet that runs the website's
code. Because the server is shared, it can use one shared database for all
visitors.

```mermaid
flowchart TD
    A[Many visitors] --> B[One server on the internet]
    B --> C[One shared database]
    C --> B
    B --> A
```

Do not put secret database passwords or trusted decisions in browser code. Browser
code can be viewed and changed by the visitor. Server-side code runs on the server
and can safely control access to stored information.

### Our website's server-side tools

- **Python** is the programming language.
- **Flask** is a Python web framework. It connects web addresses to Python functions.
- **SQLite** is a small database stored in a file, used when running locally.
- **TursoDB** is the hosted database used when the Turso environment settings are present.
- **Gunicorn** runs the Flask application on Render.
- **Render** hosts the running server so people can visit it online.

The app uses the same plain SQL either way, through the `run(sql, params)`
helper in `app.py`. It creates and reads the `students` and `checkins` tables,
and joins them to show each student's name with their check-in.

```mermaid
flowchart LR
    R[Visitor browser] -->|HTTP request| F[Flask app in Python]
    F -->|run SQL| D{Database choice}
    D -->|No Turso URL| Q[(Local SQLite file)]
    D -->|Turso URL set| T[(TursoDB over HTTP)]
    Q -->|Rows| F
    T -->|Rows| F
    F -->|HTML response| R
```

### How the Turso auth token is stored

The app reads `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` from environment
variables in `config.py`. When using Turso, the app passes both values to the
Turso HTTP client. The token is not stored in the database, source code, or
browser page.

- On Render, set both values in the web service's **Environment** settings.
- Locally, set them in the terminal session before starting the app.
- Never commit the token to Git or paste it into a public page or repository.

The database URL switches the app to Turso mode. With no URL set, the app uses
the local SQLite file instead.

### Important hosting note

The normal application filesystem on Render is temporary. A local SQLite file
can be used for practice, but it does not persist across redeploys unless the
service has a Render **Persistent Disk**. When the app uses TursoDB, the data
lives in the hosted database instead.

## 4. Server-Side HTML Rendering

Our browser does not receive a finished list of check-ins in advance. Flask reads
the database first, then sends the data to a template.

The template is `templates/index.html`. It contains normal HTML plus Jinja template
instructions such as this loop:

```html
{% for checkin in checkins %}
  <li><strong>{{ checkin.name }}</strong>: {{ checkin.message }}</li>
{% endfor %}
```

The server replaces the Jinja instructions with real HTML before sending the page.
The browser receives ordinary HTML and CSS; it does not need to know Python or SQL.

```mermaid
sequenceDiagram
    participant Browser
    participant Flask as Flask and Python
    participant DB as Selected database
    participant Jinja as Jinja HTML template
    Browser->>Flask: GET /
    Flask->>DB: SELECT students and recent check-ins
    DB-->>Flask: Student names, messages, and dates
    Flask->>DB: Count check-ins by date
    DB-->>Flask: Daily counts
    Flask->>Jinja: Fill index.html with board and calendar
    Jinja-->>Flask: Finished HTML
    Flask-->>Browser: HTML and CSS
    Browser->>Browser: Display check-in board
```

## 5. How This Website Runs on Render

Render keeps a copy of this project, installs the packages in
`requirements.txt`, and starts the application with:

```bash
gunicorn app:app
```

The first `app` means the file `app.py`. The second `app` means the Flask
application object inside that file.

```mermaid
flowchart TD
    G[GitHub repository] -->|Render downloads code| R[Render service]
    R -->|runs| Gun[Gunicorn]
    Gun -->|imports| Py[app.py Flask application]
    Py --> Choice{config.py switch}
    Choice -->|Local| SQLite[(SQLite file)]
    Choice -->|Turso settings| Turso[(TursoDB over HTTP)]
    Visitor[Visitor browser] -->|HTTPS request| R
    R -->|routes request| Py
    Py -->|HTML response| Visitor
```

### A complete visit to the current website

1. A visitor opens the Render URL.
2. Render sends the request to Gunicorn.
3. Gunicorn passes it to the Flask application in `app.py`.
4. Flask receives the `/` route request.
5. Python uses `run(sql, params)` to read from the selected database.
6. Flask gives the results to the Jinja template.
7. Jinja produces HTML containing check-ins and the calendar.
8. Flask sends the HTML to the browser.
9. The browser applies `static/style.css` and displays the page.

When someone adds a student or checks in, the browser sends a `POST` request to
`/add_student` or `/checkin`. Python reads the form, runs an SQL `INSERT`, and
redirects the browser back to the board.

## 6. A Simple Learning Path

### Learn Python basics

Start with variables, strings, lists, conditions, loops, and functions:

- [W3Schools Python Tutorial](https://www.w3schools.com/python/)
- [Python for Beginners](https://www.python.org/about/gettingstarted/)

Then learn the web framework used by this project:

- [Flask Quickstart](https://flask.palletsprojects.com/en/stable/quickstart/)
- [Jinja Template Designer Documentation](https://jinja.palletsprojects.com/en/stable/templates/)

### Learn SQL basics

Practice the ideas used by the check-in board: tables, rows, `SELECT`, `INSERT`,
`JOIN`, and `WHERE`.

- [W3Schools SQL Tutorial](https://www.w3schools.com/sql/)
- [SQLBolt interactive lessons](https://sqlbolt.com/)
- [SQLite SQL language documentation](https://www.sqlite.org/lang.html)

### Learn the server-side idea

- [MDN: Server-side website programming](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side)
- [MDN: Introduction to the server side](https://developer.mozilla.org/en-US/docs/Learn_web_development/Extensions/Server-side/First_steps/Introduction)

## Big Idea

HTML and CSS show information. Python decides what should happen. SQL stores
information. A server connects them so many visitors can share the same website
and the same data.
