// APP_KIND=test makes the version for testers: its own id, so it can sit next to the shop version on one phone.
const test = process.env.APP_KIND === 'test', id = 'com.daybreakthieves.game' + (test ? '.expotest' : ''), night = '#0b0910';

// The project on expo.dev. Filled in once it is connected; with it, new versions can be sent to phones without a new install.
const project = '6ed40c94-c0c6-4759-806c-538e1b3c9640';

export default {
  name: 'Daybreak Thieves',
  slug: 'daybreak-thieves',
  version: '0.33.1',
  orientation: 'portrait',
  icon: './assets/icon.png',
  userInterfaceStyle: 'dark',
  backgroundColor: night,
  platforms: ['ios', 'android'],
  extra: { test, ...(project && { eas: { projectId: project } }) },
  runtimeVersion: { policy: 'sdkVersion' }, // what Expo Go looks for
  // An installed app looks here for a newer version each time it starts, gets it in the background, and offers to restart (NewVersion in App.js).
  ...(project && { updates: { url: `https://u.expo.dev/${project}`, requestHeaders: { 'expo-channel-name': test ? 'test' : 'shop' }, checkAutomatically: 'ON_LOAD', fallbackToCacheTimeout: 0 } }),
  ios: { bundleIdentifier: id, buildNumber: '1', supportsTablet: false, requireFullScreen: true, config: { usesNonExemptEncryption: false } },
  android: {
    package: id,
    versionCode: 24,
    adaptiveIcon: { backgroundImage: './assets/icon-back.png', foregroundImage: './assets/icon-front.png', monochromeImage: './assets/icon-mark.png', backgroundColor: '#ec5c58' },
    permissions: [],
    blockedPermissions: ['android.permission.READ_EXTERNAL_STORAGE', 'android.permission.WRITE_EXTERNAL_STORAGE', 'android.permission.SYSTEM_ALERT_WINDOW', 'android.permission.VIBRATE'],
  },
  plugins: [
    ['expo-build-properties', { ios: { deploymentTarget: '16.4' }, android: { minSdkVersion: 26 } }], // older phones cannot draw the game
    ['expo-splash-screen', { backgroundColor: night, image: './assets/splash.png', imageWidth: 180 }],
    ['expo-navigation-bar', { visibility: 'hidden', behavior: 'overlay-swipe' }],
  ],
};
