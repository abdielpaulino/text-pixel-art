# Recipes by item type

Measurements are for a 32×32 grid. For 16×16, halve them and cut details; for 48 or 64, enlarge the shape and add intermediate tones, not noise.

## Contents
1. Long weapons  2. Bottles  3. Shields and plates  4. Jewelry  5. Books and boxes  6. Food and organic shapes  7. Armor  8. Characters and creatures  9. Tiles  10. Effects  11. Materials  12. Animation

## 1. Long weapons (sword, axe, staff, bow)
- 45° diagonal, handle at the bottom left and tip at the top right. It uses the whole grid and is the pose players recognize.
- Think in two axes: `t = x - y` (along the weapon) and `d = x + y - (N-1)` (across it). Blade: `|d| <= 3`. Guard: a short band in `t`, wide in `d`.
- Blade: 2 light tones on the upper/left side, 1 dark pixel in the center (fuller), 2 mid tones on the lower/right side.
- Proportions: blade 60%, guard 10%, grip and pommel 30%. A grip that is too short reads as a dagger; a pommel larger than the guard reads as a hammer.
- The tip must stay connected to the body. A lone diagonal pixel at the tip looks like dirt.
- Wrapped grip: alternate the darkest tone every 2 or 3 pixels along `t`.

## 2. Bottles (potion, elixir)
- Order: glass (flat steel `ellipse`), liquid (sphere `ellipse`, 1 pixel smaller), liquid surface, neck, ring, cork, reflection.
- The liquid stops below the top. The empty space is what makes it read as glass and not as a ball.
- The surface is a 1 to 2 pixel band in the liquid's lightest tone.
- Reflection: a 5-pixel "L" in `h` at the upper left, plus 1 pixel below it. At most 2 small bubbles.
- Radii ending in `.4` avoid the 2-pixel nubs on the sides of a circle.

## 3. Shields and plates
- Two polygons: the outer one in gold or steel with `bevel`, the inner one with `diagonal`. 3-pixel frame.
- Symmetrical emblem in the center, at least 2 pixels away from the frame.

## 4. Jewelry (ring, necklace, gem)
- Gem = a diamond split into facets: upper/left `D`, middle `C`, lower/right `B` and `A`. Facets are straight-edged blocks, never a gradient.
- Ring: a gold ellipse with a hole made by a `stamp` of `.`; run `outline()` afterwards so the hole is outlined too.
- Chain: 2-pixel links that touch. Loose links trigger the separate-parts warning, which is acceptable only here.

## 5. Books, chests and boxes
- Spine and cover are planes with different brightness. Pages: alternate rows of `d` and `c`, with `b` at the base.
- Chest: the lid is lighter than the front, because it catches the light from above. Gold fittings with a 1-pixel shadow below.

## 6. Food and organic shapes
- Apple, fruit, meat: sphere `ellipse`, then break the symmetry with a `stamp` (dimple, bite, leaf).
- Nothing organic is perfectly symmetrical. Shift the stem by 1 pixel.

## 7. Armor
- Helmet and chestplate: `cylinder` for the body, `bevel` on the edges, visor in `k`.
- Boots and gloves: draw an overlapping pair, with the one behind a tone darker.

## 8. Characters and creatures
- Use 32×48 or 48×48. At 32×32, the head takes 40% of the height.
- Build in blocks: head, torso, legs, arms, hair, clothes, face last.
- Face at 32 pixels: 1×2 eyes in `k` and nothing else, or just a 2-pixel mouth. A nose turns into noise.
- Separate overlapping limbs with 1 pixel of the ramp's darkest tone, not with `k`.
- A humanoid drawn from memory usually turns out worse than an item. Use a reference when the user has one, and plan for more review rounds.

## 9. Tiles (floor, wall)
- No outer outline and no margin. Run the script with `--no-outline`.
- Test by repeating 3×3. If a detail stands out in the repetition, it is too strong.
- Keep contrast low (2 or 3 neighboring tones): the tile is background, and items must pop against it.

## 10. Effects (fire, magic)
- Fire reverses the light rule: `8` in the center and at the base, `5` at the tips. The inverted-light warning is expected.
- Outline in the ramp's own darkest tone, `g.outline("5")`, or no outline at all. Both need `--no-outline`, because the checker only recognizes `k`.

## 11. Materials
| Material | How to do it |
|---|---|
| Polished metal | High contrast, light right next to dark, highlight in `h` |
| Gold | Same idea, with shadows in brown (`m`), never gray |
| Glass | Light edge, visible interior, one hard reflection |
| Cloth | Low contrast, folds as 2-pixel diagonal bands |
| Leather and wood | Mid tones, 1-pixel grain along the length, no white highlight |
| Gem | Straight facets and one almost-white spot |

## 12. Animation
- Frames are separate files of the same size: `item_1.txt`, `item_2.txt`.
- Copy the previous frame and change only what moves; keeping the rest identical prevents jitter.
- Floating item: 4 frames, vertical offset 0, 1, 2, 1. Passing shine: a 2-pixel diagonal band over 4 to 6 frames. Fire: 4 to 6 frames at 100 ms.
- The outline follows the shape: redo it in every frame.
