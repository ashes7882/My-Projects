# Daybreak Thieves as an Expo project

One app for Android and iPhone. The game itself stays in the folder above, in one copy: `npm run pack` turns it into a small page (half a megabyte) and some 180 pieces of at most half a megabyte (`assets/game-text.js`). The app shows the page full screen, and the page asks for the pieces, a handful at a time, and again for whatever gets lost on the way. `assets/game.html` is the same page with all of its pieces already in it, for the checks.

**Never hand the game over as one text.** Until 0.23.1 it was, and Android copies such a text several times on its way into the page view. At 28 MB that just worked. In 0.22.0 a comment contained a single "..." written as one character; it does not fit into one byte, so Android kept the whole text at two bytes a letter, 60 MB for every copy, and the app died as soon as it was opened. `pack.mjs` now lets only plain letters through, and the tests make sure that no single text is large. The checks in a browser cannot see this kind of fault: it has to be looked for on a phone.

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

## The app for testers

The easiest way to test on Android is the app itself (`APP_KIND=test`, id `com.daybreakthieves.game.expotest`), not Expo Go. It looks on the channel `test` for a newer version each time it starts, gets it in the background and then offers to restart, so nobody has to install anything twice. The version for the shops listens to the channel `shop` instead.

Only the game and `App.js` can be sent this way. After adding or updating a native package, build and install a new app.

Testers also get "Jump to ..." on the title screen, which opens the newest stage. It is never in the version for the shops.

## Trying it with Expo Go, without a computer

Expo Go on a phone updates itself, and a newer Expo Go does not open this project ("not compatible"). Then use the app above, or install Expo Go for SDK 54 from expo.dev/go.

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

- Android test versions install straight from a link: open the project's Builds page on expo.dev on the phone, choose the newest build with the profile `test`, and press Install. After that, new versions of the game reach the app by themselves through `eas update`, so a new build is only needed after a native package, the icon or a setting in `app.config.js` has changed.
- The Android signing key was made by Expo and is kept on the Expo account (`npx eas-cli@latest credentials`), so every later build installs over the last one. Before the shop version goes out, download a copy of its key and keep it somewhere safe.
- The first build ran with `--no-wait`; its state can be read with `npx eas-cli@latest build:list`.
- iPhone builds, TestFlight and the App Store need the Apple Developer Program. Google Play needs a Play Console account.
- `eas-build-post-install` packs the game on Expo's servers, because the packed page is not kept in git.

Never commit signing keys: this repository is public. `.gitignore` already leaves them out.

## Needs

Android 8 with a web view of version 111 or newer; iPhone with iOS 16.4 or newer. The game works without internet.
