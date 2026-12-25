from flask import Flask, jsonify, render_template
import os
import socket

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html", hostname=socket.gethostname(),
                           environment=os.getenv("APP_ENV", "production"))

@app.get("/health")
def health():
    return jsonify(status="healthy"), 200

@app.get("/api")
def api():
    return jsonify(message="Hello from the Python DevOps application!",
                   hostname=socket.gethostname(),
                   environment=os.getenv("APP_ENV", "production")), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
