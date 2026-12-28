# text-pixel-art

A Claude skill that creates pixel art by writing the drawing as text. Each character is one pixel, a legend sets the colors, and a script generates the PNG.

![Sword, potion and shield made with the skill](docs/examples.png)

## How it works

A drawing is a plain text grid:

```
. . o . .
. o A o .
o A A A o
. o A o .
. . o . .

. = transparent   o = gold   A = blue
```

Shapes are built by code, details are placed by hand, a checker finds mistakes, and Claude reviews the rendered image before delivering it.

## Features

- 32×32 game items with shaded shapes and hand-placed details
- One shared color legend, so every item looks like it belongs to the same game
- Checks for open outlines, stray pixels, inverted light and centering
- Transparent PNG, enlarged version, spritesheet and GIF

## Installation

**Claude Code**

```bash
git clone https://github.com/abdielpaulino/text-pixel-art.git ~/.claude/skills/text-pixel-art
```

**Claude app:** download this repository as a ZIP and upload it in the skills area of your settings, if your account allows it.

Then just ask: "make a 32×32 pixel art axe".

## Using it without Claude

Requires Python 3 and Pillow (`pip install pillow`).

```bash
python3 scripts/pixelart.py check assets/examples/sword.txt
python3 scripts/pixelart.py render assets/examples/sword.txt --out out
```

## Structure

| Path | Contents |
|---|---|
| `SKILL.md` | Instructions Claude follows |
| `scripts/pixelart.py` | Shapes, checker and converter |
| `assets/legend.txt` | Colors |
| `assets/examples/` | Sword, potion and shield |
| `references/recipes.md` | Measurements and techniques by item type |

## Limitations

Inventory items have been tested. Characters, tiles and effects have recipes but haven't been tested yet.

## License

[MIT](LICENSE)
