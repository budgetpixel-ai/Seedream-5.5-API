# Seedream 5.5 API

<p align="center"><a href="https://budgetpixel.com/models/seedream-5.5"><img src="https://cdn.budgetpixel.com/model-landing/seedream-5.5/hero-og-d80ab67d-14dd-4438-83fa-af0793a039e7.webp" alt="Seedream 5.5 sample output" width="720"></a></p>

**Seedream 5.5** is ByteDance's image model for natural light, sharp small text and careful edits. Call it from your own code with the [BudgetPixel API](https://budgetpixel.com/api). It does text-to-image, instruction editing and multi-reference composition from up to 10 images at 1K or 2K, plus transparent backgrounds, and leaves everything you did not ask to change as it was.

One API key, one credit balance, priced per image from **$0.026**, and failed jobs are never charged.

- **Endpoint:** `POST https://api.budgetpixel.com/v1/images/seedream-5.5`
- **Reference:** [Seedream 5.5 API docs](https://docs.budgetpixel.com/api-reference/bytedance/generate-image-with-seedream-55)
- **Try it in the browser first:** [Seedream 5.5 on BudgetPixel](https://budgetpixel.com/models/seedream-5.5)

## What you can do with it

- Text-to-image at 1K or 2K, in ten aspect ratios.
- Instruction editing: pass the picture in `reference_images` and say what to change.
- Multi-reference composition from up to 10 images.
- Transparent PNG cut-outs straight from a prompt with `background: "transparent"`.

## Pricing

Prices as of December 2026. Live prices are on the [model page](https://budgetpixel.com/models/seedream-5.5), and `POST /v1/cost` quotes any request exactly before you run it.

| Size | Credits per image | Per image | 100 images |
|---|---|---|---|
| 1K | 26 | $0.026 | $2.60 |
| 2K | 46 | $0.046 | $4.60 |

1,000 credits = $1 at the credit-pack rate. Every paid plan includes API access and monthly credits, from $10 a month ([plans](https://budgetpixel.com/pricing)). Each reference image adds 10 credits per generated image.

## Quickstart

1. Create an API key in the [developer console](https://budgetpixel.com/developers). The API is included with every paid plan.
2. Export it:

   ```bash
   export BUDGETPIXEL_API_KEY=bpx_live_...
   ```

3. Start a job. The call returns a job `id` right away; the image is not in this response.

   ```bash
   curl -X POST https://api.budgetpixel.com/v1/images/seedream-5.5 \
     -H "Authorization: Bearer $BUDGETPIXEL_API_KEY" \
     -H "Content-Type: application/json" \
     -d '{
     "prompt": "A ceramic coffee cup on a linen tablecloth by a window, morning light, steam rising. The cup reads \"GOOD MORNING\" in small serif letters.",
     "size": "2K",
     "aspect_ratio": "4:3"
   }'
   ```

4. Poll the job until `status` is `succeeded`. The result is in the `images` array (each `{ url, position }`).

   ```bash
   JOB_ID=...   # the id from step 3
   curl https://api.budgetpixel.com/v1/images/$JOB_ID -H "Authorization: Bearer $BUDGETPIXEL_API_KEY"
   ```

Status moves through `pending`, `starting`, `processing` and `completing` to `succeeded`, `failed` or `timeout`. Output links are signed URLs valid for at least 6 hours (poll again for fresh ones), and the files are deleted 24 hours after the job was created, so download what you want to keep.

## Python and Node.js

Both scripts quote the price, start the job, wait for it and save the result. Local files passed as inputs are uploaded first through `POST /v1/uploads`.

```bash
pip install -r requirements.txt
python examples/python/generate.py "your prompt" --size 2K

node examples/node/generate.mjs "your prompt"
```

- [`examples/python/generate.py`](examples/python/generate.py): requests, argparse, uploads, polling, download.
- [`examples/node/generate.mjs`](examples/node/generate.mjs): Node.js 18+, no dependencies.
- [`examples/curl/generate.sh`](examples/curl/generate.sh): curl + jq.

## More modes

### Edit an image

Send the picture and describe the change. `match_input_image` keeps its shape.

```bash
curl -X POST https://api.budgetpixel.com/v1/images/seedream-5.5 \
  -H "Authorization: Bearer $BUDGETPIXEL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "prompt": "Change the jacket to dark green wool. Keep the face, pose and background exactly as they are.",
  "reference_images": [
    "https://your-cdn.example/portrait.jpg"
  ],
  "aspect_ratio": "match_input_image"
}'
```

### Transparent background

Returns a PNG with an alpha channel, ready for a product page or a design.

```bash
curl -X POST https://api.budgetpixel.com/v1/images/seedream-5.5 \
  -H "Authorization: Bearer $BUDGETPIXEL_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "prompt": "A glossy red sneaker, side view, studio product shot",
  "background": "transparent",
  "size": "2K"
}'
```

## Parameters

| Parameter | Type | Default / range | What it does |
|---|---|---|---|
| `prompt` (required) | string |  | Text description of the image to generate. |
| `aspect_ratio` | string | `1:1` / `4:3` / `3:4` / `16:9` / `9:16` / `2:3` / `3:2` / `21:9` / `9:21` / `match_input_image`; default `"1:1"` | Output aspect ratio. |
| `background` | string | `opaque` / `transparent`; default `"opaque"` | Output background. |
| `num_images` | integer | default `1`; 1–4 | Number of images to generate. |
| `output_format` | string | `png` / `jpeg`; default `"png"` | Output image format. |
| `reference_images` | array of strings | up to 10 | Optional reference images (up to 10) for image editing and multi-reference composition. |
| `size` | string | `1K` / `2K`; default `"2K"` | Output resolution. |

The full schema, errors and limits are in the [API reference](https://docs.budgetpixel.com/api-reference/bytedance/generate-image-with-seedream-55).

## Limits and errors

- Jobs are asynchronous: poll `GET /v1/images/{id}` every 5 to 15 seconds.
- `401` means a missing or wrong key, `403` a plan or account restriction, `400` a bad request or a prompt blocked by moderation (not charged).
- `429` always carries `Retry-After` (seconds): the per-minute rate limit, the monthly spend limit you set in the console, or a full queue of running jobs.
- Inputs (`image`, `reference_images` and so on) take a public URL, a data URI, raw base64, or a URL returned by [`POST /v1/uploads`](https://docs.budgetpixel.com/api-reference/uploads/upload-input-media).

## FAQ

**How much does the Seedream 5.5 API cost?**
From $0.026 per image; see the table above. You pay in credits at the same prices as the BudgetPixel web app, and only for jobs that succeed.

**Is there a free tier?**
There is no free API tier: the API comes with every paid plan, from $10 a month. A 1K image costs 26 credits, about $0.026.

**Can I use Seedream 5.5 from Claude, ChatGPT or Cursor instead of code?**
Yes, through the [BudgetPixel MCP server](https://budgetpixel.com/mcp): connect once and ask for an image in the chat, with the same credits.

**Is there a ComfyUI node?**
Yes: [ComfyUI-BudgetPixel](https://github.com/budgetpixel-ai/comfyui-budgetpixel).

**Which other models can I call with the same key?**
Over 70 image, video, music and sound models. See [the API page](https://budgetpixel.com/api) and [the docs](https://docs.budgetpixel.com/introduction).

## Learn more

- [Seedream 5.5 on BudgetPixel](https://budgetpixel.com/models/seedream-5.5)
- [Seedream 5.5 API reference](https://docs.budgetpixel.com/api-reference/bytedance/generate-image-with-seedream-55)
- [Seedream 5.5 in the blind-vote image arena](https://budgetpixel.com/arena/models/seedream-5.5)
- [BudgetPixel API: all models on one key](https://budgetpixel.com/learn/budgetpixel-api)

## License

The example code in this repository is MIT licensed. Seedream 5.5 is a model by ByteDance; this repository shows how to call it through the BudgetPixel API.
