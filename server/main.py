import uuid
import threading
import time
import urllib.request
import uvicorn
from fastapi import FastAPI
from fastapi.responses import HTMLResponse

app = FastAPI()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/targets")
def targets():
    return {
        "endpoints": [
            "/site/wordpress",
            "/site/react",
            "/site/django",
            "/site/rails",
            "/site/nextjs",
            "/site/clean",
        ]
    }


@app.get("/site/wordpress")
def wordpress_site():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="generator" content="WordPress 6.4">
<link rel="stylesheet" href="/wp-content/themes/twentytwenty/style.css">
<link rel="stylesheet" href="/wp-content/plugins/contact-form-7/style.css">
<title>My WordPress Site</title>
</head>
<body>
<div id="page">
<header id="masthead">
<nav class="main-navigation"></nav>
</header>
<main id="main">
<script src="/wp-includes/js/jquery/jquery.min.js"></script>
<script src="/wp-content/themes/twentytwenty/js/index.js"></script>
</main>
</div>
</body>
</html>"""
    headers = {
        "Server": "Apache/2.4.57 (Ubuntu)",
        "X-Powered-By": "PHP/8.1.29",
        "Set-Cookie": "wordpress_logged_in_abc123def=user%7C1234567890%7Cabcdef; path=/; HttpOnly",
    }
    return HTMLResponse(content=html, headers=headers)


@app.get("/site/react")
def react_site():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<link rel="icon" href="/favicon.ico">
<title>React App</title>
<link href="/static/css/main.abc123.chunk.css" rel="stylesheet">
</head>
<body>
<noscript>You need to enable JavaScript to run this app.</noscript>
<div id="root" data-reactroot=""></div>
<script src="/static/js/2.abc123.chunk.js"></script>
<script src="/static/js/main.def456.chunk.js"></script>
</body>
</html>"""
    headers = {
        "X-Powered-By": "Express",
        "Cache-Control": "no-cache",
    }
    return HTMLResponse(content=html, headers=headers)


@app.get("/site/django")
def django_site():
    csrf_token = "AbCdEfGhIjKlMnOpQrStUvWxYz1234567890ab"
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Django Application</title>
<link rel="stylesheet" href="/static/admin/css/base.css">
</head>
<body>
<form method="post" action="/login/">
<input type="hidden" name="csrfmiddlewaretoken" value="{csrf_token}">
<label>Username: <input type="text" name="username"></label>
<label>Password: <input type="password" name="password"></label>
<button type="submit">Sign in</button>
</form>
</body>
</html>"""
    headers = {
        "Server": "gunicorn/20.1.0",
        "X-Frame-Options": "SAMEORIGIN",
        "X-Content-Type-Options": "nosniff",
        "Set-Cookie": f"csrftoken={csrf_token}; expires=Mon, 11 Aug 2027 00:00:00 GMT; Max-Age=31449600; Path=/; SameSite=Lax",
        "Referrer-Policy": "same-origin",
    }
    return HTMLResponse(content=html, headers=headers)


@app.get("/site/rails")
def rails_site():
    session_id = "eyJfcmFpbHMiOnsibWVzc2FnZSI6IkJBaEpJaWxoWkdGMFlTNXJiSFZzWlM1emRHRmpheTVwYnlJNkJrVkEifX0="
    request_id = str(uuid.uuid4())
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="csrf-token" content="abc123railstoken456def">
<title>Rails Application</title>
<link rel="stylesheet" href="/assets/application-abc123.css">
</head>
<body>
<form action="/sessions" method="post">
<input type="hidden" name="authenticity_token" value="abc123railstoken456def">
<input type="text" name="user[email]" placeholder="Email">
<input type="password" name="user[password]" placeholder="Password">
<button type="submit">Login</button>
</form>
<script src="/assets/application-def456.js"></script>
</body>
</html>"""
    headers = {
        "Server": "nginx/1.24.0",
        "X-Runtime": "0.032",
        "X-Request-Id": request_id,
        "Set-Cookie": f"_myapp_session={session_id}; path=/; HttpOnly; SameSite=Lax",
        "Vary": "Accept, Accept-Encoding, Origin",
    }
    return HTMLResponse(content=html, headers=headers)


@app.get("/site/nextjs")
def nextjs_site():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Next.js Application</title>
<link rel="preload" href="/_next/static/css/styles.abc123.css" as="style">
<link rel="stylesheet" href="/_next/static/css/styles.abc123.css">
</head>
<body>
<div id="__next">
<main><h1>Welcome to Next.js!</h1></main>
</div>
<script id="__NEXT_DATA__" type="application/json">
{"props":{"pageProps":{}},"page":"/","query":{},"buildId":"abc123"}
</script>
<script src="/_next/static/chunks/webpack.js"></script>
<script src="/_next/static/chunks/main.js"></script>
<script src="/_next/static/chunks/pages/index.js"></script>
</body>
</html>"""
    headers = {
        "X-Powered-By": "Next.js",
        "Cache-Control": "private, no-cache, no-store, max-age=0, must-revalidate",
    }
    return HTMLResponse(content=html, headers=headers)


@app.get("/site/clean")
def clean_site():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>My Website</title>
<link rel="stylesheet" href="/styles.css">
</head>
<body>
<main>
<h1>Welcome</h1>
<p>This is a standard web page with no framework-specific indicators.</p>
<form method="post" action="/contact">
<label>Name: <input type="text" name="name"></label>
<label>Message: <textarea name="message"></textarea></label>
<button type="submit">Send</button>
</form>
</main>
<script src="/app.js"></script>
</body>
</html>"""
    headers = {
        "Cache-Control": "no-cache",
    }
    return HTMLResponse(content=html, headers=headers)


def start(port: int = 3000):
    config = uvicorn.Config(app, host="127.0.0.1", port=port, log_level="error")
    server = uvicorn.Server(config)
    thread = threading.Thread(target=server.run, daemon=True)
    thread.start()
    for _ in range(20):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/health")
            break
        except Exception:
            time.sleep(0.2)
    return server


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=3000)
