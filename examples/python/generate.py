#!/usr/bin/env python3
"""Generate with Seedream 5.5 through the BudgetPixel API: quote the price, start the job, wait, download.

  export BUDGETPIXEL_API_KEY=bpx_live_...      # https://budgetpixel.com/developers
  python generate.py "your prompt" --size 2K
"""
import argparse
import mimetypes
import os
import sys
import time

import requests

API = "https://api.budgetpixel.com/v1"
MODEL = "seedream-5.5"
KIND = "images"  # "videos" or "images"


def media(session, value):
    """Inputs take a URL, a data URI or base64. A local file is uploaded first (POST /v1/uploads)."""
    if value and os.path.isfile(value):
        with open(value, "rb") as f:
            mime = mimetypes.guess_type(value)[0] or "application/octet-stream"
            r = session.post(f"{API}/uploads", files={"file": (os.path.basename(value), f, mime)}, timeout=120)
        check(r)
        return r.json()["url"]
    return value


def check(r):
    if r.status_code == 429:
        sys.exit(f"Rate limited or queue full: retry after {r.headers.get('Retry-After', '?')} s. {r.text}")
    if r.status_code >= 400:
        sys.exit(f"HTTP {r.status_code}: {r.text}")


def main():
    p = argparse.ArgumentParser(description="Seedream 5.5 via the BudgetPixel API")
    p.add_argument("prompt")
    p.add_argument("--size", default="2K", choices=['1K', '2K'])
    p.add_argument("--aspect-ratio", default="1:1", choices=['1:1', '4:3', '3:4', '16:9', '9:16', '2:3', '3:2', '21:9', '9:21', 'match_input_image'])
    p.add_argument("--num-images", type=int, default=1, choices=[1, 2, 3, 4])
    p.add_argument("--ref", action="append", default=[], help="reference image to edit or combine: URL, data URI or local file (repeat for more)")
    p.add_argument("--quote", action="store_true", help="only print the price, do not generate")
    p.add_argument("--out", default="seedream-5.5.png", help="output file (or prefix for several images)")
    a = p.parse_args()

    key = os.environ.get("BUDGETPIXEL_API_KEY")
    if not key:
        sys.exit("Set BUDGETPIXEL_API_KEY. Create a key at https://budgetpixel.com/developers")
    s = requests.Session()
    s.headers["Authorization"] = f"Bearer {key}"

    body = {"prompt": a.prompt, "size": a.size, "aspect_ratio": a.aspect_ratio, "num_images": a.num_images}
    if a.ref:
        body["reference_images"] = [media(s, x) for x in a.ref]

    quote = s.post(f"{API}/cost", json={"model": MODEL, **body}, timeout=30)
    check(quote)
    print(f"Price: {quote.json()['credits']} credits")
    if a.quote:
        return

    r = s.post(f"{API}/{KIND}/{MODEL}", json=body, timeout=120)
    check(r)
    job_id = r.json()["id"]
    print(f"Job {job_id} started")

    while True:
        time.sleep(3)
        r = s.get(f"{API}/{KIND}/{job_id}", timeout=60)
        check(r)
        job = r.json()
        print(f"  {job['status']}")
        if job["status"] == "succeeded":
            break
        if job["status"] in ("failed", "timeout"):
            sys.exit(f"Job {job['status']}: {job.get('error_message') or job.get('error') or ''} (failed jobs are not charged)")

    root, ext = os.path.splitext(a.out)
    for img in job["images"]:
        with s.get(img["url"], timeout=120) as r:
            r.raise_for_status()
            name = a.out if len(job["images"]) == 1 else f"{root}-{img['position']}{ext}"
            with open(name, "wb") as f:
                f.write(r.content)
        print(f"Saved {name}")


if __name__ == "__main__":
    main()
