# The Android app

A small native shell round the game. The game stays plain web files in the folder above; the build copies only what Daybreak Thieves uses into the app (see `copyGame` in `app/build.gradle`) and adds two phone-only files from `../phone/`, which the Expo app shares.

- **Offline.** No permissions at all, not even internet. Every request is answered from the app's own files.
- **Back button** closes what is open, or opens the menu. Only the title screen lets go of the app.
- **Saves** live in the web view, with a second copy in the app's own storage (`phone-start.js`).
- **Feedback** ("Tell us what you think") opens the phone's share menu with a filled-in text: version, phone model, how far they got, how smoothly it ran, any errors. Nothing is sent by itself.
- **Old phones:** Android 8 or newer, with Android System WebView 111 or newer. Older web views get a friendly "please update" page.

## Building

Needs a JDK (17 or newer), Gradle 8.13 or newer, and the Android SDK (platform 36, build tools 36.0.0). Put `sdk.dir=/path/to/sdk` in `local.properties`.

    export DAYBREAK_KEYSTORE=/path/to/daybreak-test.jks DAYBREAK_KEY_PASSWORD=...
    gradle assemblePreview         # app/build/outputs/apk/preview/
    gradle testPreviewUnitTest     # runs the shell in a simulated Android 8, 10, 13 and 16

For every new version, raise `versionCode` by one and change `versionName`.

## The signing key

**Never commit it: this repository is public.** An update only installs over an older version if both are signed with the same key. The test key belongs to the owner of the game, who has a copy. The test app has its own id (`com.daybreakthieves.game.test`), so the shop version can have a different key and sit beside it.
