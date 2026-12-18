#!/bin/bash
# Needs LOOPLING_API_KEY and curl. A new Idempotency-Key each run: send the same one again to retry the same film.
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: $(uuidgen)" \
  -d '{"brief":"A launch film for a ceramic pour-over kettle: morning light, slow pours, one line of voice at the end.","seconds":30}'
