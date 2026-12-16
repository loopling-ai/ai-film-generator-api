#!/bin/bash
# Needs LOOPLING_API_KEY, curl and jq.
curl https://loopling.ai/v1/films \
  -H "Authorization: Bearer $LOOPLING_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Idempotency-Key: film-001" \
  -d '{"brief":"A launch film for a ceramic pour-over kettle: morning light, slow pours, one line of voice at the end.","seconds":30,"reference_image_urls":["https://example.com/kettle.jpg"]}'
