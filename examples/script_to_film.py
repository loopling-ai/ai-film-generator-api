"""Your script in, the finished film out. You read every shot and the price before anything is filmed.

    python script_to_film.py my_script.txt 90

90 is the film's length in seconds, 15 to 900 here: a longer film is approved twice, see the guide.
Needs LOOPLING_API_KEY and the requests package.
"""
import os
import sys
import time
import uuid

import requests

API = "https://loopling.ai/v1/films"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}


def post(path, body):
    res = requests.post(API + path, headers={**HEADERS, "Idempotency-Key": str(uuid.uuid4())}, json=body)
    if not res.ok:
        raise SystemExit(res.json()["error"]["message"])
    return res.json()


with open(sys.argv[1], encoding="utf-8") as f:
    script = f.read()  # a screenplay, an episode, a shot list: up to 64,000 characters

film = post("", {"brief": script, "seconds": int(sys.argv[2]), "max_price_usd": 0})  # 0: it waits for your yes
print(f"{film['id']}: your script is being broken into shots.")

while film["status"] != "delivered":
    if film["status"] in ("failed", "cancelled"):
        raise SystemExit((film.get("error") or {}).get("message", film["status"]))
    if film["status"] == "awaiting_approval":
        for shot in film["script"]["shots"]:
            print(f"{shot['n']}. {shot['seconds']} s  {shot['picture']}")
            if shot.get("words"):
                print(f"   {shot.get('speaker') or 'Voice'}: {shot['words']}")
        if input(f"Film it for ${film['price']['usd']:.2f}? [y/N] ").strip().lower() != "y":
            post(f"/{film['id']}/cancel", {"max_charge_usd": 0})
            raise SystemExit("Nothing was filmed, and nothing is charged.")
        film = post(f"/{film['id']}/approve", {"script_version": film["script"]["version"]})
    time.sleep(60)
    res = requests.get(f"{API}/{film['id']}", headers=HEADERS)
    res.raise_for_status()
    film = res.json()

with open("film.mp4", "wb") as f:
    f.write(requests.get(f"{API}/{film['id']}/content", headers=HEADERS).content)
print("film.mp4")
