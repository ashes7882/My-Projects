// APP_KIND=test makes the version for testers: its own id, so it can sit next to the shop version on one phone.
const test = process.env.APP_KIND === 'test', id = 'com.daybreakthieves.game' + (test ? '.expotest' : ''), night = '#0b0910';

export default {
  name: 'Daybreak Thieves',
  slug: 'daybreak-thieves',
  version: '0.2.0',
  orientation: 'portrait',
  icon: './assets/icon.png',
  userInterfaceStyle: 'dark',
  backgroundColor: night,
  platforms: ['ios', 'android'],
  assetBundlePatterns: ['assets/*'],
  extra: { test },
  ios: { bundleIdentifier: id, buildNumber: '1', supportsTablet: false, requireFullScreen: true, config: { usesNonExemptEncryption: false } },
  android: {
    package: id,
    versionCode: 1,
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
