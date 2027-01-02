# How the game looks, and where that comes from

**The rule (from the author, 30 December): references are for inspiration only.** Nothing recognisable is ever taken over from another game: no logo, emblem, pattern, signature colour arrangement, interface layout, character, name or line. If somebody who knows the reference could point at a thing and name the game, it is changed before it goes in.

Before a new design goes in, ask: *what is this game's own thing that could do this job?*

## What is this game's own

- **Gold thread.** Edges of panels are stitched: a dark band and a running stitch.
- **A crack,** not a stripe, where a picture meets a colour.
- **Soot's paw print** where something has been done or opened.
- **Fireflies in jars** for anything that is a light, a gift or a hint.
- Ink outlines and firelight, as in the drawings of the heroes.

## Enemies

**The rule (from the author, 1 January 2027): no more things as enemies.** No washing machines, no padlocks, no furniture, clothes, tools or household goods that have come to life, and nothing that is there as a joke. An enemy is somebody, or something alive, that one would be afraid to meet.

Every new enemy has to pass all of these before it is ordered:

1. **A body that could hurt you:** a beast, a spirit, a soldier, a hunter, a monster. It has weight, a way of standing, and something to strike with (claws, teeth, a blade, its own element).
2. **One clear idea,** readable as a dark outline on a small phone.
3. **Somewhere to come from:** it could only live in this place, and its weapon or its skin shows it.
4. **A reason.** Threatening is not the same as evil (see the stories).
5. **As good as a boss drawing:** realistic proportions, bold ink, dramatic light. Not round, not cute, not a mascot.
6. At least three kinds of build in every chapter: something fast and lean, something big and heavy, something that stands back and does magic.

## Fights in places with real depth (js/arena.js)

- **The game stays upright** (the author, 2 January 2027, after a trial on its side). Places are ordered as portraits.
- **Every place gets a floor design of its own, and no design is used twice** (the author, 31 December). **Read this list before a place is ordered.** It has to say where we are, run into the distance, and be open in the middle. Lantern Market: cobbles, two lanes of worn flagstones that cross and run off to the clock tower, narrow kerbs, brass stitches, puddles that hold the lamps.
  - Loft (1-2): boards in a herringbone, riveted iron strips at the sides. Hall (1-3): marble diamonds in plum, oxblood and cream, laid in brass. Cellar (1-4): worn slabs, and light running under an iron grid. Great lamp (1-5): long slabs woven like a basket, copper studs, corks everywhere.
  - Wood (2-1): mossy stepping stones, no two alike. Den (2-2): torn straw mats, overlapping. Pond shore (2-3): sand in straight ripples, rows of pale pebbles. Storm catcher (2-4): planks across, roped, wet with violet light. Thin ice (2-5): cracks and the lines of one skater. Hunters' camp (2-6): a log road in trodden snow, furs. Hollow (2-7): dark earth, drifts of red leaves.
  - Village (3-1, 3-5): round river stones set in snow. Forge (3-2): riveted iron plates, brick between them that still glows. Pass (3-3, 3-4): sledge ruts and wind-cut snow. Queen's road (3-6): bare ice slabs between two blue meander borders. Black lake (3-7): black ice, frost ferns growing in from the shores. Dark village (3-8): boards laid lengthwise, frozen. Glass stairs (3-9): glass panes, the stairs far below. Throne (3-10): lilac ice with white fern leaves at the sides.
  - Long grass (4-1): bundles of reeds laid as a path. Square (4-2): dark cobbles in a grid of pale kerb stones. Bridge (4-3): long worn blocks, two gutters. Under the tower (4-4): six-sided tiles in slate and brick. Roofs (4-5): lead sheets with welts, green patches. Laundry (4-6): white eight-sided tiles with small green ones, brass drains. Cells (4-7): broad flagstones, two rails sunk into them. Inside the wall (4-8): crazy paving of old mirror splinters. Lamp room (4-9): dark oak boards, brass rulers let in between them. Roof of the tower (4-10): big slabs held together by black iron bow ties, puddles.
  - Tide road (5-1): slate slabs, tarred ropes in the joints. Saltmercy (5-2): planks of many ships. Wreck (5-3): red-brown deck, three flush hatches. Listening Hall (5-4): riveted copper plates, green, worn bright down the middle. Drowned church (5-5): three-sided tiles in bone and sea blue, a dark strip after every second row (`tools/3d/church_floor.py`: it had been drawn with the eight-sided tiles of the laundry). Breakwater (5-6): raised six-sided basalt with foam between (not to be mixed up with the flat tiles of 4-4). The bridge (5-7): ship's gratings between five long beams, the sea under them. The organ room (5-8): old sails sewn together, every patch another size. Sea gate (5-9): red and grey granite, like a chessboard. The deep (5-10): black rock with a net of thin shining veins.
- From the loft on, a place is one painting laid onto a simple room (tools/3d/README.md). The painting is seen from about 4.5 m up, with a wide empty floor, and everything else pushed to the edges.
- Whoever comes alone against the whole team stands taller than the rest (1.36 instead of 1.16), and in a deep place the enemies stand further apart, so that no name lies under a sign.
- The heroes stand still. Attacks are the cut-ins, and what leaves the hero's hands; only the camera goes anywhere.
- Health: a slim slanted bar in two flat tones, white for what was just lost, a blue line on top for the shield, the charge as five small segments below.

## What has been taken out

- **The broken sun** (the sun in ten pieces, or as a star of stone, or with rays round a ring): from the title, the menu corners, the painting in the tavern, the floor of the arena, the icon and the loading picture. The author does not want this shape anywhere. The story still has ten pieces of the sun; they are told, not drawn as a mark.
- Half circles inside each other behind the heroes on their cards, and rays round the current stage on the map.
- Since 0.33.1 also the fan of rays behind a hero whose ultimate is ready (now a pillar of light), behind the winner, and in the two dawns of the story. Light falls, glows or comes down a road; it does not stand round a point like spokes.

- Until 0.23.0 the menus used concentric arcs and parallel stripes in purple, red, orange and yellow. They looked like the artwork of Arc Raiders, which had been named as a reference. Not to come back in any form: no concentric colour arcs, no bands of colour side by side, neither in the menus nor in the scenes.
