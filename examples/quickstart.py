"""Needs LOOPLING_API_KEY and the requests package."""
import os
import time

import requests

API = "https://loopling.ai/v1/films"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

res = requests.post(
    API,
    headers={**HEADERS, "Idempotency-Key": "film-001"},
    json={
        "brief": "A launch film for a ceramic pour-over kettle: "
        "morning light, slow pours, one line of voice at the end.",
        "seconds": 30,
        "reference_image_urls": ["https://example.com/kettle.jpg"],
    },
)
res.raise_for_status()
film_id = res.json()["id"]

while True:
    film = requests.get(f"{API}/{film_id}", headers=HEADERS).json()
    if film["status"] == "delivered":
        break
    if film["status"] == "awaiting_approval":
        raise SystemExit(f"Waiting for your yes: ${film['price']['usd']}. POST {API}/{film_id}/approve")
    if film["status"] in ("failed", "cancelled"):
        raise RuntimeError((film.get("error") or {}).get("message", film["status"]))
    time.sleep(60)

with open("film.mp4", "wb") as f:
    f.write(requests.get(f"{API}/{film_id}/content", headers=HEADERS).content)
