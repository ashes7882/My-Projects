// Builds js/art-data.js from the art pack. To change a sprite, change its tile number and rerun:
//   node tools/pack-art.js
const fs = require('fs'), path = require('path'), root = path.join(__dirname, '..');
const COLS = 12, SIZE = 16;
const TILES = {
  odo: 87, wren: 99, moth: 84, pell: 98,
  rat: 124, slime: 108, bat: 120, spider: 122, ghost: 121, bones: 96, hexer: 111, ogre: 109, mimic: 92, castellan: 97, castellan2: 110,
  sword: 106, axe: 118, hammer: 117, shield: 102, spear: 131, staff: 129, chest: 89, chestOpen: 91, grave: 65,
  wall1: 40, wall2: 14, banner: 29, grate: 28, door: 45, floor1: 0, floor2: 12, floor3: 24, yard1: 48, yard2: 49, yard3: 42,
};
// Second pack, black and white, given as [column, row]. These get a black outline when loaded.
const INK = {
  quill0: [24, 8], quill: [24, 7], linnet: [26, 1], copyist: [24, 2], copyist2: [24, 2], traveller: [28, 1],
  inkling: [27, 8], comma: [31, 5], foldbat: [26, 8], hatch: [28, 5], squid: [25, 8], footnote: [24, 5], copygate: [30, 6], proof: [27, 4], bookworm: [28, 8],
  feather: [29, 11], feather2: [29, 11], pen: [42, 3], book: [45, 5],
  tree1: [0, 1], tree2: [4, 1], tree3: [3, 2], tree4: [4, 2], bush: [6, 2], grass1: [0, 2], grass2: [21, 2], dots1: [5, 0], dots2: [6, 0], dots3: [7, 0],
  shelf1: [3, 7], shelf2: [4, 7], shelf3: [5, 6], fence: [1, 3], house: [0, 19], house2: [2, 20], stone: [0, 14], candle: [4, 15], inkgate: [13, 11],
};
const LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
[...LETTERS].forEach((c, i) => { INK['l' + c] = [35 + (i % 13), 18 + Math.floor(i / 13)]; });
const data = (f) => 'data:image/png;base64,' + fs.readFileSync(path.join(root, 'art', f)).toString('base64');
const frames = {};
for (const [k, n] of Object.entries(TILES)) frames[k] = [(n % COLS) * SIZE, Math.floor(n / COLS) * SIZE];
for (const [k, [c, r]] of Object.entries(INK)) frames[k] = [c * SIZE, r * SIZE, 1];
const lines = Object.entries(frames).map(([k, v]) => '  ' + k + ': [' + v.join(', ') + '],').join('\n');
fs.writeFileSync(path.join(root, 'js/art-data.js'), '// Made by tools/pack-art.js. Art: Tiny Dungeon and 1-Bit Pack by Kenney (kenney.nl), CC0.\n// frames: name: [x, y, sheet]\nwindow.ART_DATA = { frames: {\n' + lines + '\n},\nsheets: [\n  "' + data('kenney-tiny-dungeon/tilemap_packed.png') + '",\n  "' + data('kenney-1-bit/monochrome_transparent_packed.png') + '",\n] };\n');
