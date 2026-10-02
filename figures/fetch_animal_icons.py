"""
Fetch flat 'sticker' animal icons (OpenMoji, CC BY-SA 4.0) used as scatter markers in
Figure 1b. Downloads each animal's PNG from the OpenMoji CDN into assets/animals/.
Reproducible: re-run to refresh. Source: https://openmoji.org (hfg-gmuend/openmoji).
"""
import os
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(__file__)
OUT = os.path.join(HERE, "assets", "animals")
os.makedirs(OUT, exist_ok=True)
CDN = "https://cdn.jsdelivr.net/gh/hfg-gmuend/openmoji@master/color/72x72/{}.png"

# animal -> OpenMoji codepoint (face variants where they read better as stickers)
CODES = {
    "dog": "1F436", "cat": "1F431", "snake": "1F40D", "bird": "1F426",
    "horse": "1F434", "spider": "1F577", "lion": "1F981", "elephant": "1F418",
    "bear": "1F43B", "dolphin": "1F42C", "giraffe": "1F992", "fish": "1F41F",
    "rabbit": "1F430", "zebra": "1F993", "penguin": "1F427", "whale": "1F433",
    "shark": "1F988", "wolf": "1F43A", "squirrel": "1F43F", "parrot": "1F99C",
    "cockroach": "1FAB3",
}


def fetch(item):
    name, code = item
    dst = os.path.join(OUT, f"{name}.png")
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return name, "cached"
    try:
        req = urllib.request.Request(CDN.format(code), headers={"User-Agent": "fig-fetch"})
        data = urllib.request.urlopen(req, timeout=30).read()
        with open(dst, "wb") as f:
            f.write(data)
        return name, f"ok ({len(data)} B)"
    except Exception as e:
        return name, f"FAIL {e}"


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=12) as ex:
        for name, status in ex.map(fetch, CODES.items()):
            print(f"  {name:10s} {status}")
    print(f"-> {OUT}")
