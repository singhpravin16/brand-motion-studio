# Brand Motion Studio

Reusable code for realistic product ads: stills and 10-second films with sound. Describe the product in a small ad file, and the same set, lighting, camera moves and soundtrack are fitted to it.

![Examples](docs/examples.jpg)

## Set up

Python 3.11 and `ffmpeg` are needed.

```
python3.11 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
```

## Make an ad

```
python ad.py still ads/perfume.json --preview        # small, quick check
python ad.py still ads/perfume.json --format 9x16    # full-size Reel or Story still
python ad.py film  ads/perfume.json --frames 30,90,240 --preview   # test one frame per shot
python ad.py film  ads/perfume.json                  # full film, 1080p
```

Formats: `16x9` (YouTube), `9x16` (Reels, Shorts, Stories), `4x5` and `1x1` (Instagram feed). Results are saved in `out/`.

On a 4-core machine with no graphics card, a full-size still takes a few minutes and a 1280 x 720 film (`--scale 0.6667 --samples 24`) took about an hour; 1080p takes longer. A stopped film carries on from where it left off when you run the same command again. After editing an ad file, add `--fresh`.

## A new product

Copy a file in `ads/` and change it:

| Field | What it does |
|---|---|
| `product.type` | `perfume`, `drink_bottle`, or `model` for a 3D file |
| `product.liquid`, `metal`, `cap`, `label_bg` | Product colours |
| `product.label_image` | The client's approved label artwork, a flat PNG or JPG that wraps once around the bottle (about 3.4 times as wide as it is tall) |
| `product.file` | A client's own 3D model: `.glb`, `.gltf`, `.obj`, `.stl` or `.fbx` |
| `product.detail_at`, `label_at` | For 3D files: where the close-up and the label are, from 0 (bottom) to 1 (top) |
| `palette` | Background, sun and water colours. Any left out keep the original look |
| `headline` | Optional line of text. Leave empty for none |
| `exposure` | Optional, brighter (`0.3`) or darker (`-0.3`) |

File paths are read from the folder that holds the ad file. Put client files in `client/`, which git ignores, so unreleased products are never uploaded here.

To add a new kind of product, add a file to `products/` with a `build(cfg)` function. See `products/drink_bottle.py`.

## What is where

- `ad.py`: the command above
- `ads/`: ad files
- `products/`: product models
- `sets/night_water.py`: the signature set and its three-shot film
- `scenes/`: one-off stills with their own sets: watch, festival gift box, mango drink
- `kit/`: materials, lights, shapes, props, colour grade and sound

## Rights

The sample products are invented and carry no real brand. The sound is synthesised, so there is no music licence to clear. Fraunces and Poppins are used under the SIL Open Font License, included in `fonts/`.
