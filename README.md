# AI film generator API

**Video models make shots. Studio 1 makes the film.**
One brief in, the finished film back: script, every shot, voiceover, music and edit in one API call. 5 seconds to 15 minutes.

[Watch the films](https://loopling.ai/studio-1) · [Get a key](https://loopling.ai/developers/keys) · [Full guide](https://loopling.ai/developers/docs/films)

## One call

```bash
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: film-001" \
  -d '{"brief":"A launch film for a ceramic pour-over kettle: morning light, slow pours, one line of voice at the end.","seconds":30,"reference_image_urls":["https://example.com/kettle.jpg"]}'
```

You get a `film_…` id at once, and the film when it is done. A 60-second film takes about 40 minutes.

```json
{
  "id": "film_8c1d4e07b93a4f61a0d27e5c19b84f3d",
  "object": "film",
  "status": "making",
  "seconds": 30,
  "aspect_ratio": "16:9",
  "price": { "usd": 14, "list_usd": 14, "volume_tier": "standard", "percent_off": 0 },
  "assumptions": ["Frame: 16:9 (wide), as none was given."],
  "script": {
    "title": "First Pour",
    "idea": "One quiet morning ritual, from cold kitchen to the first cup.",
    "shots": [
      { "n": 1, "seconds": 10, "picture": "Dawn light crosses a kitchen counter; the kettle waits beside a cup." },
      { "n": 2, "seconds": 12, "picture": "A slow spiral pour over the grounds, steam rising into the light." },
      { "n": 3, "seconds": 8, "picture": "The cup lifted out of frame; the kettle alone on the counter.", "speaker": "Narrator", "words": "Slow down. Pour well." }
    ]
  }
}
```

Shortened here. [The whole object](https://loopling.ai/developers/docs/films#status).

## Python

```python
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
```

In production, send a `webhook_url` instead of polling: `film.delivered` tells you when it is done.

## Examples

The same code as files: [`examples/quickstart.sh`](examples/quickstart.sh) and [`examples/quickstart.py`](examples/quickstart.py).

## A clip, or the film

| | A video model | Studio 1 |
| --- | --- | --- |
| You send | A prompt for each shot | One brief |
| You get | One shot | The film |
| Script, voiceover, music, edit | Yours to do | In it |
| Length | Up to 45 seconds a clip | 5 seconds to 15 minutes |

## Price

One price per film, set by its script, before the first shot.

| Length | Usually | Range |
| --- | --- | --- |
| 30 seconds | $14 | $12–$19 |
| 60 seconds | $20 | $16–$26 |
| 90 seconds | $25 | $20–$33 |
| 2 minutes | $31 | $25–$40 |
| 3 minutes | $41 | $33–$54 |

- **Read it first.** `"max_price_usd": 0` returns the script and its price, at no charge.
- **Cap it.** Above your `max_price_usd`, the film waits for your yes.
- **A failed film costs nothing.**
- **Re-cuts are free.** Re-shot seconds are priced before they are made.
- **Volume.** 5% off from $1,000 of top-ups in 30 days, 10% from $5,000, custom from $20,000.

## Show it a video. Get your own.

```json
{
  "brief": "Our ceramic kettle in place of the coffee machine, and our line at the end: Slow down. Pour well.",
  "reference_video_url": "https://example.com/reference.mp4",
  "reference_image_urls": ["https://example.com/kettle.jpg"]
}
```

The film follows the reference's shots, pace, camera and look. The subject, the story and the words stay yours. Send only what you hold the rights to.

## What it takes

- `brief`: the only required field, up to 64,000 characters.
- `seconds`: 5 to 900. Default 30.
- `aspect_ratio`: `16:9` or `9:16`, at 1080p.
- `references`: your founder, product, logo, voice, music, documents, pages. Up to 70 with your images.
- `previs`: hard shots are rehearsed in 3D first. `off` skips it.

No concurrency limit. No watermark.

## Need raw clips?

[Seedance 2.5, HappyWan and MAGI-2](https://loopling.ai/developers) by the second, on the same key.
