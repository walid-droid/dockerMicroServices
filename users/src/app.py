import os

from flask import Flask, jsonify

from backend import data
from backend.routes import api


app = Flask(__name__)
app.register_blueprint(api, url_prefix="/users")
data.init_db()


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5002)), debug=True)