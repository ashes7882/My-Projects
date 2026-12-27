# Daybreak Thieves as an Expo project

One app for Android and iPhone. The game itself stays in the folder above, in one copy: `npm run pack` puts all of it (scripts, styles, fonts, pictures) into a single page, `assets/game.html`, and the app shows that page full screen. Every command below packs first, so changes to the game are always included.

    npm install
    npm start          # scan the code with Expo Go on a phone in the same Wi-Fi
    npm run tunnel     # the same, for a phone on another network
    npm test           # tests of the shell
    npm run check      # bundles for both kinds of phone

- **App.js** is the whole shell: full screen, safe edges, back button, screen stays on, a second copy of the save, the share menu for feedback, and a fresh start if the phone runs out of memory.
- **app.config.js** holds the name, icons and ids. `APP_KIND=test` gives testers their own version, which can sit next to the shop version.
- **../phone/** holds the phone-only parts of the page, shared with the older `../android/` app.

## Why Expo SDK 54

The free Expo Go in Apple's App Store stops at SDK 54. Newer versions need a paid Apple developer membership just to try the game on an iPhone. To move up later: `npx expo install expo@latest --fix`, then `npm test` and `npm run check`.

## Trying it with Expo Go, without a computer

The game is on Expo's servers, on the channel `test`. To send a new version to it:

    npm run pack
    npx eas-cli@latest update --channel test --message "what changed"

The code to scan never changes. It says: `exp://u.expo.dev/<project id>?runtime-version=exposdk:54.0.0&channel-name=test`. Expo Go opens it only when signed in to the account that owns the project, and only the SDK 54 version of Expo Go fits.

If the game does not open, the app tries a second way and then writes the reason on the screen. A white square with the app's name is Expo Go's own waiting screen, before the app has started. If it stays, the app crashed at once: run the project in Expo Go on an emulator and read `adb logcat`. (Once it was a setting of the page view with the wrong kind of value, which only Android minds; a test now checks every setting.)

## Building and releasing (needs an Expo account)

    npx eas-cli@latest login
    npx eas-cli@latest build --profile test               # a version for testers
    npx eas-cli@latest build --profile shop               # a version for the shops
    npx eas-cli@latest submit --profile shop

- Android test versions install straight from a link.
- iPhone builds, TestFlight and the App Store need the Apple Developer Program. Google Play needs a Play Console account.
- `eas-build-post-install` packs the game on Expo's servers, because `assets/game.html` is not kept in git.

Never commit signing keys: this repository is public. `.gitignore` already leaves them out.

## Needs

Android 8 with a web view of version 111 or newer; iPhone with iOS 16.4 or newer. The game works without internet.
