# RIDGEMOOR ELEMENTARY - build spec (Roblox game, all ages, friendly-spooky, blocky bright style)
1 unit = 1 stud. A player is 2 wide, 5 tall. X = west(-)/east(+), Y = south(-)/north(+), Z up. Front (entrance) = SOUTH.

Building outer: X -60..60, Y -40..40. Floor tops: F1 z=0, F2 z=16, F3 z=32, roof z=48. Clear room height 15 (slab is 1 thick, below each floor top).
Corridor on every floor: Y -8..8, full length. Walls are 1 thick, CENTRED on the room borders listed here. So keep furniture >= 0.7 away from borders.
Doors to the corridor: 6 wide, 9 high, centred in the room's X range (exceptions marked). Keep 7x6 studs free in front of each door inside the room, and leave walkable paths >= 4 studs wide (players run away from zombies!).
Windows: south rooms on Y=-40 wall and north rooms on Y=40 wall, sill z+4, 6 wide x 7 high, centres every 12 studs in X where they fit. End walls X=+-60 have no windows. Do not put things higher than 4 right in front of windows.

| Floor | Side | Room (key) | X range |
|---|---|---|---|
| F1 | N (Y 8..40) | class1a | -60..-28 |
| F1 | N | class1b | -28..4 |
| F1 | N | wc | 4..20 |
| F1 | N | secret1 (no corridor door; hidden 5x8 opening in wall X=20 at Y=34, from wc) | 20..36 |
| F1 | N | stairs | 36..60 |
| F1 | S (Y -40..-8) | office (Sekretariat) | -60..-40 |
| F1 | S | art | -40..-16 |
| F1 | S | hall (entrance; corridor side fully open 24 wide; main door in south wall 12 wide 11 high at X=0) | -16..16 |
| F1 | S | cafeteria | 16..60 |
| F2 | N | lab (bio lab) | -60..-24 |
| F2 | N | music | -24..8 |
| F2 | N | store2 | 8..20 |
| F2 | N | wc2 | 20..36 |
| F2 | N | stairs | 36..60 |
| F2 | S | library | -60..-16 |
| F2 | S | secret2 (no corridor door; hidden 5x8 opening in wall X=-16 at Y=-24, from library behind swinging bookshelf) | -16..0 |
| F2 | S | computer | 0..28 |
| F2 | S | class2a | 28..60 |
| F3 | N | teachers | -60..-24 |
| F3 | N | archive | -24..4 |
| F3 | N | secret3 (no corridor door; hidden 5x8 opening in wall X=4 at Y=34, from archive) | 4..20 |
| F3 | N | store3 | 20..36 |
| F3 | N | stairs | 36..60 |
| F3 | S | class3a | -60..-32 |
| F3 | S | wild (overgrown greenhouse room) | -32..8 |
| F3 | S | ante (waiting room) | 8..28 |
| F3 | S | principal (boss room, 32x32; its door is in wall X=28 at Y=-24 from ante, 6x9; NO corridor door) | 28..60 |

Stairs room (X 36..60, Y 8..40), F1->F2 and F2->F3: flight A X 37..47 from Y=12 going north, 16 steps of 0.5 high x 1.2 deep, up to landing (X 36.5..59.5, Y 31.2..39.5) at +8; flight B X 49..59 back south from Y=31.2 to Y=12, up to +16. Slab opening X 36.5..59.5, Y 12..39.5.
South of the building: path and street. School garden: X -130..-70, Y -40..40 (west of the building). Rooftop greenhouse: X -30..6, Y -14..14, z=48.

Style: read /tmp/claude-0/s/358362522371/scratchpad/scene/m1.png ... m15.png (approved concept pictures; look at those for your part). Bright saturated Roblox plastic look, chunky shapes, small bevels, funny signs in English, vines/leaves/flowers = infection, more of it on higher floors. No blood, no real guns (only colourful toy blasters), no gore.

Code rules
- Write ONE file: parts/<yourpart>.py with `import kit as K` and a function `build()`. Everything you create goes in collections named `<PART>_<room or theme>` via K.coll(...).
- Use K.Piece (one object per furniture item, multi material). Build repeated items once and `.place()` them many times (linked copies). Max 10k triangles per Piece, whole part preferably < 250k unique.
- Items stand on their floor (z=0/16/32). No floating or intersecting furniture, nothing in walls, doors or walkways. Items on a wall touch the wall face (border +-0.5).
- Add game markers with K.marker: `SPAWN_Zombie_<room>_n`, `SPAWN_Teacher_<room>`, `LOOT_<room>_n` (searchable spot), `CHEST_<room>_n`, `KEY_...`. Add K.light per room (name LIGHT_<room>_n, about 12 studs up, power ~900-1600).
- Put a few K.zombie(...) placeholders in (collection `<PART>_CHARS`), teachers scale 1.3-1.5.
- Randomness only via random.Random(seed).
- Test script: run with `/tmp/claude-0/s/358362522371/scratchpad/bl/bin/python yourtest.py` from the school folder (sys.path must contain it). Do K.reset(), build shell if it exists (parts/shell.py), then your build(), K.report(), K.render('previews/<part>_x.png', ...). Render SMALL (960x600, <=24 samples), one at a time, THREADS=1 (default); CPU is shared by five agents. LOOK at your previews with Read and fix problems.
- Only write your own parts/ file, your own test script and previews/<part>_*. Do not edit kit.py or other files; do not install anything; do not use git.
