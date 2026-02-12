from flask import Flask, Response
import requests
from itertools import cycle
from threading import Lock

app = Flask(__name__)

BACKENDS = [
    "http://127.0.0.1:5001",
    "http://127.0.0.1:5002",
]

_rr = cycle(BACKENDS)
_lock = Lock()

def is_healthy(base_url: str, timeout: float = 0.6) -> bool:
    try:
        r = requests.get(f"{base_url}/health", timeout=timeout)
        return r.status_code == 200
    except requests.RequestException:
        return False

def pick_backend() -> str | None:
    """
    Round Robin: intenta escoger el siguiente backend saludable.
    Si el que toca está caído, lo salta y prueba con el otro.
    """
    with _lock:
        candidates = len(BACKENDS)
        for _ in range(candidates):
            url = next(_rr)
            if is_healthy(url):
                return url
    return None

@app.get("/")
def proxy_root():
    backend = pick_backend()
    if backend is None:
        return Response("No hay servicios disponibles (A y B caídos).", status=503)

    try:
        r = requests.get(f"{backend}/", timeout=2)
        return Response(
            r.content,
            status=r.status_code,
            content_type=r.headers.get("Content-Type", "application/json"),
        )
    except requests.RequestException:
        # Si justo se cayó al momento de llamar, reintenta una vez con otro backend
        backend2 = pick_backend()
        if backend2 is None:
            return Response("No hay servicios disponibles.", status=503)

        r2 = requests.get(f"{backend2}/", timeout=2)
        return Response(
            r2.content,
            status=r2.status_code,
            content_type=r2.headers.get("Content-Type", "application/json"),
        )

if __name__ == "__main__":
    # Corre en puerto 8080
    app.run(host="0.0.0.0", port=8080)