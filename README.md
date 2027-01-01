# loopling 1.1: AI film model API

**Video models make shots. loopling 1.1 makes the film.**
Your script or a brief in, the finished film back: every shot, voiceover, music and edit in one API call. 15 seconds to 40 minutes.

The loopling 1.1 API costs $0.30 a second of finished film at 720p and $0.45 at 1080p: $18 or $27 for 60 seconds, $54 or $81 for 3 minutes.

[Watch the films](https://loopling.ai/loopling-1.1) · [Get a key](https://loopling.ai/developers/keys) · [Full guide](https://loopling.ai/developers/docs/films)

<a href="https://loopling.ai/loopling-1.1"><img src="assets/crossing.webp" width="720" alt="Crossing, a 5-minute animated short film made with loopling 1.1"></a>

**Crossing** · 5:16 · 18 scenes · no lines of dialogue. Its story, as the [loopling 1.1 page](https://loopling.ai/loopling-1.1) tells it:

> A stray cat chases a butterfly across the road. A car brakes, a pickup hits it, traffic backs up, and each delay sets off the next until the world ends. Then the cat gets its butterfly. No dialogue, no narration: everything is told in exaggerated physical comedy. American-style 3D animation, dark, with orange as the only bright colour.

## With your agent

In the chat, with no API key: add loopling's server, sign in, and give it your script.

Claude Code: run this in a terminal, then type `/mcp` in Claude Code, pick loopling and sign in.

```bash
claude mcp add --transport http --scope user loopling https://loopling.ai/mcp
```

Codex: run this in a terminal, then sign in on the page it opens.

```bash
codex mcp add loopling --url https://loopling.ai/mcp
```

For Claude itself: [Add to Claude](https://claude.ai/customize/connectors?modal=add-custom-connector&connectorName=loopling&connectorUrl=https%3A%2F%2Floopling.ai%2Fmcp). You see the shots and the exact price first. A film made there runs to 15 minutes. Step by step: [Can Claude make a movie?](https://loopling.ai/guides/claude-ai-movie-maker-mcp) Other apps: [video generation MCP server](https://github.com/loopling-ai/video-generation-mcp).

With your key, from a script file:

```bash
npx skills add loopling-ai/script-to-film
```

Then say to Claude Code, Codex or Cursor: *Make a film from my-script.fountain, 90 seconds, vertical.* It takes .fountain, .fdx, .docx, .txt and .md files, and says the price at both sizes first. [Script to film](https://github.com/loopling-ai/script-to-film) is also a command for your terminal.

## One call

```bash
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "brief": "A launch film for a ceramic pour-over kettle: morning light, slow pours, one line of voice at the end.",
    "seconds": 30
  }'
```

The answer is `202` with a `film_…` id and `"status": "queued"`. Read it again with `GET /v1/films/{id}`: once the script is written it looks like this, and it carries the film when it is done.

```json
{
  "id": "film_8c1d4e07b93a4f61a0d27e5c19b84f3d",
  "object": "film",
  "status": "making",
  "seconds": 30,
  "aspect_ratio": "16:9",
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

Shortened here: the film also carries its `price`, `materials`, `milestones` and more. [The whole object](https://loopling.ai/developers/docs/films#sec-status).

## Python

```python
import os
import time
import uuid

import requests

API = "https://loopling.ai/v1/films"
HEADERS = {"Authorization": f"Bearer {os.environ['LOOPLING_API_KEY']}"}

res = requests.post(
    API,
    headers={**HEADERS, "Idempotency-Key": str(uuid.uuid4())},  # send the same key again to retry this same film
    json={
        "brief": "A launch film for a ceramic pour-over kettle: "
        "morning light, slow pours, one line of voice at the end.",
        "seconds": 30,
    },
)
res.raise_for_status()
film_id = res.json()["id"]
print("Submitted", film_id)

while True:
    poll = requests.get(f"{API}/{film_id}", headers=HEADERS)
    if poll.status_code >= 429:  # on a 429 or a 5xx, read again
        time.sleep(60)
        continue
    poll.raise_for_status()
    film = poll.json()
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

The same code as files: [`examples/quickstart.sh`](examples/quickstart.sh) and [`examples/quickstart.py`](examples/quickstart.py).

## From your own script

```bash
python examples/script_to_film.py my_script.txt 90
```

[`script_to_film.py`](examples/script_to_film.py) sends the whole file as the `brief`: a screenplay, an episode or a shot list, up to 64,000 characters. It prints a picture of each character, every shot, every spoken line and the price, and films it once you answer `y`. For Final Draft and Word files, and to pick a film up again, take [script-to-film](https://github.com/loopling-ai/script-to-film). Every cut is listened to before it is delivered: each spoken line is checked against the script you approved.

## A clip, or the film

| | A video model | loopling 1.1 |
| --- | --- | --- |
| You send | A prompt for each shot | Your script, or one brief |
| You get | One shot | The film |
| Script, voiceover, music, edit | Yours to do | In it |
| Length | Up to 60 seconds a clip | 15 seconds to 40 minutes |

## Price

**$0.30 a second of finished film at 720p, $0.45 at 1080p, whatever its script.** Told before the first shot.

| Length | 720p | 1080p |
| --- | --- | --- |
| 15 seconds | $4.50 | $6.75 |
| 30 seconds | $9 | $13.50 |
| 60 seconds | $18 | $27 |
| 3 minutes | $54 | $81 |
| 10 minutes | $180 | $270 |
| 40 minutes | $720 | $1,080 |

- **Read it first.** `"max_price_usd": 0` returns the script and its price, at no charge.
- **Cap it.** Above your `max_price_usd`, the film waits for your yes.
- **A failed film costs nothing.**
- **Notes that shoot nothing again cost nothing.** The edit, timing, the order of shots, captions and text, music, the voice, colour: as often as you send them.
- **Re-shot seconds and new footage are paid by the second too, at the film's own size, told before they are made.** You approve that price, or cap it with `max_price_usd` on the change.

What yours comes to:

- A short film, by the pages of its screenplay: [AI short film maker](https://loopling.ai/guides/ai-short-film-generator)
- An episode or a feature: [How much does an AI film cost?](https://loopling.ai/guides/ai-film-cost)
- An ad, by where it runs: [AI commercial maker](https://loopling.ai/guides/ai-commercial-generator). Beside what nine agencies ask: [How much does an AI commercial cost?](https://loopling.ai/guides/ai-commercial-cost)
- What a finished minute costs elsewhere: [AI video production company pricing](https://loopling.ai/guides/ai-video-production-company)

## Show it a video. Get your own.

```json
{
  "brief": "Our hot-air balloon in place of the paper boat, crossing the same wet neon street, and our line at the end: Go slowly. See more.",
  "reference_video_url": "https://loopling.ai/landing/media/seedance-sample25flash-1280-h264-7f0a97163e.mp4",
  "reference_image_urls": ["https://raw.githubusercontent.com/loopling-ai/comfyui-loopling-video/main/docs/references/balloon.webp"],
  "max_price_usd": 0
}
```

The film follows the reference's shots, pace, camera and look. The subject, the story and the words stay yours. Send only what you hold the rights to. The same, without code: [Remake a video with AI](https://loopling.ai/guides/remake-a-video).

The clip and the image here are ones we host: put your own in their place. With `"max_price_usd": 0` the film waits at `awaiting_approval` with its script and its price, and nothing is made or charged until you approve it.

## A series with the same people

```bash
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "brief": "Episode 2. Mara finds the letter her sister hid, and reads it aloud at dinner.",
    "seconds": 90,
    "aspect_ratio": "9:16",
    "continues": "film_8c1d4e07b93a4f61a0d27e5c19b84f3d"
  }'
```

`continues` takes the id of an earlier film of yours, and the new one keeps its people, places, look and sound. A 90-second episode is $27 at 720p or $40.50 at 1080p, ten are $270 or $405. [Go on from a film](https://loopling.ai/developers/docs/films#sec-continues).

A whole series from one file, ready to run: [AI Short Drama Maker](https://github.com/loopling-ai/ai-short-drama-maker).

## What it takes

- `brief`: the only required field, up to 64,000 characters.
- `seconds`: 15 to 2400. Default 30.
- `resolution`: `1080p` (default) or `720p`.
- `aspect_ratio`: `16:9`, `9:16`, `4:3`, `3:4` or `1:1`, and `21:9` at 1080p.
- `references`: your founder, product, logo, voice, music, documents, pages. Up to 70 with your images. A film made from them: [AI product launch video](https://loopling.ai/guides/product-launch-video).
- `previs`: hard shots are rehearsed in 3D first. `off` skips it.

No concurrency limit. No watermark.

## Questions

### Is there an API that makes a finished film from a script?

Yes, this one. `POST /v1/films` takes your whole script in `brief`, up to 64,000 characters, and gives back one MP4 with every shot, the voices, the music and the edit in it. $0.30 a second at 720p, $0.45 at 1080p, no subscription. The same, without code: [AI movie maker: your script in, a finished film out](https://loopling.ai/guides/ai-movie-maker).

### What does the AI film API cost?

$0.30 a second of finished film at 720p, $0.45 at 1080p, whatever its script: $18 or $27 a minute, $54 or $81 for 3 minutes, $180 or $270 for 10. A film that fails costs nothing.

### Can it make an AI short drama, episode by episode?

Yes. Make the first episode, then send its id as `continues` with the next one. For a vertical drama, send `"aspect_ratio": "9:16"`. What a season comes to: [How much does an AI short drama episode cost?](https://loopling.ai/guides/ai-short-drama-cost)

### Do the characters keep the same face through the whole film?

Yes. Each main character's look is settled in pictures first, and every shot they are in is made from those pictures. You see them before anything is filmed: [AI video with consistent characters](docs/consistent-characters-ai-video.md).

### Do the characters speak?

Yes, the lines you wrote. Each spoken line is checked against your script before the film is sent: [AI video with dialogue](docs/ai-video-with-dialogue.md).

### How long can an AI film be?

15 seconds to 40 minutes in one film, at 720p or 1080p. A long one, worked through: [How to make a 10-minute AI video with consistent characters](https://loopling.ai/guides/10-minute-ai-video).

### How is it different from a text-to-video API?

A text-to-video API returns one shot a request. This one returns the film: the script, every shot, the voices, the music and the edit in one MP4.

### Can I read the script before anything is filmed?

Yes: send `"max_price_usd": 0`. The film waits with its script and its price, and nothing is made or charged until you approve it.

## Need raw clips?

Every [video model](https://loopling.ai/developers) by the second, on the same key:

<!-- prices:start siblings self=none omit=film -->
| Model | `model` | From, per second | Length | Code |
| --- | --- | ---: | --- | --- |
| Wan 3.0 | `wan-3.0` | $0.0770 at 720p | 4–15 s | [Model page](https://loopling.ai/developers/models/wan-3.0) |
| MAGI-2.5 | `magi-2.5` | $0.0770 at 1080p | 4–30 s | [Model page](https://loopling.ai/developers/models/magi-2.5) |
| PixVerse V7 | `pixverse-v7` | $0.0270 at 480p | 4–60 s | [pixverse-v7-api](https://github.com/loopling-ai/pixverse-v7-api) |
| Gemini Omni 1.2 Flash | `omni-1.2-flash` | $0.0535 at 720p | 3–15 s | [Model page](https://loopling.ai/developers/models/omni-1.2-flash) |
| Seedance 2.6 | `seedance-2.6` | $0.1690 at 720p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Seedance 2.6 Flash | `seedance-2.6-flash` | $0.0384 at 480p | 4–30 s | [seedance-2.6-api](https://github.com/loopling-ai/seedance-2.6-api) |
| Muse Video 2 | `muse-video-2` | $0.0616 at 720p | 4–30 s | [muse-video-2-api](https://github.com/loopling-ai/muse-video-2-api) |
| Kling 4.5 | `kling-4.5` | $0.0295 at 480p | 3–45 s | [kling-4.5-api](https://github.com/loopling-ai/kling-4.5-api) |
| Kling 4.0 | `kling-4.0` | $0.0905 at 720p | 4–30 s | [kling-4.0-api](https://github.com/loopling-ai/kling-4.0-api) |
| Seedance 2.0 Mini | `seedance-2.0-mini` | $0.0270 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| HappyWan | `happywan` | $0.0385 at 480p | 2–45 s | [happywan-api](https://github.com/loopling-ai/happywan-api) |
| MAGI-2 | `magi-2` | $0.0616 at 1080p | 4–30 s | [magi-2-api](https://github.com/loopling-ai/magi-2-api) |
| Seedance 2.5 Flash | `seedance-2.5-flash` | $0.0517 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.5 | `seedance-2.5` | $0.0775 at 480p | 4–30 s | [seedance-2.5-api](https://github.com/loopling-ai/seedance-2.5-api) |
| Seedance 2.0 | `seedance-2.0` | $0.0541 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |
| Seedance 2.0 Fast | `seedance-2.0-fast` | $0.0375 at 480p | 4–15 s | [seedance-2.0-api](https://github.com/loopling-ai/seedance-2.0-api) |

All of them as ComfyUI nodes: [comfyui-loopling-video](https://github.com/loopling-ai/comfyui-loopling-video). From [`/v1/models`](https://loopling.ai/v1/models), read on January 1, 2027.
<!-- prices:end -->

Images on the same key: Google's Nano Banana 3, from a prompt or up to 14 images of yours, at 1K, 2K or 4K: [nano-banana-3-api](https://github.com/loopling-ai/nano-banana-3-api).

---

loopling is an independent API provider, not affiliated with the models' makers.
