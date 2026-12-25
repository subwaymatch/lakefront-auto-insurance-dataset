# AGENTS.md

Instructions for coding agents working in this repository.

## Image generation

Generate and edit images with OpenAI's GPT Image 2.6, through the Batch API, with these settings:

| Parameter | Value |
| --- | --- |
| `model` | `gpt-image-2.6-sunburst` (fine detail, precise edits) or `gpt-image-2.6-flare` (simple images, speed) |
| `quality` | `"low"` |
| `background` | `"transparent"` |
| `output_format` | `"png"` or `"webp"` (JPEG has no transparency) |

Use no other image model and no higher quality unless the user asks for it.

### Batch requests

1. Write one request per line to a JSONL file. Give each line its own `custom_id`, and use one model per file:

   ```json
   {"custom_id": "hero-01", "method": "POST", "url": "/v1/images/generations", "body": {"model": "gpt-image-2.6-flare", "prompt": "...", "size": "1024x1024", "quality": "low", "background": "transparent", "output_format": "png"}}
   ```

2. Upload the file with `purpose="batch"`, then create the batch with the same `endpoint` as the lines (`/v1/images/generations`, or `/v1/images/edits` for edits) and `completion_window="24h"`.
3. When the batch has finished, match results to requests by `custom_id`, not by order, and decode `b64_json` from each. Read the error file too: failed and expired requests are listed there.

If the Batch API refuses the model, send the same `body` to the same endpoint directly. (On December 25, 2026, OpenAI's pricing page listed batch prices for both models, while their model pages still said batch was not supported.)

### Before committing an image

- Open the file and check that its alpha channel really has transparent pixels.
- Look at it on a light and on a dark background.
- Read the API key from the `OPENAI_API_KEY` environment variable. Never commit a key, or the batch's JSONL files.
