A platform where people can give away food with a good expiration date for free to those who need it.
An OLIO-like platform, but as a simple local MVP.

## How to run

### Requirements

- [uv](https://docs.astral.sh/uv/) — Python and dependencies
- Docker — for the PostgreSQL database
- gettext — for translations (`sudo apt install gettext`)

### First setup

```bash
# 1. Install dependencies
uv sync

# 2. Create the secrets file and fill in SECRET_KEY and the database settings
cp src/ShareFood/settings/_secrets.py.dist src/ShareFood/settings/_secrets.py

# 3. Create .env with POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD
#    (the same values as in _secrets.py), then start the database
docker compose up -d

# 4. Create the tables
cd src/ShareFood
uv run python manage.py migrate
```

### Everyday development — `runserver`

```bash
cd src/ShareFood
uv run python manage.py runserver
```

Open http://127.0.0.1:8000/. The server reloads by itself when you save a file.

### Production-like run — Gunicorn

Use this to check how the site works on a real server.

```bash
cd src/ShareFood
uv run python manage.py collectstatic --noinput   # copy CSS into staticfiles/
uv run gunicorn ShareFood.wsgi:application --bind 127.0.0.1:8000
```

- Gunicorn does not reload by itself: stop it with `Ctrl+C` and start again after changes.
- CSS is served by WhiteNoise from `staticfiles/`. Run `collectstatic` again after changing CSS.

| | `runserver` | Gunicorn |
|---|---|---|
| Use for | everyday development | checking before deploy, real server |
| Reloads on save | yes | no |
| Serves CSS | by itself | through WhiteNoise |

### Translations (en, ru, ro, uk)

```bash
cd src/ShareFood
uv run python manage.py makemessages -l ru -l ro -l uk --ignore=media
# translate msgstr in locale/<lang>/LC_MESSAGES/django.po, check for "fuzzy"
uv run python manage.py compilemessages
```

Commit both `.po` and `.mo` files.

### Tests

```bash
uv run pytest -q     # from the project root
```
