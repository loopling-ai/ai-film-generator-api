# AI video with dialogue: characters who speak your script

**Write the lines. Your characters say them.** loopling 1.1 turns a script into one finished film: the dialogue, the voice-over, the music, the sound effects and the edit are already in the MP4. 15 seconds to 40 minutes.

$0.30 a second at 720p, $0.45 at 1080p: a 30-second film is $9 or $13.50. No subscription. A film that fails costs nothing.

Working with Claude Code, Codex or Cursor? Give it your [API key](https://loopling.ai/developers/keys), your script and this page.

## Send a script with dialogue

Write it as you would any scene, the speaker's name before each line:

```bash
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "brief": "A night bakery. The oven is dead.\nMARA: We close tonight.\nANA: The stove in the yard still works.\nMARA: It is snowing.\nANA: Then bring a coat.",
    "seconds": 30,
    "aspect_ratio": "9:16",
    "max_price_usd": 0
  }'
```

`"max_price_usd": 0` holds the film at its script, at no charge. `GET /v1/films/{id}` then shows who says what, shot by shot:

```json
{ "n": 4, "seconds": 6, "picture": "Ana holds the coat out to Mara. Snow behind them.", "people": ["Ana", "Mara"], "speaker": "Ana", "words": "Then bring a coat." }
```

`POST /v1/films/{id}/approve` films it. A whole screenplay goes in `brief` too, up to 64,000 characters.

## Every spoken line is checked

Before a film is delivered it is listened to, and each line is compared with the script you approved. The film says what was heard:

```json
{
  "status": "delivered",
  "lines": {
    "checked": true,
    "not_as_written": [],
    "put_back": []
  }
}
```

To accept films by program, read those two fields:

```python
def said_as_written(film):
    lines = film["lines"]
    return lines["checked"] and not lines["not_as_written"]
```

A line that differs is listed with its shot, the words in the script and the words heard. The check hears which words are said, not how they are said.

## Give a character a voice you have

Put a recording of it in `references` with the character's name: `{ "url": "file_…", "person": "Mara", "note": "Mara's voice" }`. The studio is told whose voice it is, and works from it. From the command line, with [`script_to_film.py`](../examples/script_to_film.py):

```bash
python examples/script_to_film.py my_script.txt 30 Mara=mara_voice.mp3
```

Use the voice of a person who agreed to it.

## Questions

### Is the music and the sound in it too?

Yes. An original score, the sound effects and the edit come in the same file. There is no second tool for sound.

### Can I change a voice after I have seen the film?

Yes: `POST /v1/films/{id}/changes` with a note. A note that films nothing again, such as the voice, the music or the captions, costs nothing. Seconds filmed again are priced before they are made.

### Do the characters keep their faces?

Yes: [AI video with consistent characters](consistent-characters-ai-video.md).

### Can I get a film with no dialogue?

Yes. Say so in the script, or ask for a narrator. [Crossing](https://loopling.ai/loopling-1.1) runs 5:16 without a spoken line.

---

[The whole API](https://loopling.ai/developers/docs/films) · [Get a key](https://loopling.ai/developers/keys) · In the browser: [AI video with dialogue](https://loopling.ai/guides/ai-video-generator-with-dialogue)
