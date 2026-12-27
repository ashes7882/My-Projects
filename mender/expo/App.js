import AsyncStorage from '@react-native-async-storage/async-storage';
import { Asset } from 'expo-asset';
import Constants from 'expo-constants';
import * as Device from 'expo-device';
import { useKeepAwake } from 'expo-keep-awake';
import * as NavigationBar from 'expo-navigation-bar';
import * as SplashScreen from 'expo-splash-screen';
import { StatusBar } from 'expo-status-bar';
import { useCallback, useEffect, useRef, useState } from 'react';
import { BackHandler, Platform, Pressable, Share, StyleSheet, Text, ToastAndroid, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { WebView } from 'react-native-webview';

import game from './assets/game.html';

SplashScreen.preventAutoHideAsync().catch(() => {});

const SHELF = 'game:'; // where the second copy of the save lives
const droid = Platform.OS === 'android';
const info = {
  about: `${Device.manufacturer ?? ''} ${Device.modelName ?? 'phone'}, ${Device.osName ?? Platform.OS} ${Device.osVersion ?? ''}`.trim(),
  version: `${Constants.expoConfig?.version ?? '?'}${Constants.expoConfig?.extra?.test ? ' test' : ''}`,
};

// Text for a script inside the page: also safe where a line may not contain these two characters.
const forPage = (v) => JSON.stringify(v).replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');

async function savedGame() {
  const keys = (await AsyncStorage.getAllKeys()).filter((k) => k.startsWith(SHELF));
  return Object.fromEntries((await AsyncStorage.multiGet(keys)).filter(([, v]) => v !== null).map(([k, v]) => [k.slice(SHELF.length), v]));
}

export default function App() {
  const web = useRef(null);
  const [uri, setUri] = useState(null);
  const [trouble, setTrouble] = useState(false);
  const [round, setRound] = useState(0); // a new number starts the page again
  useKeepAwake();

  const unpack = useCallback(() => {
    setTrouble(false);
    Asset.fromModule(game).downloadAsync().then((a) => setUri(a.localUri ?? a.uri)).catch(() => setTrouble(true));
  }, []);
  useEffect(unpack, [unpack]);
  useEffect(() => { if (trouble) SplashScreen.hideAsync().catch(() => {}); }, [trouble]);
  useEffect(() => { if (droid) NavigationBar.setVisibilityAsync('hidden').catch(() => {}); }, []);

  // The back button: the game steps back by itself, and only from its title screen does the app close.
  useEffect(() => {
    const s = BackHandler.addEventListener('hardwareBackPress', () => {
      if (!web.current) return false;
      web.current.injectJavaScript("window.sayToApp && sayToApp('back', { done: !!(window.phoneBack && phoneBack()) }); true;");
      return true;
    });
    return () => s.remove();
  }, []);

  const hear = useCallback(async (e) => {
    let m;
    try { m = JSON.parse(e.nativeEvent.data); } catch { return; }
    if (m.t === 'hello') {
      const kept = await savedGame().catch(() => ({}));
      web.current?.injectJavaScript(`window.hello && hello(${forPage(kept)}, ${forPage(info)}); true;`);
      SplashScreen.hideAsync().catch(() => {});
    } else if (m.t === 'keep') AsyncStorage.setItem(SHELF + m.k, String(m.v)).catch(() => {});
    else if (m.t === 'share') Share.share({ message: String(m.text) }).catch(() => {}); // the player sees the text and chooses where it goes
    else if (m.t === 'hint') { if (droid) ToastAndroid.show(String(m.text), ToastAndroid.SHORT); }
    else if (m.t === 'back' && !m.done) BackHandler.exitApp();
  }, []);

  const again = useCallback(() => setRound((n) => n + 1), []); // the phone ran out of memory: start the page again instead of closing the app

  return (
    <SafeAreaProvider style={s.night}>
      <StatusBar hidden />
      <SafeAreaView style={s.night} edges={['top', 'left', 'right', 'bottom']}>
        {trouble ? (
          <View style={s.middle}>
            <Text style={s.words}>The game could not be unpacked. Please check that the phone has some free space.</Text>
            <Pressable onPress={unpack} style={s.button}><Text style={s.words}>Try again</Text></Pressable>
          </View>
        ) : uri ? (
          <WebView
            key={round}
            ref={web}
            testID="game"
            style={s.night}
            source={{ uri }}
            originWhitelist={['*']}
            allowFileAccess
            allowingReadAccessToURL={uri}
            onShouldStartLoadWithRequest={(r) => !/^https?:/.test(r.url) || r.url.startsWith(uri)} // the game has no links
            onMessage={hear}
            onRenderProcessGone={again}
            onContentProcessDidTerminate={again}
            javaScriptEnabled
            domStorageEnabled
            mediaPlaybackRequiresUserAction={false}
            allowsInlineMediaPlayback
            textZoom={100}
            setSupportMultipleWindows={false}
            setBuiltInZoomControls={false}
            overScrollMode="never"
            bounces={false}
            scrollEnabled={droid}
            showsVerticalScrollIndicator={false}
            showsHorizontalScrollIndicator={false}
            contentInsetAdjustmentBehavior="never"
            automaticallyAdjustContentInsets={false}
            textInteractionEnabled={false}
            allowsLinkPreview={false}
            allowsBackForwardNavigationGestures={false}
            dataDetectorTypes="none"
            webviewDebuggingEnabled={__DEV__}
          />
        ) : null}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const s = StyleSheet.create({
  night: { flex: 1, backgroundColor: '#0b0910' },
  middle: { flex: 1, alignItems: 'center', justifyContent: 'center', padding: 32, gap: 20 },
  words: { color: '#f4ead7', fontSize: 17, textAlign: 'center' },
  button: { paddingVertical: 14, paddingHorizontal: 28, borderRadius: 8, backgroundColor: '#8f1d2a' },
});
