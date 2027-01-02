// The 3D look: rendered places with living light over them, rendered characters, and sparks in battle.
(function (g) {
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, TAU = Math.PI * 2, R = (a, b) => a + Math.random() * (b - a);
  const imgs = {}, load = (src) => { if (imgs[src]) return imgs[src]; const kept = src.startsWith('nim3/') && (g.KEPT_ART || {})[src.slice(5)]; return (imgs[src] = Object.assign(new Image(), { src: kept ? 'data:image/webp;base64,' + kept : 'art3d/' + src + '.webp' })); }; // the moving art is carried inside the page
  // Each place: its flames (across, down, size, all against the width or height), the colour of its haze, and what drifts in the air.
  const PLACES = /*PLACES*/{
    // chapter 2: the trees have eyes and mouths, and pale mushrooms glow at their feet
    wood: { art: 1, fire: [], shine: [0.5, 0.16, '120,190,255', 0.34], haze: '150,230,220', leaves: 7, lids: [[0.082, 0.302, 0.0125], [0.135, 0.289, 0.0100], [0.252, 0.193, 0.0070], [0.289, 0.190, 0.0060], [0.724, 0.201, 0.0070], [0.767, 0.204, 0.0078], [0.889, 0.310, 0.0100], [0.944, 0.326, 0.0135]], caps: [[0.863, 0.801, 0.022], [0.815, 0.837, 0.021], [0.125, 0.783, 0.019], [0.943, 0.679, 0.018], [0.163, 0.811, 0.014], [0.092, 0.524, 0.014], [0.903, 0.558, 0.011], [0.832, 0.426, 0.008], [0.208, 0.355, 0.009], [0.770, 0.345, 0.009]], mouths: [] },
    // chapter 2: very still water, and the moon in it
    // eyes: a pair is two of them, one after the other; they blink together
    hollow: { art: 1, fire: [], shine: [0.5, 0.52, '150,170,255', 0.12], haze: '190,150,235', leaves: 6, eyes: [[0.4556,0.2530,0.0050],[0.4690,0.2543,0.0050],[0.5456,0.2583,0.0046],[0.5593,0.2568,0.0052],[0.4930,0.2730,0.0046],[0.5056,0.2730,0.0042],[0.4265,0.2788,0.0052],[0.4380,0.2793,0.0042],[0.5798,0.2765,0.0038],[0.5897,0.2747,0.0042],[0.5310,0.2910,0.0042],[0.5425,0.2896,0.0046],[0.5640,0.2934,0.0028],[0.5710,0.2929,0.0028],[0.6030,0.2873,0.0028],[0.6085,0.2862,0.0028],[0.4550,0.2995,0.0034],[0.4640,0.3006,0.0034]], mouths: [] },
    hollowday: { art: 1, fire: [], shine: [0.5, 0.06, '255,232,170', 0.44], haze: '255,230,170', leaves: 11, mouths: [] },
    camp: { art: 1, fire: [], shine: [0.5, 0.36, '190,212,255', 0.16], haze: '220,232,255', snow: 24, lamps: [[0.248, 0.388, 0.017], [0.738, 0.388, 0.017], [0.335, 0.349, 0.011]], leaves: 0, mouths: [] },
    campout: { art: 1, fire: [], shine: [0.5, 0.06, '150,180,240', 0.10], haze: '190,205,240', snow: 34, leaves: 0, mouths: [] },
    frostpond: { art: 1, fire: [], shine: [0.505, 0.105, '205,220,255', 0.20], haze: '200,220,255', snow: 60, storm: 1, leaves: 0, mouths: [] },
    pond: { art: 1, fire: [], shine: [0.505, 0.068, '205,220,255', 0.20], haze: '190,205,255', leaves: 4, water: [0.510, 0.150, 0.050], caps: [[0.140, 0.168, 0.008], [0.180, 0.200, 0.008], [0.830, 0.165, 0.008], [0.905, 0.172, 0.008]], mouths: [] },
    // chapter 3: the village that waited, with one chimney smoking; and the forge underneath it, with one fire
    village: { art: 1, fire: [], shine: [0.5, 0.24, '170,220,255', 0.14], haze: '212,230,255', snow: 64, smoke: [0.643, 0.212, 0.018], aurora: 1, leaves: 0, mouths: [] },
    forge: { art: 1, fire: [[0.196, 0.190, 0.012], [0.812, 0.192, 0.012], [0.767, 0.275, 0.007], [0.512, 0.228, 0.030]], shine: [0.505, 0.230, '255,160,80', 0.34], haze: '255,206,150', hearth: [0.505, 0.242, 0.036], leaves: 0, mouths: [] },
    villagelit: { art: 1, fire: [[0.076, 0.410, 0.013], [0.845, 0.383, 0.012], [0.694, 0.309, 0.006], [0.194, 0.314, 0.006], [0.315, 0.299, 0.005], [0.594, 0.295, 0.004]], shine: [0.5, 0.30, '255,196,120', 0.20], haze: '255,232,205', snow: 40, smoke: [[0.643, 0.212, 0.018], [0.940, 0.178, 0.034], [0.120, 0.222, 0.018], [0.300, 0.240, 0.014]], aurora: 1, leaves: 0, mouths: [] },
    forgecold: { art: 1, fire: [], shine: [0.5, 0.40, '130,170,240', 0.12], haze: '150,175,230', snow: 8, leaves: 0, mouths: [] },
    villageday: { art: 1, fire: [], shine: [0.505, 0.235, '255,226,160', 0.30], haze: '255,232,205', snow: 14, smoke: [[0.643, 0.212, 0.018], [0.940, 0.178, 0.034], [0.120, 0.222, 0.018], [0.300, 0.240, 0.014]], leaves: 0, mouths: [] },
    stairs: { art: 1, fire: [], shine: [0.5, 0.10, '235,240,255', 0.34], haze: '205,214,255', snow: 22, leaves: 0, mouths: [] },
    throne: { art: 1, fire: [], shine: [0.505, 0.175, '210,218,255', 0.20], haze: '190,200,255', snow: 26, leaves: 0, mouths: [] },
    thronelit: { art: 1, fire: [], shine: [0.505, 0.180, '255,206,140', 0.34], haze: '255,220,190', snow: 8, leaves: 0, mouths: [] },
    villagedark: { art: 1, fire: [[0.462, 0.222, 0.004], [0.747, 0.307, 0.008], [0.226, 0.385, 0.008]], shine: [0.06, 0.42, '255,60,40', 0.16], haze: '170,190,230', snow: 70, leaves: 0, mouths: [] },
    // chapter 4: the Flats. beam: where the lamp is, and how fast it turns. blades: grass along the bottom of the picture
    grass: { art: 1, fire: [], shine: [0.515, 0.146, '225,240,255', 0.10], blades: 1, haze: '190,220,214', leaves: 0, mouths: [] },
    tilling: { art: 1, fire: [[0.394, 0.185, 0.006], [0.652, 0.262, 0.008], [0.595, 0.186, 0.005], [0.313, 0.176, 0.005], [0.627, 0.296, 0.004]], shine: [0.516, 0.068, '255,240,214', 0.10], beam: [0.516, 0.068, 0.42, 0.62], haze: '214,214,255', leaves: 0, mouths: [] },
    bridge: { art: 1, fire: [[0.887, 0.238, 0.014], [0.111, 0.238, 0.014], [0.281, 0.231, 0.008], [0.715, 0.230, 0.008]], shine: [0.5, 0.095, '230,238,255', 0.12], beam: [0.5, 0.095, 0.46, 0.66], haze: '200,214,255', leaves: 0, mouths: [] },
    under: { art: 1, fire: [[0.161, 0.541, 0.011], [0.920, 0.638, 0.011], [0.185, 0.628, 0.008], [0.062, 0.489, 0.008], [0.902, 0.415, 0.008], [0.610, 0.345, 0.008], [0.100, 0.440, 0.007]], shine: [0.5, 0.02, '214,206,255', 0.20], haze: '214,214,255', leaves: 0, mouths: [] },
    roofs: { art: 1, fire: [[0.734, 0.930, 0.016], [0.234, 0.685, 0.012], [0.679, 0.593, 0.008], [0.610, 0.455, 0.006]], shine: [0.735, 0.085, '214,224,255', 0.18], beam: [0.497, 0.101, 0.46, 0.60], haze: '200,214,255', leaves: 0, mouths: [] },
    laundry: { art: 1, fire: [[0.770, 0.382, 0.010], [0.224, 0.383, 0.010], [0.070, 0.553, 0.012], [0.927, 0.559, 0.012]], shine: [0.5, 0.20, '190,255,225', 0.24], haze: '225,245,235', smoke: [[0.224, 0.330, 0.040], [0.790, 0.330, 0.040], [0.090, 0.450, 0.050], [0.920, 0.450, 0.050]], leaves: 0, mouths: [] },
    cells: { art: 1, fire: [[0.842, 0.181, 0.014], [0.136, 0.190, 0.014], [0.701, 0.135, 0.009], [0.273, 0.140, 0.009], [0.350, 0.117, 0.006], [0.620, 0.113, 0.006]], shine: [0.5, 0.12, '255,120,90', 0.14], haze: '214,206,255', leaves: 0, mouths: [] },
    mirrors: { art: 1, fire: [], shine: [0.5, 0.20, '200,222,255', 0.28], haze: '190,210,255', leaves: 0, mouths: [] },
    lamproom: { art: 1, fire: [[0.845, 0.435, 0.009], [0.126, 0.374, 0.008], [0.935, 0.306, 0.008], [0.196, 0.407, 0.006], [0.029, 0.450, 0.007]], shine: [0.505, 0.190, '220,234,255', 0.42], haze: '214,226,255', leaves: 0, mouths: [] },
    towertop: { art: 1, fire: [], shine: [0.5, 0.13, '200,230,205', 0.22], haze: '180,200,236', leaves: 0, mouths: [] },
    grassday: { art: 1, fire: [], shine: [0.66, 0.06, '255,232,190', 0.26], haze: '255,240,214', leaves: 0, mouths: [] },
    iceroad: { art: 1, fire: [], shine: [0.50, 0.17, '205,200,255', 0.24], haze: '214,222,255', snow: 46, leaves: 0, mouths: [] },
    rink: { art: 1, fire: [], shine: [0.5, 0.06, '214,222,255', 0.22], haze: '190,200,255', snow: 34, leaves: 0, mouths: [] },
    blizzard: { art: 1, fire: [[0.261, 0.391, 0.009]], shine: [0.5, 0.20, '214,228,255', 0.26], haze: '225,236,255', snow: 90, gale: 1, leaves: 0, mouths: [] },
    // chapter 2: the hollow under the oak where Soot was born. The moon looks in, and that is all
    den: { art: 1, fire: [], shine: [0.495, 0.185, '150,185,255', 0.26], haze: '200,200,255', leaves: 4, caps: [[0.896, 0.432, 0.015], [0.098, 0.412, 0.012], [0.755, 0.387, 0.009], [0.224, 0.370, 0.008], [0.110, 0.430, 0.007]], mouths: [] },
    woodmap: { fire: [], tall: 1, shine: [0.5, 0.62, '120,140,255', 0.5], haze: '170,190,255', leaves: 9, eyes: [[0.2667, 0.4706, 0.0046, -1], [0.2968, 0.4706, 0.0046, 1], [0.7241, 0.4191, 0.0041, -1], [0.7514, 0.4191, 0.0041, 1], [0.035, 0.5773, 0.0066, -1], [0.0785, 0.5773, 0.0066, 1], [0.914, 0.4099, 0.0071, -1], [0.9604, 0.4099, 0.0071, 1]], mouths: [[0.2833, 0.4887, 0.0156, 6.0887], [0.7392, 0.4354, 0.0141, 5.8729], [0.059, 0.6034, 0.0225, 2.301], [0.9396, 0.4377, 0.024, 6.0697]], caps: [[0.191, 0.7265, 0.0143], [0.225, 0.7234, 0.0154], [0.208, 0.7359, 0.0135], [0.242, 0.7365, 0.0126], [0.7745, 0.7193, 0.0132], [0.8085, 0.7191, 0.0146], [0.7915, 0.7261, 0.0136], [0.151, 0.8013, 0.0178], [0.185, 0.8059, 0.0117], [0.168, 0.8145, 0.0115], [0.202, 0.8078, 0.0169], [0.7895, 0.8294, 0.011], [0.8235, 0.8222, 0.0151], [0.8065, 0.8333, 0.0173], [0.313, 0.7047, 0.0128], [0.33, 0.7095, 0.0121]] },
    hock: { fire: [[0.112, 0.829, 0.0256], [0.241, 0.808, 0.0221], [0.89, 0.805, 0.0196], [0.624, 0.827, 0.0111], [0.114, 0.818, 0.0099], [0.241, 0.747, 0.0088], [0.247, 0.716, 0.0083], [0.114, 0.733, 0.0081], [0.99, 0.776, 0.008], [0.758, 0.733, 0.0079], [0.146, 0.759, 0.0078], [0.654, 0.682, 0.0077]], tall: 1, shine: [0.5, 0.31, '255,215,150', 0.3], haze: '170,200,255' },
    market: { fire: [[-0.009, 0.878, 0.0344], [-0.006, 0.677, 0.0301], [0.948, 0.141, 0.027], [0.974, 0.642, 0.0269], [0.064, 0.64, 0.0268], [0.793, 0.194, 0.0265], [0.645, 0.205, 0.0263], [0.955, 0.443, 0.0261], [0.5, 0.216, 0.026], [-0.031, 0.558, 0.0259], [0.357, 0.207, 0.0258], [0.076, 0.168, 0.0256]], shine: [0.5, 0.16, '255,215,150', 0.16], haze: '255,225,180' },
    gallery2: { art: 1, fire: [[0.502, 0.229, 0.030], [0.502, 0.229, 0.016]], shine: [0.502, 0.240, '255,190,100', 0.34], haze: '170,160,235', leaves: 0, mouths: [] },
    morning: { fire: [], tall: 1, shine: [0.841, 0.433, '255,220,150', 0.62], haze: '255,244,214' },
    vault: { art: 1, fire: [[0.502, 0.203, 0.036]], shine: [0.502, 0.203, '255,190,90', 0.34], haze: '150,190,255', leaves: 0, mouths: [] },
    gallery: { art: 1, fire: [[0.503, 0.130, 0.034], [0.140, 0.212, 0.010], [0.845, 0.212, 0.010], [0.058, 0.452, 0.020], [0.958, 0.458, 0.020]], shine: [0.503, 0.130, '255,205,110', 0.36], haze: '255,215,150', leaves: 0, mouths: [] },
    loft: { art: 1, fire: [[0.351, 0.188, 0.010], [0.649, 0.186, 0.010], [0.900, 0.328, 0.010], [0.062, 0.641, 0.010], [0.907, 0.656, 0.010]], shine: [0.494, 0.160, '255,190,100', 0.30], haze: '255,205,150', leaves: 0, mouths: [] },
    alley: { fire: [[0.338, 0.395, 0.0233], [0.234, 0.798, 0.0223], [0.265, 0.778, 0.0211], [0.788, 0.771, 0.0208], [0.259, 0.642, 0.0173], [0.609, 0.389, 0.0135], [0.649, 0.614, 0.0117], [0.362, 0.599, 0.0109], [0.624, 0.57, 0.0092]], shine: [0.5, 0.36, '255,170,80', 0.4], haze: '255,215,170' },
    title: { fire: [[0.069, 0.603, 0.0254], [0.694, 0.6, 0.0145], [0.441, 0.599, 0.01], [0.702, 0.593, 0.0075], [0.482, 0.579, 0.0059], [0.568, 0.556, 0.0048]], tall: 1, tear: [0.68, 0.2], haze: '200,190,255' },
    road: { fire: [[0.176, 0.664, 0.0303], [0.639, 0.56, 0.0165], [0.458, 0.522, 0.0112], [0.641, 0.494, 0.0083], [0.487, 0.465, 0.0066], [0.547, 0.432, 0.0053]], tear: [0.68, 0.12], haze: '200,190,255' },
    yard: { fire: [[0.065, 0.651, 0.0569], [0.935, 0.651, 0.0569], [0.382, 0.326, 0.0321], [0.618, 0.326, 0.0321], [0.283, 0.483, 0.0284], [0.717, 0.483, 0.0284], [0.355, 0.427, 0.0189], [0.645, 0.427, 0.0189]], tear: [0.5, 0.03], haze: '210,185,240' },
    hall: { fire: [[0.164, 0.355, 0.0639], [0.836, 0.355, 0.0639], [0.287, 0.34, 0.0405], [0.713, 0.34, 0.0405], [0.344, 0.333, 0.0296], [0.656, 0.333, 0.0296]], shine: [0.5, 0.18, '255,190,170', 0.3], haze: '255,220,185' },
    cellar: { fire: [[0.047, 0.404, 0.0615], [0.793, 0.386, 0.0398], [0.28, 0.379, 0.0299], [0.61, 0.381, 0.0217]], shine: [0.5, 0.42, '120,230,205', 0.3], haze: '170,230,210' },
    library: { fire: [[0.014, 0.371, 0.0464], [0.986, 0.371, 0.0464], [0.155, 0.355, 0.033], [0.845, 0.355, 0.033], [0.233, 0.346, 0.0256], [0.767, 0.346, 0.0256], [0.28, 0.341, 0.021], [0.72, 0.341, 0.021], [0.109, 0.692, 0.0094], [0.098, 0.693, 0.0094], [0.119, 0.68, 0.0093], [0.796, 0.609, 0.0073]], shine: [0.5, 0.33, '130,170,255', 0.42], haze: '185,205,255' },
    paper: { fire: [], shine: [0.5, 0.2, '255,250,235', 0.4], haze: '240,238,230', ink: 1 },
    page: { fire: [[0.075, 0.813, 0.013], [0.947, 0.81, 0.0129], [0.931, 0.82, 0.0128], [0.074, 0.804, 0.0126], [0.071, 0.806, 0.0126], [0.924, 0.809, 0.0125], [0.757, 0.629, 0.0081], [0.249, 0.616, 0.008], [0.234, 0.629, 0.0079], [0.239, 0.631, 0.0079], [0.774, 0.632, 0.0079], [0.748, 0.618, 0.0079]], shine: [0.5, 0.24, '255,248,228', 0.4], haze: '240,238,230', ink: 1 },
  
    storm: { art: 1, fire: [[0.968, 0.643, 0.022], [0.031, 0.641, 0.022], [0.816, 0.495, 0.013], [0.181, 0.495, 0.013], [0.302, 0.385, 0.008], [0.692, 0.385, 0.008]], shine: [0.5, 0.12, '190,130,255', 0.34], haze: '214,200,255', leaves: 0, storm: 1, mouths: [] },
    // chapter 5: the sea came in twenty years ago, and never went out again
    tideroad: { art: 1, fire: [[0.113, 0.160, 0.010], [0.853, 0.155, 0.010], [0.287, 0.112, 0.005], [0.706, 0.112, 0.005], [0.540, 0.088, 0.006], [0.455, 0.088, 0.005]], shine: [0.5, 0.085, '255,226,160', 0.20], haze: '205,220,240', leaves: 0, mouths: [], water: [0.27, 0.30, 0.030] },
    harbour: { art: 1, fire: [[0.095, 0.450, 0.014], [0.885, 0.450, 0.014], [0.225, 0.290, 0.008], [0.750, 0.325, 0.008], [0.145, 0.555, 0.013], [0.835, 0.555, 0.013], [0.265, 0.385, 0.007], [0.695, 0.375, 0.007]], shine: [0.5, 0.24, '140,230,210', 0.20], haze: '190,235,220', leaves: 0, mouths: [], water: [0.5, 0.52, 0.030] },
    wreck: { art: 1, fire: [[0.495, 0.240, 0.016], [0.455, 0.242, 0.006], [0.548, 0.242, 0.006], [0.820, 0.368, 0.010], [0.186, 0.286, 0.005]], shine: [0.318, 0.058, '214,226,255', 0.20], haze: '214,210,255', leaves: 0, mouths: [], glass: [[0.097, 0.350, 0.016]] },
    listening: { art: 1, fire: [[0.323, 0.396, 0.006], [0.293, 0.430, 0.007], [0.276, 0.453, 0.007], [0.233, 0.488, 0.008], [0.210, 0.558, 0.008], [0.146, 0.634, 0.011], [0.681, 0.394, 0.006], [0.707, 0.430, 0.007], [0.730, 0.460, 0.007], [0.767, 0.490, 0.008], [0.768, 0.557, 0.009], [0.844, 0.651, 0.011]], shine: [0.5, 0.34, '90,235,220', 0.24], haze: '170,235,225', leaves: 0, mouths: [] },
    church: { art: 1, fire: [], shine: [0.540, 0.262, '255,196,96', 0.26], haze: '150,210,235', leaves: 0, mouths: [], rise: 26 },
    breakwater: { art: 1, fire: [], shine: [0.5, 0.135, '255,70,60', 0.20], haze: '170,185,210', leaves: 0, mouths: [], rain: 46 },
    bellbridge: { art: 1, fire: [[0.045, 0.305, 0.012], [0.130, 0.275, 0.008], [0.930, 0.188, 0.010], [0.855, 0.275, 0.008], [0.260, 0.266, 0.004], [0.818, 0.260, 0.004]], shine: [0.5, 0.07, '150,240,190', 0.22], haze: '170,205,215', leaves: 0, mouths: [], rain: 30 },
    choir: { art: 1, fire: [[0.218, 0.334, 0.010], [0.260, 0.363, 0.008], [0.070, 0.513, 0.014], [0.782, 0.331, 0.010], [0.733, 0.358, 0.008], [0.936, 0.513, 0.014]], shine: [0.5, 0.27, '90,235,220', 0.26], haze: '170,225,215', leaves: 0, mouths: [] },
    seagate: { art: 1, fire: [], shine: [0.5, 0.206, '255,196,96', 0.10], haze: '130,190,215', leaves: 0, mouths: [], rise: 24 },
    deep: { art: 1, fire: [[0.307, 0.190, 0.007], [0.736, 0.197, 0.007], [0.818, 0.328, 0.008], [0.022, 0.552, 0.012], [0.905, 0.451, 0.008]], shine: [0.5, 0.15, '255,206,110', 0.30], haze: '140,225,225', leaves: 0, mouths: [], rise: 14 },
    lowtide: { art: 1, fire: [], shine: [0.5, 0.44, '255,226,160', 0.36], haze: '255,232,205', leaves: 0, mouths: [] },
  }/*END*/;
  const soft = {}; // round glows, painted once
  function glow(c) { if (soft[c]) return soft[c]; const s = document.createElement('canvas'), x = s.getContext('2d'); s.width = s.height = 128; const q = x.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(' + c + ',1)'); q.addColorStop(0.25, 'rgba(' + c + ',.45)'); q.addColorStop(0.6, 'rgba(' + c + ',.1)'); q.addColorStop(1, 'rgba(' + c + ',0)'); x.fillStyle = q; x.fillRect(0, 0, 128, 128); return (soft[c] = s); }

  function live(c, P) { // flicker, embers, dust and low mist
    const x = c.getContext('2d'); let W = 0, H = 0, last = 0, seen = false, loud = 0;
    const dust = Array.from({ length: 26 }, () => ({ x: R(0, 1), y: R(0, 1), z: R(0.3, 1), p: R(0, 9) })), mist = Array.from({ length: 5 }, (_, i) => ({ x: R(0, 1), y: R(0.5, 0.95), s: R(0.5, 1), v: R(0.006, 0.02) * (i % 2 ? 1 : -1) }));
    const embers = Array.from({ length: P.ink ? 9 : 20 }, () => ({ t: R(0, 1), v: R(0.1, 0.24), f: Math.floor(R(0, 99)), s: R(0.6, 1.6), p: R(0, 9) }));
    function draw(now) {
      if (!c.isConnected) { if (seen || now - last > 4000) return; requestAnimationFrame(draw); return; } seen = true;
      if (now - last < 32 || document.querySelector('.cutin,.moment')) return requestAnimationFrame(draw); last = now; const t = now / 1000, w = c.clientWidth, h = c.clientHeight; if (!w) return requestAnimationFrame(draw); if (w !== W || h !== H) { W = c.width = w; H = c.height = h; }
      x.clearRect(0, 0, W, H); if (P.mouths) gossip(x, P, t, W, H, (loud += ((c.closest('.whispering') ? 1 : 0) - loud) * 0.12)); x.globalCompositeOperation = 'lighter';
      const put = (s, px, py, r, a) => { x.globalAlpha = Math.max(0, Math.min(1, a)); x.drawImage(s, px - r, py - r, r * 2, r * 2); };
      if (P.tear) { const b = 0.5 + 0.3 * Math.sin(t * 0.9) + 0.12 * Math.sin(t * 5.3); put(glow('255,60,30'), P.tear[0] * W, P.tear[1] * H, W * 0.55, 0.42 * b); }
      if (P.shine) put(glow(P.shine[2]), P.shine[0] * W, P.shine[1] * H, W * P.shine[3], 0.3 + 0.07 * Math.sin(t * 0.7));
      P.fire.forEach(([fx, fy, s], i) => { const f = 0.72 + 0.16 * Math.sin(t * 11 + i * 4) + 0.12 * Math.sin(t * 23.7 + i * 9), sz = s * W; put(glow('255,140,50'), fx * W, fy * H, sz * 5.2 * (0.94 + f * 0.1), 0.42 * f); put(glow('255,225,160'), fx * W + Math.sin(t * 13 + i) * sz * 0.08, fy * H - sz * 0.12 * f, sz * 0.95 * f, 0.75 * f); });
      if (P.eyes && P.eyes[0].length > 3) P.eyes.forEach(([ex, ey, er, s], i) => { const n = i >> 1, up = Math.max(loud, Math.min(1, Math.max(0, Math.sin(t * 0.31 + n * 2.3) * 2.4 - 0.9))), wink = (t * 0.7 + n * 1.9) % 5 < 0.16 ? 0 : 1, a = up * wink; if (a > 0.02) { const px = (ex + Math.sin(t * 0.5 + n) * er * 0.35) * W, py = ey * H + Math.sin(t * 0.37 + n) * er * W * 0.2; put(glow('110,190,255'), px, py, er * W * 3.4, 0.5 * a); put(glow('225,248,255'), px, py, er * W * 0.95, a); } });
      if (P.lids) P.lids.forEach(([ex, ey, er], i) => { const n = i >> 1, up = Math.max(loud, Math.min(1, Math.max(0, Math.sin(t * 0.27 + n * 2.1) * 3 - 2.1))) * ((t * 0.5 + n * 1.3) % 4 < 0.12 ? 0 : 1); if (up < 0.02) return; const px = ex * W, py = ey * H, r = er * W; put(glow('90,235,215'), px, py, r * 3.6, 0.55 * up); x.globalAlpha = up; x.fillStyle = '#d8fff4'; x.beginPath(); x.ellipse(px, py, r * 0.82, r * 0.30 * up, (i & 1 ? -1 : 1) * 0.16, 0, TAU); x.fill(); x.globalCompositeOperation = 'source-over'; x.fillStyle = '#04211f'; x.beginPath(); x.ellipse(px + r * 0.12 * Math.sin(t * 0.7 + n), py, r * 0.13, r * 0.28 * up, 0, 0, TAU); x.fill(); x.globalCompositeOperation = 'lighter'; }); // the faces in the bark are asleep. Most of the time
      if (P.glass) P.glass.forEach(([gx, gy, gr], i) => { const f = 0.84 + 0.10 * Math.sin(t * 6.1 + i) + 0.06 * Math.sin(t * 13.7); put(glow('110,255,120'), gx * W, gy * H, gr * W * 4.6, 0.40 * f); }); // a lantern of green glass
      if (P.water) { const [wx, wy, wr] = P.water; put(glow('200,220,255'), wx * W, wy * H, wr * W * 1.5, 0.26 + 0.08 * Math.sin(t * 0.9)); x.lineCap = 'round'; for (let i = 0; i < 12; i++) { const a = 0.5 + 0.5 * Math.sin(t * (0.7 + (i % 4) * 0.13) + i * 2.4), py = (wy + ((i * 0.37) % 1 - 0.5) * 0.15) * H, px = (wx + ((i * 0.61) % 1 - 0.5) * (i < 6 ? 0.16 : 0.8)) * W + Math.sin(t * 0.4 + i) * 5, l = W * (0.012 + 0.03 * ((i * 0.23) % 1)) * (0.4 + a); x.globalAlpha = 0.42 * a; x.strokeStyle = '#cfe0ff'; x.lineWidth = 1.4; x.beginPath(); x.moveTo(px - l, py); x.lineTo(px + l, py); x.stroke(); } }
      if (P.rise) { x.lineWidth = 1.2; for (let i = 0; i < P.rise; i++) { const v = 0.035 + 0.03 * ((i * 0.37) % 1), u = (t * v + i * 0.271) % 1, side = i % 2 ? 1 : -1, r = (0.004 + 0.008 * ((i * 0.53) % 1)) * W * (0.7 + 0.5 * u), px = (0.5 + side * (0.16 + 0.34 * ((i * 0.61) % 1))) * W + Math.sin(t * 1.4 + i * 2.1) * r * 1.6, py = (1.02 - u * 1.05) * H; x.globalAlpha = 0.55 * Math.sin(Math.PI * Math.min(1, u * 1.1)); x.strokeStyle = '#d8f6ff'; x.beginPath(); x.arc(px, py, r, 0, 6.2832); x.stroke(); x.fillStyle = '#ffffff'; x.beginPath(); x.arc(px - r * 0.35, py - r * 0.35, r * 0.22, 0, 6.2832); x.fill(); } } // somebody is breathing
      if (P.rain) { x.lineCap = 'round'; x.strokeStyle = '#c4d2ea'; for (let i = 0; i < P.rain; i++) { const v = 1.5 + 0.9 * ((i * 0.37) % 1), u = (t * v + i * 0.317) % 1, l = H * (0.022 + 0.028 * ((i * 0.53) % 1)), px = ((i * 0.6180) % 1.15) * W - u * W * 0.10, py = (u * 1.15 - 0.08) * H; x.globalAlpha = 0.16 + 0.16 * ((i * 0.71) % 1); x.lineWidth = 0.8 + 0.7 * ((i * 0.29) % 1); x.beginPath(); x.moveTo(px, py); x.lineTo(px - l * 0.10, py + l); x.stroke(); } }
      if (P.caps) P.caps.forEach(([mx, my, r], i) => put(glow('100,215,255'), mx * W, my * H, r * W * 4.2, 0.30 + 0.10 * Math.sin(t * 1.3 + i * 1.7)));
      if (P.fire.length || P.ink) for (const e of embers) { e.t += e.v * 0.032; if (e.t > 1) { e.t = 0; e.f = Math.floor(R(0, 99)); e.p = R(0, 9); } const src = P.fire[e.f % (P.fire.length || 1)] || [R(0, 1), 1, 0.05], a = Math.sin(e.t * Math.PI) * (0.7 + 0.3 * Math.sin(t * 9 + e.p)); put(glow(P.ink ? '255,70,50' : '255,170,80'), src[0] * W + Math.sin(e.p + e.t * 7) * W * 0.05 + (e.p - 4.5) * 5 * e.t, src[1] * H - e.t * H * 0.26, 3.4 * e.s, a); }
      if (P.eyes) P.eyes.forEach(([mx, my, r], i) => { const k = i >> 1, shut = ((t * (0.16 + 0.05 * ((k * 7) % 5)) + k * 0.37) % 1) < 0.045; if (shut) { x.globalCompositeOperation = 'source-over'; x.fillStyle = '#0b0918'; x.beginPath(); x.ellipse(mx * W, my * H, r * W * 1.5, r * W * 1.2, 0, 0, 6.2832); x.fill(); x.globalCompositeOperation = 'lighter'; } else if (!(i & 1)) { const n = P.eyes[i + 1] || [mx, my]; put(glow('255,150,50'), (mx + n[0]) / 2 * W, (my + n[1]) / 2 * H, r * W * 5.4, 0.42 + 0.10 * Math.sin(t * 1.4 + k)); } });
      if (P.aurora) for (let i = 0; i < 6; i++) put(glow(['70,232,172', '80,200,230', '150,130,235'][i % 3]), (0.08 + 0.17 * i + 0.05 * Math.sin(t * 0.23 + i * 1.9)) * W, (0.13 + 0.025 * Math.sin(t * 0.31 + i)) * H, W * (0.20 + 0.05 * Math.sin(t * 0.4 + i * 2)), 0.15 + 0.11 * Math.sin(t * 0.5 + i * 1.3));
      if (P.beam) { const [bx, by, sp, z9 = 1] = P.beam, a = t * sp, X = bx * W, Y = by * H; for (const k of [0, Math.PI]) { const c9 = Math.cos(a + k), s9 = Math.sin(a + k), L = W * z9 * (0.16 + 1.25 * Math.abs(c9)), an = Math.atan2(0.10 + 0.34 * Math.max(0, s9), c9), wd = 0.055 + 0.11 * Math.max(0, s9) + 0.03, q9 = x.createRadialGradient(X, Y, 0, X, Y, L); q9.addColorStop(0, 'rgba(255,240,196,' + (s9 > -0.2 ? 0.62 : 0.30) + ')'); q9.addColorStop(0.5, 'rgba(240,232,214,' + (P.art ? 0.16 : 0.31) + ')'); q9.addColorStop(1, 'rgba(255,226,150,0)'); x.fillStyle = q9; for (const [k9, a9] of P.art ? [[1.25, 0.16], [0.95, 0.20], [0.60, 0.24], [0.28, 0.26]] : [[1, 1]]) { x.globalAlpha = a9; x.beginPath(); x.moveTo(X, Y); x.lineTo(X + Math.cos(an - wd * k9) * L * 1.1, Y + Math.sin(an - wd * k9) * L * 1.1); x.lineTo(X + Math.cos(an + wd * k9) * L * 1.1, Y + Math.sin(an + wd * k9) * L * 1.1); x.fill(); } } const near = Math.max(0, Math.sin(a), Math.sin(a + Math.PI)) ** 12; put(glow('255,240,200'), X, Y, W * z9 * z9 * (0.11 + 0.16 * near), 0.8); }
      if (P.blades) { x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; for (let i = 0; i < 46; i++) { const r9 = ((i * 0.6180) % 1), px = ((i + r9 * 0.7) / 46) * W * 1.06 - W * 0.03, l = H * (0.050 + 0.055 * ((i * 0.37) % 1)) * (0.75 + 0.5 * Math.abs(px / W - 0.5) * 2), b9 = l * (0.16 + 0.14 * Math.sin(t * 1.3 + px * 0.014) + 0.05 * Math.sin(t * 3.1 + i)), w9 = W * 0.0065; x.fillStyle = i % 3 ? '#16244a' : '#1f3260'; x.beginPath(); x.moveTo(px - w9, H + 2); x.quadraticCurveTo(px - w9 * 0.3 + b9 * 0.25, H - l * 0.5, px + b9, H - l); x.quadraticCurveTo(px + w9 * 0.6 + b9 * 0.3, H - l * 0.45, px + w9, H + 2); x.fill(); } x.globalCompositeOperation = 'lighter'; }
      if (P.smoke) for (const [sx, sy, sr] of Array.isArray(P.smoke[0]) ? P.smoke : [P.smoke]) { x.globalCompositeOperation = 'source-over'; for (let i = 0; i < 12; i++) { const u = (t * 0.055 + i / 12) % 1; x.globalAlpha = 0.34 * Math.sin(Math.min(1, u * 1.5) * Math.PI * 0.5) * (1 - u); x.fillStyle = '#e8dce6'; x.beginPath(); x.arc((sx + 0.012 * Math.sin(u * 5 + t * 0.3) + 0.030 * u * u) * W, (sy - 0.23 * u) * H, sr * W * (0.16 + 0.75 * u), 0, 6.2832); x.fill(); } x.globalAlpha = 1; x.globalCompositeOperation = 'lighter'; }
      if (P.hearth && g.Living && g.Living.ember) { x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; const [hx, hy, hr] = P.hearth; g.Living.ember(x, (hx - 0.030) * W, hy * H, hr * W * 0.62, t, 3, 0); g.Living.ember(x, (hx + 0.032) * W, hy * H, hr * W * 0.55, t, 7, 0); g.Living.ember(x, hx * W, hy * H, hr * W, t, 1, 0); x.globalCompositeOperation = 'lighter'; }
      if (P.lamps) P.lamps.forEach(([mx, my, r], i) => { const f = 0.82 + 0.10 * Math.sin(t * 7 + i * 2) + (Math.sin(Math.floor(t * 9 + i * 3) * 91.7) > 0.86 ? 0.35 : 0); put(glow('170,200,255'), mx * W, my * H, r * W * 3.6, 0.42 * f); put(glow('240,247,255'), mx * W, my * H, r * W * 1.3, 0.62 * f); if (g.Living && g.Living.zap && r > 0.02) { x.globalCompositeOperation = 'source-over'; const s = Math.floor(t * 8) + i * 17; g.Living.zap(x, mx * W, (my - r * 0.80) * H, mx * W, (my + r * 0.70) * H, r * W * 0.20, s, { n: 5, jag: 0.22, even: 1, pale: 1 }); x.globalCompositeOperation = 'lighter'; } }); // nothing in them wants to be there
      if (P.storm) { const v = (t + 2.5) % 9.5, n = Math.floor((t + 2.5) / 9.5), a = v < 0.05 ? v / 0.05 : v < 0.9 ? (1 - (v - 0.05) / 0.85) ** 2 : 0; if (a > 0.01) { x.fillStyle = 'rgba(190,205,255,' + 0.30 * a + ')'; x.fillRect(0, 0, W, H); const X = W * (0.24 + 0.52 * ((n * 0.618) % 1)); put(glow('170,190,255'), X, H * 0.22, W * 0.4, 0.5 * a); if (g.Living && g.Living.zap && v < 0.42) { x.globalAlpha = Math.min(1, a * 1.6); g.Living.zap(x, X, -4, X + W * 0.10 * Math.sin(n * 2.3), H * 0.30, W * 0.013, n * 7 + Math.floor(v * 9), { fork: 4, n: 9, jag: 0.12, even: 1, pale: 1 }); x.globalAlpha = 1; x.globalCompositeOperation = 'lighter'; } } } // one soft flash every nine seconds or so
      if (P.gale) { x.globalCompositeOperation = 'source-over'; x.lineCap = 'round'; for (let i = 0; i < 26; i++) { const z = 0.4 + 0.6 * ((i * 7) % 11) / 10, u = (t * (0.45 + 0.5 * z) + i * 0.271) % 1.5 - 0.25, py = ((i * 0.377 + 0.05 * Math.sin(t * 0.7 + i)) % 1) * H, l = W * (0.08 + 0.16 * z), gust = 0.55 + 0.45 * Math.sin(t * 0.6 + i * 0.2); x.globalAlpha = 0.34 * z * gust; x.strokeStyle = '#eef6ff'; x.lineWidth = 0.8 + 1.8 * z; x.beginPath(); x.moveTo(u * W, py); x.quadraticCurveTo(u * W + l * 0.5, py + 5, u * W + l, py - 3 + 10 * z); x.stroke(); } for (let i = 0; i < 40; i++) { const z = 0.4 + 0.6 * ((i * 5) % 9) / 8, u = (t * (0.30 + 0.35 * z) + i * 0.193) % 1.2 - 0.1, py = ((i * 0.313 + t * 0.10 * z) % 1.05) * H; x.globalAlpha = 0.9 * z; x.fillStyle = '#ffffff'; x.beginPath(); x.arc(u * W, py, W * 0.0062 * z + 0.5, 0, 6.2832); x.fill(); } x.globalAlpha = 1; x.globalCompositeOperation = 'lighter'; }
      for (let i = 0; i < (P.snow || 0); i++) { const z = 0.35 + 0.65 * ((i * 7) % 11) / 10, u = (t * 0.075 * z + i * 0.137) % 1.06, px = (((i * 0.311 + t * 0.020 * z + 0.018 * Math.sin(t * 0.9 + i)) % 1) + 1) % 1 * W; x.globalAlpha = 0.85 * z; x.fillStyle = '#eaf4ff'; x.beginPath(); x.arc(px, (u - 0.03) * H, W * 0.0052 * z + 0.4, 0, 6.2832); x.fill(); } x.globalAlpha = 1;
      for (const d of dust) { const px = (d.x + t * 0.006 * d.z + Math.sin(t * 0.3 + d.p) * 0.015) % 1, py = (d.y - t * 0.009 * d.z + 9) % 1; put(glow(P.haze), px * W, py * H, 2.6 * d.z + 0.6, 0.34 * d.z * (0.6 + 0.4 * Math.sin(t * 0.9 + d.p))); }
      for (const m of mist) { m.x += m.v * 0.032; if (m.x > 1.4) m.x = -0.4; if (m.x < -0.4) m.x = 1.4; x.globalAlpha = 0.085 * m.s; const r = W * 0.5 * m.s; x.drawImage(glow(P.haze), m.x * W - r, m.y * H - r * 0.32, r * 2, r * 0.64); }
      x.globalAlpha = 1; requestAnimationFrame(draw);
    }
    requestAnimationFrame(draw);
  }
  // Trees that talk behind your back: their mouths never quite stop, and when they whisper aloud (loud: 0 to 1) all of them join in. Dead leaves come down in between.
  function gossip(x, P, t, W, H, loud) {
    for (const [mx, my, mw, ph] of P.mouths) { const mur = Math.max(0, Math.sin(t * 0.43 + ph * 3)) ** 2, open = 0.18 + 0.30 * mur * Math.abs(Math.sin(t * 5.1 + ph)) + loud * (0.35 + 0.65 * Math.abs(Math.sin(t * 7.3 + ph) * Math.sin(t * 3.1 + ph * 2))), rx = mw * W * (1.02 - 0.12 * open), ry = mw * W * (0.40 + 0.62 * open), px = mx * W, py = my * H + ry * 0.12; x.globalCompositeOperation = 'source-over'; x.fillStyle = '#4a5796'; x.beginPath(); x.ellipse(px, py, rx * 1.24, ry * 1.34, 0, 0, TAU); x.fill(); x.fillStyle = '#23264f'; x.beginPath(); x.ellipse(px + rx * 0.05, py + ry * 0.10, rx * 1.17, ry * 1.22, 0, 0, TAU); x.fill(); x.fillStyle = '#08060f'; x.beginPath(); for (let i = 0; i < 18; i++) { const a = i / 18 * TAU, w = 1 + 0.09 * Math.sin(a * 5 + ph); x[i ? 'lineTo' : 'moveTo'](px + Math.cos(a) * rx * w, py + Math.sin(a) * ry * w); } x.fill(); }
    for (let i = 0; i < (P.leaves || 0); i++) { const v = 0.030 + 0.018 * ((i * 7) % 5) / 4, u = (t * v + i * 0.137) % 1.1, z = 0.5 + 0.5 * ((i * 3) % 7) / 6, px = (((i * 0.311 + 0.05 * Math.sin(t * 0.9 + i * 2) + u * 0.12) % 1) + 1) % 1 * W, py = (u - 0.05) * H, l = W * 0.013 * (0.6 + z); x.save(); x.translate(px, py); x.rotate(Math.sin(t * 1.4 + i) * 0.9 + i); x.scale(1, 0.35 + 0.65 * Math.abs(Math.cos(t * 1.9 + i * 1.3))); x.globalAlpha = 0.9; x.fillStyle = ['#a5533a', '#7a4152', '#c47a3f'][i % 3]; x.strokeStyle = '#0a0711'; x.lineWidth = Math.max(0.7, l * 0.12); x.beginPath(); x.moveTo(-l, 0); x.quadraticCurveTo(-l * 0.1, -l * 0.8, l, 0); x.quadraticCurveTo(-l * 0.1, l * 0.8, -l, 0); x.fill(); x.stroke(); x.restore(); }
    x.globalAlpha = 1;
  }
  function room(seed, place) {
    const P = PLACES[place]; if (!P) return g.Rooms.paint(seed, place);
    const el = document.createElement('div'), box = document.createElement('div'), im = document.createElement('img'), c = document.createElement('canvas'); el.className = 'room at-' + place + (P.tall ? ' tall' : P.art ? ' art9' : ''); box.className = 'room-in'; im.alt = ''; im.src = load('room/' + place).src;
    im.onerror = () => { if (place !== 'title') el.replaceWith(g.Rooms.paint(seed, place)); }; box.append(im, c); el.append(box); if (!calm) live(c, P); return el;
  }

  // A place that passes by while somebody walks along in front of it: the ground at the speed of their feet (pace: pixels a second), what is behind it far more slowly. One picture for each of them (tools/ink/stroll.py): above, what is far away (that many pixels), below it the ground; 860 of its pixels are as high as the page's own picture. Both stand next to their own mirror picture, over and over
  const PASS = { nim: [592, 349, {}], tess: [660, 206, {}], bram: [659, 262, { snow: 46 }], iva: [650, 262, { snow: 26 }], vera: [602, 373, {}], neve: [654, 262, { snow: 40 }] };
  function passing(id, pace) {
    const Q = PASS[id]; if (!Q || calm) return null; const el = document.createElement('div'), c = document.createElement('canvas'), rows = [], all = Q[0] + Q[1]; el.className = 'room passing of-' + id;
    for (const [k, h, v] of [['far', Q[0], pace * 0.22], ['near', Q[1], pace]]) { const row = document.createElement('div'); row.className = 'row9 ' + k; row.style.height = h / 8.6 + '%'; for (let i = 0; i < 4; i++) { const t = document.createElement('div'), im = document.createElement('img'); t.style.cssText = 'aspect-ratio:1400/' + h + (i % 2 ? ';scale:-1 1' : ''); im.alt = ''; im.src = load('room/walk-' + id).src; im.style.height = all / h * 100 + '%'; t.append(im); row.append(t); } el.append(row); rows.push([row, v]); }
    el.append(c); live(c, { fire: [], leaves: 0, mouths: [], haze: '200,214,255', ...Q[2] }); requestAnimationFrame(() => rows.forEach(([r, v]) => { r.style.animationDuration = ((r.offsetWidth || 1600) / 2 / v).toFixed(2) + 's'; })); return el;
  }

  // ---------- characters ----------
  const FIGS = /*FIGS*/{
    odo: { h: 1.859, k: 1.0, face: [0.56, 0.16, 0.5] },
    moth: { h: 1.865, k: 1.12, face: [0.4, 0.15, 0.5] },
    wren: { h: 2.084, k: 0.96, face: [0.52, 0.25, 0.46] },
    pell: { h: 2.136, k: 0.98, face: [0.62, 0.2, 0.52] },
    quill: { h: 2.348, k: 1.12, face: [0.62, 0.285, 0.46] },
    quill0: { h: 2.348, k: 1.12, face: [0.62, 0.285, 0.46] },
    nim: { h: 1.879, k: 1.2, face: [0.52, 0.1, 0.26] },
    fib: { h: 0.963, k: 0.78, face: [0.74, 0.46, 0.52] },
    whopper: { h: 0.897, k: 0.92, face: [0.67, 0.42, 0.5] },
    pruett: { h: 1.5, k: 1.02, face: [0.46, 0.11, 0.36] },
    stranger: { h: 1, k: 0.8, face: [0.38, 0.13, 0.3] },
    rat: { h: 0.504, k: 0.58, face: [0.78, 0.36, 0.44] },
    slime: { h: 0.946, k: 0.72, face: [0.5, 0.55, 0.8] },
    bat: { h: 0.394, k: 0.5, face: [0.5, 0.42, 0.34] },
    spider: { h: 0.681, k: 0.66, face: [0.6, 0.42, 0.44] },
    ghost: { h: 1.341, k: 1.0, face: [0.5, 0.26, 0.62] },
    bones: { h: 1.863, k: 1.12, face: [0.42, 0.28, 0.44] },
    hexer: { h: 1.715, k: 1.08, face: [0.5, 0.24, 0.5] },
    mimic: { h: 1.097, k: 0.82, face: [0.55, 0.3, 0.9] },
    ogre: { h: 0.995, k: 1.0, face: [0.62, 0.25, 0.5] },
    castellan: { h: 1.576, k: 1.12, face: [0.56, 0.2, 0.44] },
    castellan2: { h: 1.401, k: 1.14, face: [0.62, 0.27, 0.46] },
    chest: { h: 0.783, k: 0.74, face: [0.5, 0.5, 1.02] },
    chestOpen: { h: 1.060, k: 0.86, face: [0.5, 0.55, 1.05] },
    grave: { h: 1.140, k: 0.78, face: [0.5, 0.45, 0.8] },
    inkling: { h: 1.195, k: 0.78, face: [0.5, 0.62, 0.7] },
    comma: { h: 1.406, k: 0.8, face: [0.6, 0.3, 0.7] },
    foldbat: { h: 0.413, k: 0.5, face: [0.5, 0.3, 0.3] },
    hatch: { h: 0.722, k: 0.68, face: [0.55, 0.45, 0.42] },
    squid: { h: 1.150, k: 0.94, face: [0.48, 0.42, 0.66] },
    footnote: { h: 1.005, k: 0.86, face: [0.62, 0.72, 0.5] },
    copygate: { h: 1.072, k: 1.0, face: [0.5, 0.45, 0.8] },
    proof: { h: 1.989, k: 1.12, face: [0.45, 0.24, 0.6] },
    bookworm: { h: 1.662, k: 1.12, face: [0.46, 0.22, 0.56] },
    copyist: { h: 1.527, k: 1.18, face: [0.53, 0.27, 0.42] },
    copyist2: { h: 1.389, k: 1.18, face: [0.53, 0.27, 0.42] },
    linnet: { h: 2.276, k: 0.98, face: [0.5, 0.18, 0.5] },
    traveller: { h: 2.272, k: 1.02, face: [0.5, 0.2, 0.55] },
  }/*END*/; // name: height against width of its picture
  const has = (n) => !!FIGS[n];
  const MOVES = {
    strike: [{ transform: 'none' }, { transform: 'translateY(4%) scale(.97,.95)', offset: 0.3 }, { transform: 'translate(7%,-7%) scale(1.08) rotate(4deg)', offset: 0.55 }, { transform: 'none' }], cast: [{ transform: 'none' }, { transform: 'translateY(-7%) scale(1.05)', filter: 'brightness(1.5) drop-shadow(0 0 14px #ffd27a)', offset: 0.5 }, { transform: 'none' }],
    hurt: [{ transform: 'none', filter: 'none' }, { transform: 'translate(-8%,2%) rotate(-6deg)', filter: 'brightness(2.6) saturate(.2)', offset: 0.25 }, { transform: 'none', filter: 'none' }], guard: [{ transform: 'none' }, { transform: 'scale(1.05,.95)', filter: 'brightness(1.35) drop-shadow(0 0 12px #8fd0ff)', offset: 0.4 }, { transform: 'none' }],
    happy: [{ transform: 'none' }, { transform: 'translateY(-9%) scale(.98,1.04)', offset: 0.3 }, { transform: 'scale(1.04,.95)', offset: 0.6 }, { transform: 'none' }],
  };
  // A standing figure: 48 units wide on the page, like the painted ones, but as tall as its render.
  function figure(name, unit) {
    const el = document.createElement('div'), im = document.createElement('img'), w = 48 * unit; el.className = 'px doll fig'; el.style.cssText = 'width:' + w + 'px;height:' + w * 1.22 + 'px;animation-delay:-' + R(0, 3).toFixed(2) + 's'; im.alt = ''; im.draggable = false; im.src = load('who/' + name).src; im.style.cssText = 'position:absolute;left:50%;bottom:-3%;height:' + 103 * (FIGS[name].k || 1) + '%;max-width:none;translate:-50% 0;transform-origin:50% 92%'; el.append(im);
    el.act = (pose, ms) => { if (!calm && MOVES[pose]) im.animate(MOVES[pose], { duration: Math.max(260, ms || 700), easing: 'ease-out', iterations: pose === 'happy' && !ms ? 3 : 1 }); }; el.blink = () => {}; return el;
  }
  // Head and shoulders. css = width on the page.
  function face(name, css) { const el = document.createElement('div'), im = document.createElement('img'), f = FIGS[name].face || [0.5, 0.2, 0.42]; el.className = 'px bust'; el.style.cssText = 'position:relative;overflow:hidden;width:' + css + 'px;height:' + css + 'px'; im.alt = ''; im.src = load('who/' + name).src; const W = css / f[2]; im.style.cssText = 'position:absolute;max-width:none;width:' + W + 'px;left:' + (css / 2 - f[0] * W) + 'px;top:' + (css / 2 - f[1] * W * FIGS[name].h) + 'px'; el.append(im); el.act = () => {}; return el; }

  // A story moment: a rendered sequence filling the screen, with its own light. Its last frame holds until the player moves on.
  function moment(name, snd) {
    const F = MOMENTS[name], el = document.createElement('div'), c = document.createElement('canvas'), x = c.getContext('2d'); el.className = 'moment'; el.append(c); if (!F) return el; const list = Array.from({ length: F.n }, (_, i) => load(name + '/' + String(i).padStart(2, '0'))), sp = []; let t0 = 0, rang = false, W = 0, H = 0;
    const draw = (now) => {
      if (!c.isConnected) { if (t0) return; return requestAnimationFrame(draw); } if (!list.every((i) => i.complete)) return requestAnimationFrame(draw); if (!t0) { t0 = now; const D = Math.min(2, g.devicePixelRatio || 1); W = el.clientWidth; H = el.clientHeight; c.width = W * D; c.height = H * D; x.setTransform(D, 0, 0, D, 0, 0); }
      const t = (now - t0) / F.ms, f = calm ? F.n - 1 : Math.min(F.n - 1, t * (F.n - 1)), a = Math.floor(f), im = list[a], nx = list[Math.min(F.n - 1, a + 1)], w = W * F.zoom * (1 + 0.05 * Math.min(1, t)), h = w * im.naturalHeight / im.naturalWidth, px = W * 0.5 - F.at[0] * w, py = H * 0.36 - F.at[1] * h, live_ = t > F.from && t < F.to; x.globalAlpha = 1; x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, W, H);
      const lx = px + F.glow[0] * w, ly = py + F.glow[1] * h, pow = Math.max(0, Math.min(1, (t - F.from) * 6)) * (live_ ? 1 : 0.45 + 0.1 * Math.sin(now * 0.004)), put = (s, X, Y, r, al) => { x.globalAlpha = Math.max(0, Math.min(1, al)); x.drawImage(s, X - r, Y - r, r * 2, r * 2); }; x.globalCompositeOperation = 'lighter'; put(glow(F.c), lx, ly, W * 0.95, 0.34 * pow); x.globalCompositeOperation = 'source-over'; x.globalAlpha = 1; x.drawImage(im, px, py, w, h); x.globalAlpha = f - a; x.drawImage(nx, px, py, w, h); x.globalAlpha = 1;
      x.globalCompositeOperation = 'destination-out'; for (const [y0, y1] of [[py - 1, py + h * 0.2], [py + h + 1, py + h * 0.72]]) { const q = x.createLinearGradient(0, y0, 0, y1); q.addColorStop(0, 'rgba(0,0,0,1)'); q.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = q; x.fillRect(0, Math.min(y0, y1), W, Math.abs(y1 - y0)); }
      x.globalCompositeOperation = 'lighter'; put(glow(F.c), lx, ly, W * 0.34 * (1 + 0.06 * Math.sin(now * 0.02)), 0.5 * pow); if (live_) { put(glow('255,240,200'), lx, ly, W * 0.1 * (1 + 0.3 * Math.random()), 0.7); for (let i = 0; i < 3; i++) sp.push({ x: lx + R(-12, 12), y: ly + R(-10, 10), vx: R(-3.4, 3.4), vy: R(-5, 0.5), t: 0, l: R(0.4, 1.1) }); if (!rang) { rang = true; snd('ult'); } }
      x.lineCap = 'round'; for (let i = sp.length - 1; i >= 0; i--) { const p = sp[i]; p.t += 0.0167; if (p.t > p.l) { sp.splice(i, 1); continue; } p.x += p.vx; p.y += p.vy; p.vy += 0.13; x.globalAlpha = 1 - p.t / p.l; x.strokeStyle = 'rgb(255,' + Math.round(220 - 110 * p.t / p.l) + ',90)'; x.lineWidth = 2; x.beginPath(); x.moveTo(p.x - p.vx * 1.8, p.y - p.vy * 1.8); x.lineTo(p.x, p.y); x.stroke(); } if (!calm || t < 1) requestAnimationFrame(draw);
    }; requestAnimationFrame(draw); return el;
  }
  const MOMENTS = { 'nim-thread': { n: 0 } }; // drawn live in living.js
  const warmMoments = (lines) => (lines || []).forEach(([, , fx]) => { if (fx && fx.scene && MOMENTS[fx.scene]) for (let i = 0; i < MOMENTS[fx.scene].n; i++) load(fx.scene + '/' + String(i).padStart(2, '0')); });

  // ---------- sparks in battle ----------
  function vfx(field) {
    const c = document.createElement('canvas'), x = c.getContext('2d'), P = []; c.id = 'vfx'; field.append(c); let on = false, D = Math.min(2, g.devicePixelRatio || 1);
    const step = () => {
      if (!P.length || !c.isConnected) { on = false; x.clearRect(0, 0, c.width, c.height); return; } x.setTransform(D, 0, 0, D, 0, 0); x.clearRect(0, 0, c.width, c.height); x.globalCompositeOperation = 'lighter'; x.lineCap = 'round';
      for (let i = P.length - 1; i >= 0; i--) {
        const p = P[i]; p.t += 0.0167; const u = p.t / p.life; if (u >= 1) { P.splice(i, 1); continue; } if (u < 0) continue; const a = 1 - u;
        if (p.k === 'spark') { p.x += p.vx; p.y += p.vy; p.vy += p.g; p.vx *= 0.955; p.vy *= 0.955; x.strokeStyle = 'rgba(' + p.c + ',' + a + ')'; x.lineWidth = p.r * a; x.beginPath(); x.moveTo(p.x - p.vx * 2.4, p.y - p.vy * 2.4); x.lineTo(p.x, p.y); x.stroke(); }
        else if (p.k === 'mote') { p.x += Math.sin(p.t * 5 + p.p) * 0.5; p.y += p.vy; const r = p.r * (0.5 + a); x.globalAlpha = Math.sin(u * Math.PI); x.drawImage(glow(p.c), p.x - r, p.y - r, r * 2, r * 2); x.globalAlpha = 1; }
        else if (p.k === 'flash') { x.globalAlpha = a * a; const r = p.r * (0.6 + u * 0.7); x.drawImage(glow(p.c), p.x - r, p.y - r, r * 2, r * 2); x.globalAlpha = 1; }
        else if (p.k === 'ring') { const e = 1 - (1 - u) ** 3; x.strokeStyle = 'rgba(' + p.c + ',' + a * 0.9 + ')'; x.lineWidth = 6 * a + 0.5; x.beginPath(); x.ellipse(p.x, p.y, p.r * e, p.r * e * (p.q || 1), 0, 0, TAU); x.stroke(); }
        else if (p.k === 'slash') { const e = Math.min(1, u * 2.6), f = Math.max(0, u * 1.7 - 0.7); x.save(); x.translate(p.x, p.y); x.rotate(p.p); for (const [w, col] of [[13, p.c], [5, '255,255,255']]) { x.fillStyle = 'rgba(' + col + ',' + a + ')'; x.beginPath(); const A = -p.r + 2 * p.r * f, B = -p.r + 2 * p.r * e; x.moveTo(A, 0); x.quadraticCurveTo((A + B) / 2, -w - p.r * 0.22, B, 0); x.quadraticCurveTo((A + B) / 2, w * 0.1 - p.r * 0.22, A, 0); x.fill(); } x.restore(); }
      } requestAnimationFrame(step);
    };
    return function burst(el, kind, big) {
      if (calm || !el.isConnected) return; const b = el.getBoundingClientRect(), f = field.getBoundingClientRect(); if (c.width !== Math.round(f.width * D)) { c.width = Math.round(f.width * D); c.height = Math.round(f.height * D); }
      const X = b.left - f.left + b.width / 2, Y = b.top - f.top + b.height * 0.5, add = (k, o) => P.push({ k, x: X, y: Y, t: 0, life: 0.5, r: 3, g: 0.14, c: '255,190,90', ...o });
      if (kind === 'hit') { add('flash', { r: big ? 120 : 78, life: 0.26, c: '255,150,70' }); add('slash', { r: big ? 84 : 58, p: R(-0.9, -0.3), life: 0.36, c: '255,110,60' }); if (big) add('slash', { r: 78, p: R(0.5, 1), t: -0.07, life: 0.36, c: '255,190,80' }); for (let i = 0; i < (big ? 46 : 26); i++) { const a = R(0, TAU), v = R(2, big ? 13 : 9); add('spark', { vx: Math.cos(a) * v, vy: Math.sin(a) * v - 2, life: R(0.3, 0.75), r: R(1, 3.2), c: ['255,220,150', '255,150,60', '255,90,50'][i % 3] }); } }
      else if (kind === 'block') { add('flash', { r: 74, life: 0.3, c: '110,180,255' }); add('ring', { r: 66, life: 0.45, c: '160,215,255' }); for (let i = 0; i < 16; i++) { const a = R(0, TAU), v = R(2, 7); add('spark', { vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: R(0.25, 0.5), r: 2, c: '190,230,255' }); } }
      else if (kind === 'shield') { add('ring', { r: 70, life: 0.6, c: '130,195,255' }); add('flash', { r: 80, life: 0.5, c: '80,150,255' }); }
      else if (kind === 'heal') { add('flash', { r: 90, life: 0.6, c: '150,255,140' }); for (let i = 0; i < 20; i++) add('mote', { x: X + R(-46, 46), y: Y + R(0, 56), vy: R(-1.9, -0.7), t: -R(0, 0.3), life: R(0.6, 1.1), r: R(5, 12), p: R(0, 9), c: i % 3 ? '170,255,150' : '255,235,150' }); }
      else if (kind === 'power') { add('ring', { y: Y + b.height * 0.42, r: 74, q: 0.3, life: 0.6, c: '255,200,90' }); for (let i = 0; i < 18; i++) add('mote', { x: X + R(-42, 42), y: Y + R(20, 60), vy: R(-3.2, -1.3), t: -R(0, 0.2), life: R(0.5, 0.9), r: R(5, 10), p: R(0, 9), c: '255,190,80' }); }
      else if (kind === 'die') { for (let i = 0; i < 34; i++) add('mote', { x: X + R(-40, 40), y: Y + R(-46, 46), vy: R(-2.6, -0.5), t: -R(0, 0.25), life: R(0.6, 1.2), r: R(4, 11), p: R(0, 9), c: i % 2 ? '255,120,60' : '255,210,140' }); add('flash', { r: 110, life: 0.45, c: '255,170,90' }); }
      if (!on) { on = true; requestAnimationFrame(step); }
    };
  }
  g.Scene = { moment, MOMENTS, warmMoments, room, passing, figure, face, has, vfx, load, PLACES, FIGS, imgs, MOVES };
})(window);
