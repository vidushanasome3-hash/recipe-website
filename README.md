# The Saffron Table

A local recipe website with category navigation and a SQLite database.

## Run locally

Requires Python 3. From this repository's directory, run:

```sh
python3 app.py
```

On Windows, use `py app.py` if `python3` is unavailable. Open
[http://127.0.0.1:3000](http://127.0.0.1:3000). Press Ctrl+C to stop the server.
Use `python3 app.py --port 3001` if port 3000 is in use.

The first launch creates `recipes.sqlite3` next to the server and seeds it from
`recipes.json`. The browser reads the recipes from SQLite through
`/api/recipes`. Subsequent launches preserve edits made to the database.
