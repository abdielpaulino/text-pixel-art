---
name: text-pixel-art
description: Creates high-quality pixel art by writing the drawing as a text grid with a color legend and converting it to PNG, with automatic checks and visual review. Use whenever the user asks for pixel art, a sprite, an inventory icon, a game item (sword, potion, shield, book, gem, food), a tile, a spritesheet or a short animation made from scratch, even if they don't mention text or a legend, and when they want several items in the same style or want to recolor an item already made in this format. To pixelate a photo, or to use Aseprite or an image generator, prefer another pixel art skill.
---

# Pixel art as text

The drawing is a `.txt` file in which each character is one pixel. `legend.txt` says which color each character is, and a script generates the PNG. Every pixel is a decision, fixing one means changing a letter, and items that share a legend look like they belong to the same game.

Writing 1024 characters from memory produces crooked shapes. So the method is: **shapes by code, details by hand, checks by script, and review by looking at the image**. The visual review is what separates a good result from a bad one; don't skip it.

Reply in the user's language.

## Skill files

`SKILL` below is this file's folder. Work in the working directory and don't change the skill folder.

- `assets/legend.txt`: master legend, with ramps from the darkest to the lightest tone
- `assets/examples/`: `sword.txt`, `potion.txt`, `shield.txt`, the quality benchmark
- `scripts/pixelart.py`: shapes, checker and converter (requires Pillow)
- `references/recipes.md`: measurements and tricks by item type. Read the section for the requested item before drawing

## Initial decisions

If the request is clear, don't ask: use the defaults and say which ones you used.

| Decision | Default |
|---|---|
| Size | 32×32 for items; 48×48 for characters; 16×16 only if asked |
| Background | transparent |
| Light | from above and from the left, on every item |
| Outline | 1 pixel in `k` around the outside |
| Colors | master legend, 3 or 4 ramps per item, up to 20 colors at 32×32 |
| Style | if the user already has items, their legend and outline take priority |

Don't reproduce characters, logos or signature items from existing games. Create an original design for the same purpose.

## Workflow

### 1. Plan in three lines
Before any code, define: the silhouette (what shape identifies the item by its outline alone?), the parts with a ramp for each, and a single focal point (the gem, the shine). More than one focal point competes at 32 pixels.

### 2. Build the shapes
Write a short `draw.py`, from back to front:

```python
import sys; sys.path.insert(0, "SKILL/scripts")
from pixelart import Grid

g = Grid(32, 32)
frame = [(5,4),(26,4),(26,15),(23,21),(18,26),(15.5,28),(13,26),(8,21),(5,15)]
field = [(8,7),(23,7),(23,14),(20,20),(16,24),(15,24),(11,20),(8,14)]
g.polygon(frame, "gold", form="bevel")
g.polygon(field, "1234", form="diagonal")
g.stamp(12, 10, ["   DD   ", "  DDCC  ", " DDCCBB ", "DDCCCBBA",
                 "CCCCBBAA", " CCBBAA ", "  BBAA  ", "   AA   "])
g.dot(14, 26, "o")
g.outline()
g.save("shield.txt")
```

| Method | Use |
|---|---|
| `ellipse(cx, cy, rx, ry, ramp, form)` | `"sphere"` gives volume; `"flat"` with `tone` from 0 to 1 |
| `polygon(points, ramp, form)` | `"flat"`, `"cylinder"` (upright), `"diagonal"` (plate), `"bevel"` (raised edge) |
| `line(x0, y0, x1, y1, c)` | shafts, seams, grain |
| `stamp(x, y, rows)` | hand-drawn detail; space leaves as is, `.` erases |
| `dot(x, y, c)` | one pixel |
| `mirror()` | copies the left half to the right; only before shading, or the light comes from both sides |
| `outline(c="k")` | always last |

`ramp` is a legend name (`"gold"`) or the characters themselves in order (`"1234"`), useful for leaving a tone out.

On an even grid the center falls on `.5` (15.5 for 32). A whole-number center leaves the item off by 1 pixel. For something diagonal like a sword, loop over `x` and `y` using the recipe's `t` and `d` axes.

### 3. Check
```bash
python3 SKILL/scripts/pixelart.py check item.txt
```
- **ERROR** (wrong row length, character missing from the legend, open outline) blocks the PNG. Fix it. For tiles and effects without a `k` outline, pass `--no-outline`.
- **warning** (stray pixel, separate parts, off-center, too small, too many colors, inverted light) asks you to look at that spot. Fix it or have a reason to keep it.

Passing the checker doesn't mean it looks good. It can't tell whether the sword looks like a sword.

### 4. Render and look
```bash
python3 SKILL/scripts/pixelart.py render item.txt --out out
```
Open `out/item_preview.png` as an image. It shows the drawing with rulers, three backgrounds at 4x, 2x and 1x, and the silhouette. Answer one by one:

1. **Silhouette:** can you tell what it is from the black shape alone? If not, change the shape; color won't fix it.
2. **Actual size:** is it still recognizable at 1x? Any detail that vanishes at 1x goes.
3. **Proportion:** is any part too big or too short?
4. **Light:** are the light tones at the top and left of every part?
5. **Volume:** are there 3 or more tones per material, in blocks, with no rings that merely follow the outline?
6. **Curves:** do the steps grow and shrink in order (1, 1, 2, 3, 5)? A step out of order is a bump.
7. **Cleanliness:** are there 1-pixel spikes, nubs on the sides of circles or pixels with no purpose?
8. **Backgrounds:** does the item stand out on dark, medium and light?
9. **Focus:** does the eye go to the planned focal point?

### 5. Fix and repeat
Use the rulers to find coordinates. Fix shape errors in `draw.py`; fix errors of a few pixels with `dot` or `stamp` in the same file, so they aren't lost when it runs again. Expect 2 to 4 rounds, and stop when all nine answers are good. Compare with the skill's examples: the result should be at the same level.

### 6. Deliver
Send `item.png` (actual size), `item_large.png`, `item.txt` and the `legend.txt` used. Show the large version. In a few lines, state the size, the materials and one color swap that is easy to try. Don't send the preview or `draw.py` unless asked.

## Color and light principles

- **Cluster.** Pixels of the same color form patches with a clear shape. A lone pixel works only as a highlight.
- **Shadows shift hue.** Gold darkens to brown, purple to blue-violet. Just adding black looks dirty; the legend's ramps already handle this.
- **Contrast where it matters.** The strongest contrast goes on the focal point; the rest uses neighboring tones.
- **Avoid pillow shading**, light in the center and dark all around. It ignores the light.
- **Dithering** only on areas larger than 12×12 pixels. On icons it turns into noise.
- **No smoothing on the outer edge.** Semi-transparent pixels create a halo on other backgrounds.
- **Always scale by whole numbers, with no filter.** In the engine, use the "nearest"/"point" filter.

## Legend

- Need another color? Copy the legend to the working directory, add unused characters with a `# ramp name: chars` line and pass `--legend` (in code, `Grid(32, 32, legend="legend.txt")`).
- A good ramp has 4 or 5 tones, with visible steps in brightness and a hue that moves from cool in the shadow to warm in the light.
- Don't change what an existing character means: that alters every item already made.
- For a variant (red potion), swap one ramp's characters for another's in the `.txt`, in the same order: `1234` for `RSTU`.

## Sets and animations

```bash
python3 SKILL/scripts/pixelart.py sheet sword.txt potion.txt shield.txt --out out
python3 SKILL/scripts/pixelart.py animate f1.txt f2.txt f3.txt --out out --ms 120
```
For a set, make one item first, get it great and use it as the standard. Then look at `sheet_preview.png`: the items should have similar visual weight, outline, light and level of detail. If one stands out, adjust that one, not the others. For animation, read section 12 of the recipes and check `animation_preview.png` frame by frame.
