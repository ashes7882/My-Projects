import AsyncStorage from '@react-native-async-storage/async-storage';
import Constants from 'expo-constants';
import * as Device from 'expo-device';
import { File, Paths } from 'expo-file-system';
import { useKeepAwake } from 'expo-keep-awake';
import * as NavigationBar from 'expo-navigation-bar';
import { StatusBar } from 'expo-status-bar';
import * as Updates from 'expo-updates';
import { useCallback, useEffect, useRef, useState } from 'react';
import { ActivityIndicator, Alert, BackHandler, Platform, Pressable, Share, StyleSheet, Text, ToastAndroid, View } from 'react-native';
import { SafeAreaProvider, SafeAreaView } from 'react-native-safe-area-context';
import { WebView } from 'react-native-webview';

import game from './assets/game-text';

const SHELF = 'game:'; // where the second copy of the save lives
const droid = Platform.OS === 'android';
const PATIENCE = 20000; // how long one way of opening the game may take before the next is tried
const info = {
  about: `${Device.manufacturer ?? ''} ${Device.modelName ?? 'phone'}, ${Device.osName ?? Platform.OS} ${Device.osVersion ?? ''}`.trim(),
  version: `${Constants.expoConfig?.version ?? '?'}${Constants.expoConfig?.extra?.test || Constants.executionEnvironment === 'storeClient' ? ' test' : ''}`,
};

// Text for a script inside the page: also safe where a line may not contain these two characters.
const forPage = (v) => JSON.stringify(v).replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029');

async function savedGame() {
  const keys = (await AsyncStorage.getAllKeys()).filter((k) => k.startsWith(SHELF));
  return Object.fromEntries((await AsyncStorage.multiGet(keys)).filter(([, v]) => v !== null).map(([k, v]) => [k.slice(SHELF.length), v]));
}

// The packed game is a small page and many pieces. The page is opened first, and then asks for the pieces, a handful at a time. The whole game is never one text: thirty megabytes, copied several times on their way into the page view, once took more memory than a phone gives an app.
// Two ways to open the page. As text it needs no permission at all, under an address that can never exist on the internet. The spare writes it to a file of the app's own and opens that.
const HOME = 'https://daybreak.invalid/', HANDFUL = 6;
const WAYS = [
  async () => ({ source: { html: game.page, baseUrl: HOME }, mine: (url) => !/^https?:/.test(url) || url.startsWith(HOME) }),
  async () => {
    const file = new File(Paths.cache, 'daybreak.html');
    if (file.exists) file.delete();
    file.create();
    file.write(game.page);
    return { source: { uri: file.uri }, mine: (url) => !/^https?:/.test(url) };
  },
];

// Settings of the page view that only one kind of phone knows. Kept apart on purpose: a setting of the wrong kind (a word where Android wants a list) stops the whole app before it shows anything.
const forAndroid = { allowFileAccess: true, textZoom: 100, setSupportMultipleWindows: false, setBuiltInZoomControls: false, overScrollMode: 'never' };
const forApple = { allowsInlineMediaPlayback: true, bounces: false, scrollEnabled: false, contentInsetAdjustmentBehavior: 'never', automaticallyAdjustContentInsets: false, textInteractionEnabled: false, allowsLinkPreview: false, allowsBackForwardNavigationGestures: false, dataDetectorTypes: ['none'] };

// Installed apps fetch new versions by themselves. This only asks when to switch over. Expo Go does its own updating.
const inExpoGo = Constants.executionEnvironment === 'storeClient';
export function NewVersion() {
  const { isUpdatePending } = Updates.useUpdates(), asked = useRef(false);
  useEffect(() => {
    if (!isUpdatePending || asked.current) return;
    asked.current = true;
    Alert.alert('A new version is ready', 'Restart the game to see what is new? Your progress is saved.', [{ text: 'Later', style: 'cancel' }, { text: 'Restart', onPress: () => { Updates.reloadAsync().catch(() => {}); } }]);
  }, [isUpdatePending]);
  return null;
}

export default function App() {
  const web = useRef(null);
  const [page, setPage] = useState(null);
  const [way, setWay] = useState(0);
  const [round, setRound] = useState(0); // a new number starts the page again
  const [playing, setPlaying] = useState(false);
  const [fed, setFed] = useState(0); // how many pieces the page has
  const [trouble, setTrouble] = useState(null);
  const notes = useRef([]);
  const loaded = useRef('not loaded');
  useKeepAwake();
  const note = useCallback((t) => { notes.current = [...notes.current, t].slice(-5); }, []);

  // Unpack the page and show it, one way after the other, until the game answers.
  const next = useCallback((why) => {
    note(`way ${way + 1}: ${why}`);
    if (way + 1 < WAYS.length) { setPage(null); setFed(0); setWay(way + 1); } else setTrouble(notes.current.join('\n'));
  }, [way, note]);
  useEffect(() => {
    let off = false;
    (async () => {
      try {
        const p = await WAYS[way]();
        if (!off) setPage(p);
      } catch (e) { if (!off) next(String(e?.message ?? e)); }
    })();
    return () => { off = true; };
  }, [way, round, next]);
  useEffect(() => {
    if (playing || trouble) return undefined;
    const t = setTimeout(() => next(page ? `the page did not answer (${loaded.current})` : 'unpacking took too long'), PATIENCE + (page ? 0 : 20000));
    return () => clearTimeout(t);
  }, [playing, trouble, page, next, fed]); // every handful of pieces starts the clock again
  const retry = useCallback(() => { notes.current = []; setTrouble(null); setPage(null); setFed(0); setWay(0); setRound((n) => n + 1); }, []);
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

  // Hands the saved game to the page, when it asks and also as soon as it has loaded, in case its question got lost.
  const answer = useCallback(async () => {
    const kept = await savedGame().catch(() => ({}));
    web.current?.injectJavaScript(`window.hello && hello(${forPage(kept)}, ${forPage(info)}); true;`);
  }, []);

  const feed = useCallback((from, have) => {
    for (let i = Math.max(0, from); i < Math.min(from + HANDFUL, game.pieces.length); i++) web.current?.injectJavaScript(`window.take && take(${i}, (p) => ${game.pieces[i]}); true;`);
    setFed(have);
  }, []);

  const hear = useCallback(async (e) => {
    let m;
    try { m = JSON.parse(e.nativeEvent.data); } catch { return; }
    if (m.t === 'more') feed(Number(m.from) || 0, Number(m.have) || 0);
    else if (m.t === 'hello') await answer();
    else if (m.t === 'on') setPlaying(true);
    else if (m.t === 'keep') AsyncStorage.setItem(SHELF + m.k, String(m.v)).catch(() => {});
    else if (m.t === 'share') Share.share({ message: String(m.text) }).catch(() => {}); // the player sees the text and chooses where it goes
    else if (m.t === 'hint') { if (droid) ToastAndroid.show(String(m.text), ToastAndroid.SHORT); }
    else if (m.t === 'back' && !m.done) BackHandler.exitApp();
    else if (m.t === 'oops') note(String(m.text).slice(0, 200));
  }, [note, answer, feed]);

  // The phone took the page away. In the middle of a game it is out of memory: start the page again instead of closing the app. Before the game has started, try the other way, so this can never go round in circles.
  const again = useCallback(() => { if (playing) { setPlaying(false); setFed(0); setRound((n) => n + 1); } else next('the page view stopped'); }, [playing, next]);

  return (
    <SafeAreaProvider style={s.night}>
      <StatusBar hidden />
      {!inExpoGo && Updates.isEnabled ? <NewVersion /> : null}
      <SafeAreaView style={s.night} edges={['top', 'left', 'right', 'bottom']}>
        {page && !trouble ? (
          <WebView
            key={`${way}-${round}`}
            ref={web}
            testID="game"
            style={s.night}
            source={page.source}
            originWhitelist={['*']}
            onShouldStartLoadWithRequest={(r) => page.mine(r.url)} // the game has no links
            onMessage={hear}
            onLoadProgress={(e) => { loaded.current = `${Math.round(e.nativeEvent.progress * 100)}%`; }}
            onLoadEnd={() => { loaded.current = 'loaded'; answer(); }}
            onError={(e) => next(`${e.nativeEvent.description} (${e.nativeEvent.code})`)}
            renderError={() => <View style={s.night} />}
            javaScriptEnabled
            domStorageEnabled
            mediaPlaybackRequiresUserAction={false}
            showsVerticalScrollIndicator={false}
            showsHorizontalScrollIndicator={false}
            webviewDebuggingEnabled={__DEV__}
            {...(droid ? forAndroid : forApple)}
            {...(droid ? { onRenderProcessGone: again } : { onContentProcessDidTerminate: again, allowingReadAccessToURL: page.source.uri })}
          />
        ) : null}
        {playing ? null : (
          <View style={s.cover} testID="cover">
            {trouble ? (
              <>
                <Text style={s.title}>The game did not open</Text>
                <Text style={s.words}>Please send a picture of this page to the maker of the game.</Text>
                <Text style={s.small} selectable>{`${trouble}\n${info.about}, ${Constants.executionEnvironment ?? ''}, version ${info.version}`}</Text>
                <Pressable onPress={retry} style={s.button}><Text style={s.words}>Try again</Text></Pressable>
              </>
            ) : (
              <>
                <Text style={s.title}>Daybreak Thieves</Text>
                <ActivityIndicator color="#e6bd6c" size="large" />
                <Text style={s.small}>{`${way ? 'Opening the game another way' : 'Opening the game'}${fed ? ` ${Math.round((100 * fed) / game.pieces.length)}%` : ''}`}</Text>
              </>
            )}
          </View>
        )}
      </SafeAreaView>
    </SafeAreaProvider>
  );
}

const s = StyleSheet.create({
  night: { flex: 1, backgroundColor: '#0b0910' },
  cover: { ...StyleSheet.absoluteFillObject, alignItems: 'center', justifyContent: 'center', padding: 32, gap: 20, backgroundColor: '#0b0910' },
  title: { color: '#e6bd6c', fontSize: 26, textAlign: 'center' },
  small: { color: '#b3a797', fontSize: 14, textAlign: 'center' },
  words: { color: '#f4ead7', fontSize: 17, textAlign: 'center' },
  button: { paddingVertical: 14, paddingHorizontal: 28, borderRadius: 8, backgroundColor: '#8f1d2a' },
});
