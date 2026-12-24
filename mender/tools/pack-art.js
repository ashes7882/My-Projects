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
const png = fs.readFileSync(path.join(root, 'art/kenney-tiny-dungeon/tilemap_packed.png'));
const frames = {};
for (const [k, n] of Object.entries(TILES)) frames[k] = [(n % COLS) * SIZE, Math.floor(n / COLS) * SIZE, SIZE, SIZE];
fs.writeFileSync(path.join(root, 'js/art-data.js'), '// Made by tools/pack-art.js. Art: Tiny Dungeon by Kenney (kenney.nl), CC0.\nwindow.ART_DATA = ' + JSON.stringify({ frames, sheet: 'data:image/png;base64,' + png.toString('base64') }, null, 1) + ';\n');
