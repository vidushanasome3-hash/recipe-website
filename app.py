"""Serve the recipe collection on localhost with a SQLite database."""

import argparse
import json
import sqlite3
from contextlib import closing
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "recipes.sqlite3"
SEED = ROOT / "recipes.json"


def initialise_database():
    with closing(sqlite3.connect(DATABASE)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS recipes (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                time INTEGER NOT NULL CHECK (time > 0),
                serves INTEGER NOT NULL CHECK (serves > 0),
                ingredients TEXT NOT NULL,
                steps TEXT NOT NULL
            )
        """)
        if db.execute("PRAGMA user_version").fetchone()[0] == 0:
            for recipe in json.loads(SEED.read_text(encoding="utf-8")):
                row = dict(recipe)
                for field in ("ingredients", "steps"):
                    row[field] = json.dumps(row[field], ensure_ascii=False)
                db.execute("""
                    INSERT OR IGNORE INTO recipes
                    VALUES (:id, :name, :category, :time, :serves, :ingredients, :steps)
                """, row)
            db.execute("PRAGMA user_version = 1")


class RecipeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / "static"), **kwargs)

    def do_GET(self):
        if urlsplit(self.path).path != "/api/recipes":
            super().do_GET()
            return

        with closing(sqlite3.connect(DATABASE)) as db:
            db.row_factory = sqlite3.Row
            recipes = []
            for record in db.execute("SELECT * FROM recipes ORDER BY rowid"):
                recipe = dict(record)
                for field in ("ingredients", "steps"):
                    recipe[field] = json.loads(recipe[field])
                recipes.append(recipe)

        payload = json.dumps(recipes, ensure_ascii=False).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=3000)
    args = parser.parse_args()
    initialise_database()
    with ThreadingHTTPServer(("127.0.0.1", args.port), RecipeHandler) as server:
        print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
