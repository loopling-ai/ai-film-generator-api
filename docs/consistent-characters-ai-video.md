# AI video with consistent characters, from one script

**The same faces, from the first shot to the last.** Send a script. loopling 1.1 sends back the finished film: every shot, the voices, the music and the edit in one MP4, 15 seconds to 40 minutes.

$0.30 a second at 720p, $0.45 at 1080p: a 60-second film is $18 or $27. No subscription. A film that fails costs nothing.

Working with Claude Code, Codex or Cursor? Give it your [API key](https://loopling.ai/developers/keys), your script and this page.

## How do the characters stay the same?

Each main character's look is settled in pictures first, and every shot they are in is made from those pictures. Before the film is sent, each of those shots is checked against the pictures.

The whole film is one request. You describe a character once, and there are no clips to match.

## See every character before anything is filmed

`"max_price_usd": 0` holds the film at its script. You read it, with its price and a picture of each character, and nothing is charged.

```bash
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{
    "brief": "Mara and her older sister Ana run a night bakery. An hour before opening, the oven dies. Mara wants to close. Ana lights the old stove in the yard, and the whole street wakes up to the smell of bread.",
    "seconds": 60,
    "max_price_usd": 0
  }'
```

Read it again with `GET /v1/films/{id}`. Once the script is ready:

```json
{
  "id": "film_8c1d4e07b93a4f61a0d27e5c19b84f3d",
  "status": "awaiting_approval",
  "price": { "usd": 27 },
  "script": {
    "version": 1,
    "shots": [
      { "n": 1, "seconds": 8, "picture": "Mara opens the dead oven. Ana stands in the doorway, a coat over her apron.", "people": ["Mara", "Ana"], "speaker": "Mara", "words": "We close tonight." }
    ],
    "pictures": [
      { "kind": "person", "name": "Mara", "url": "https://loopling.ai/api/producer/film-picture/…/mara.jpg", "width": 1024, "height": 1536 },
      { "kind": "person", "name": "Ana", "url": "https://loopling.ai/api/producer/film-picture/…/ana.jpg", "width": 1024, "height": 1536 }
    ]
  }
}
```

Shortened here. `pictures` shows each character, and `people` says who is in a shot. A picture's link opens without a sign-in, so you can show it to whoever the film is for.

Somebody looks wrong? Say so. A new version of the script costs nothing:

```bash
curl "https://loopling.ai/v1/films/$FILM_ID/changes" \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"notes": ["Ana is in her sixties, with short grey hair."]}'
```

Then `POST /v1/films/{id}/approve` with the `script_version` you read, and it is filmed.

## Your own people in the film

Send photos, and a recording of the voice. Put the same name on every file of one person:

```bash
python examples/script_to_film.py my_script.txt 60 Mara=mara.jpg Mara=mara_voice.mp3 Ana=ana.jpg
```

[`script_to_film.py`](../examples/script_to_film.py) uploads the files, prints each character, every shot and the price, and films it once you answer `y`. In your own code, each file is one item of `references`: `{ "url": "file_…", "person": "Mara" }`.

Use the face and the voice of people who agreed to it.

## The same characters in the next episode

`"continues": "film_…"` starts the next film from the same pictures: the same people, places, look and sound. A whole series from one file: [AI Short Drama Maker](https://github.com/loopling-ai/ai-short-drama-maker).

## Questions

### Can I change a character once the film is made?

Yes, with a note to `POST /v1/films/{id}/changes`. It counts every shot that character can be seen in. Those seconds cost the film's own price a second, and you see the sum before they are made.

### How long can the film be?

15 seconds to 40 minutes, wide, vertical or square. A long one, worked through: [How to make a 10-minute AI video with consistent characters](https://loopling.ai/guides/10-minute-ai-video).

### Do the characters speak?

Yes: [AI video with dialogue](ai-video-with-dialogue.md).

---

[The whole API](https://loopling.ai/developers/docs/films) · [Get a key](https://loopling.ai/developers/keys) · In the browser: [AI video with consistent characters](https://loopling.ai/guides/ai-video-generator-with-consistent-characters)
