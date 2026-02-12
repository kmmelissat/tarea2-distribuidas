from flask import Flask, jsonify

app = Flask(__name__)

@app.get("/health")
def health():
    return "ok", 200

@app.get("/")
def root():
    return jsonify(service="A", message="Servicio A está respondiendo"), 200

if __name__ == "__main__":
    # Corre en puerto 5001
    app.run(host="0.0.0.0", port=5001)