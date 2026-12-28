import AsyncStorage from '@react-native-async-storage/async-storage';
import { act, render, screen, waitFor } from '@testing-library/react-native';
import { Alert, BackHandler, Share, ToastAndroid } from 'react-native';

const mockInject = jest.fn();
let mockView = null;
jest.mock('@react-native-async-storage/async-storage', () => require('@react-native-async-storage/async-storage/jest/async-storage-mock'));
jest.mock('react-native-webview', () => {
  const React = require('react'), { View } = require('react-native');
  return { WebView: React.forwardRef((p, ref) => { mockView = p; React.useImperativeHandle(ref, () => ({ injectJavaScript: mockInject })); return React.createElement(View, { testID: p.testID }); }) };
});
jest.mock('react-native-safe-area-context', () => require('react-native-safe-area-context/jest/mock').default);
const mockWrite = jest.fn();
jest.mock('expo-file-system', () => ({ Paths: { cache: 'cache' }, File: class { constructor(d, n) { this.uri = `file:///${d}/${n}`; this.exists = false; } create() {} delete() {} write(t) { mockWrite(t); } } }));
let mockPending = false;
const mockReload = jest.fn(() => Promise.resolve());
jest.mock('expo-updates', () => ({ isEnabled: true, useUpdates: () => ({ isUpdatePending: mockPending }), reloadAsync: () => mockReload() }));
jest.mock('expo-keep-awake', () => ({ useKeepAwake: () => {} }));
jest.mock('expo-navigation-bar', () => ({ setVisibilityAsync: jest.fn(() => Promise.resolve()) }));
jest.mock('../assets/game-text', () => ['<p>the ', 'game</p>'], { virtual: true });

const App = require('../App').default;
const HOME = 'https://daybreak.invalid/', TEXT = { html: '<p>the game</p>', baseUrl: HOME }, FILE = 'file:///cache/daybreak.html', say = (m) => act(async () => { await mockView.onMessage({ nativeEvent: { data: JSON.stringify(m) } }); });
let back = null;

beforeEach(async () => {
  jest.clearAllMocks(); mockView = null; await AsyncStorage.clear(); 
  jest.spyOn(BackHandler, 'addEventListener').mockImplementation((_, f) => { back = f; return { remove() {} }; });
  jest.spyOn(BackHandler, 'exitApp').mockImplementation(() => {});
});
const open = async () => { render(<App />); await waitFor(() => screen.getByTestId('game')); };

test('shows the packed game, and nothing from the internet', async () => {
  await open(); expect(mockView.source).toEqual(TEXT); expect(mockWrite).not.toHaveBeenCalled();
  const may = (url) => mockView.onShouldStartLoadWithRequest({ url }); expect(may(HOME)).toBe(true); expect(may('about:blank')).toBe(true); expect(may('https://example.com/')).toBe(false); expect(may('http://example.com/')).toBe(false);
});

test('hands the saved game over when the page asks', async () => {
  await AsyncStorage.setItem('game:daybreak.save', '{"v":2,"name":"</script>\u2028"}'); await AsyncStorage.setItem('somebody.else', 'x'); await open(); await say({ t: 'hello' });
  const js = mockInject.mock.calls[0][0]; let got; const window = { hello: true }, hello = (k, i) => { got = [k, i]; }; new Function('window', 'hello', js)(window, hello); // eslint-disable-line no-new-func
  expect(got[0]).toEqual({ 'daybreak.save': '{"v":2,"name":"</script>\u2028"}' }); expect(got[1].version).toBeTruthy();
});

test('keeps a second copy of the save', async () => {
  await open(); await say({ t: 'keep', k: 'daybreak.save', v: '{"v":2}' }); expect(await AsyncStorage.getItem('game:daybreak.save')).toBe('{"v":2}');
});

test('feedback opens the share menu', async () => {
  const s = jest.spyOn(Share, 'share').mockResolvedValue({}); await open(); await say({ t: 'share', text: 'hello' }); expect(s).toHaveBeenCalledWith({ message: 'hello' });
});

test('the back button asks the game first, and closes the app only from the title', async () => {
  await open(); expect(back()).toBe(true); expect(mockInject.mock.calls[0][0]).toContain('phoneBack'); await say({ t: 'back', done: true }); expect(BackHandler.exitApp).not.toHaveBeenCalled(); await say({ t: 'back', done: false }); expect(BackHandler.exitApp).toHaveBeenCalledTimes(1);
});

test('starts the page again when the phone runs out of memory', async () => {
  await open(); await say({ t: 'on' }); const before = mockView; mockInject.mockClear(); await act(async () => { (before.onRenderProcessGone || before.onContentProcessDidTerminate)(); }); await waitFor(() => screen.getByTestId('game')); await say({ t: 'hello' }); expect(mockInject).toHaveBeenCalled();
});

const { fireEvent } = require('@testing-library/react-native');

test('does not go round in circles when the page view keeps stopping', async () => {
  const stop = () => act(async () => { (mockView.onRenderProcessGone || mockView.onContentProcessDidTerminate)(); });
  await open(); await stop(); await waitFor(() => expect(mockView.source).toEqual({ uri: FILE })); await stop(); await waitFor(() => screen.getByText('The game did not open')); screen.getByText(/way 2: the page view stopped/);
});

test('covers the page until the game has started', async () => {
  await open(); screen.getByText('Opening the game'); await say({ t: 'hello' }); screen.getByTestId('cover'); await say({ t: 'on' }); expect(screen.queryByTestId('cover')).toBeNull();
});

test('hands the save over once the page has loaded, even if its question got lost', async () => {
  await AsyncStorage.setItem('game:daybreak.save', '1'); await open(); await act(async () => { mockView.onLoadEnd(); }); expect(mockInject.mock.calls[0][0]).toContain('"daybreak.save":"1"');
});

test('opens the file instead when the text does not work', async () => {
  await open(); await act(async () => { mockView.onError({ nativeEvent: { description: 'ACCESS_DENIED', code: -1 } }); });
  await waitFor(() => expect(mockView.source).toEqual({ uri: FILE })); screen.getByText('Opening the game another way');
  expect(mockWrite).toHaveBeenCalledWith('<p>the game</p>');
  const may = (url) => mockView.onShouldStartLoadWithRequest({ url }); expect(may(FILE)).toBe(true); expect(may('https://example.com/')).toBe(false);
  await say({ t: 'on' }); expect(screen.queryByTestId('cover')).toBeNull();
});

test('never waits forever: a silent page is tried the other way, then the reasons are shown', async () => {
  jest.useFakeTimers({ doNotFake: ['setImmediate', 'clearImmediate', 'nextTick', 'queueMicrotask'] });
  try {
    render(<App />); await act(async () => { await jest.advanceTimersByTimeAsync(100); }); expect(mockView.source).toEqual(TEXT);
    await say({ t: 'oops', text: 'bad thing line 3' });
    await act(async () => { await jest.advanceTimersByTimeAsync(21000); }); expect(mockView.source).toEqual({ uri: FILE });
    await act(async () => { await jest.advanceTimersByTimeAsync(21000); });
    screen.getByText('The game did not open'); const why = screen.getByText(/way 1/).props.children; expect(why).toContain('bad thing line 3'); expect(why).toContain('way 2: the page did not answer (not loaded)');
  } finally { jest.useRealTimers(); }
});

test('a game that has started is left alone', async () => {
  jest.useFakeTimers({ doNotFake: ['setImmediate', 'clearImmediate', 'nextTick', 'queueMicrotask'] });
  try {
    render(<App />); await act(async () => { await jest.advanceTimersByTimeAsync(100); }); await say({ t: 'on' });
    await act(async () => { await jest.advanceTimersByTimeAsync(120000); }); expect(mockView.source).toEqual(TEXT); expect(screen.queryByTestId('cover')).toBeNull();
  } finally { jest.useRealTimers(); }
});

test('says so when neither way works, and can try again', async () => {
  mockWrite.mockImplementationOnce(() => { throw new Error('no room left'); }); await open(); await act(async () => { mockView.onError({ nativeEvent: { description: 'broken', code: -2 } }); }); await waitFor(() => screen.getByText('Try again'));
  screen.getByText(/broken/); screen.getByText(/no room left/); fireEvent.press(screen.getByText('Try again')); await waitFor(() => screen.getByTestId('game')); expect(mockView.source).toEqual(TEXT);
});

test('ignores messages it does not understand', async () => { await open(); await act(async () => { await mockView.onMessage({ nativeEvent: { data: 'not json' } }); }); await say({ t: 'something' }); });

// A word where Android wants a list once stopped the whole app in Expo Go, before it could show anything.
test('every setting of the page view has the kind the phone expects', async () => {
  const spec = require('fs').readFileSync(require.resolve('react-native-webview/package.json').replace('package.json', 'src/RNCWebViewNativeComponent.ts'), 'utf8').split('export interface NativeProps')[1];
  const kind = (k) => { const m = spec.match(new RegExp(`\\n  ${k}\\??: ([\\s\\S]*?);\\n`)); if (!m) return null; const v = m[1].replace(/\s+/g, ' '); return /EventHandler/.test(v) ? 'function' : /Array<|\[\]/.test(v) ? 'list' : /boolean/.test(v) ? 'boolean' : /Int32|Double/.test(v) ? 'number' : /Readonly</.test(v) ? 'object' : 'string'; };
  expect(kind('dataDetectorTypes')).toBe('list'); expect(kind('textZoom')).toBe('number'); expect(kind('overScrollMode')).toBe('string');
  await open(); let seen = 0;
  for (const [k, v] of Object.entries(mockView)) { const want = kind(k); if (!want || v === undefined) continue; seen++; expect(`${k}: ${Array.isArray(v) ? 'list' : typeof v}`).toBe(`${k}: ${want}`); }
  expect(seen).toBeGreaterThan(8); expect('dataDetectorTypes' in mockView).toBe(require('react-native').Platform.OS === 'ios');
});

test('offers a new version once, and restarts only when told to', async () => {
  const ask = jest.spyOn(Alert, 'alert').mockImplementation(() => {}); await open(); expect(ask).not.toHaveBeenCalled();
  mockPending = true; await act(async () => { screen.rerender(<App />); }); await act(async () => { screen.rerender(<App />); }); expect(ask).toHaveBeenCalledTimes(1); expect(mockReload).not.toHaveBeenCalled();
  const [later, restart] = ask.mock.calls[0][2]; expect(later.onPress).toBeUndefined(); restart.onPress(); expect(mockReload).toHaveBeenCalledTimes(1); mockPending = false;
});
