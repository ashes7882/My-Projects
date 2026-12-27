import AsyncStorage from '@react-native-async-storage/async-storage';
import { act, render, screen, waitFor } from '@testing-library/react-native';
import { BackHandler, Share, ToastAndroid } from 'react-native';

const mockInject = jest.fn();
let mockView = null;
jest.mock('@react-native-async-storage/async-storage', () => require('@react-native-async-storage/async-storage/jest/async-storage-mock'));
jest.mock('react-native-webview', () => {
  const React = require('react'), { View } = require('react-native');
  return { WebView: React.forwardRef((p, ref) => { mockView = p; React.useImperativeHandle(ref, () => ({ injectJavaScript: mockInject })); return React.createElement(View, { testID: p.testID }); }) };
});
jest.mock('react-native-safe-area-context', () => require('react-native-safe-area-context/jest/mock').default);
const mockDownload = jest.fn();
jest.mock('expo-asset', () => ({ Asset: { fromModule: () => ({ downloadAsync: () => mockDownload() }) } }));
jest.mock('expo-keep-awake', () => ({ useKeepAwake: () => {} }));
jest.mock('expo-navigation-bar', () => ({ setVisibilityAsync: jest.fn(() => Promise.resolve()) }));
jest.mock('expo-splash-screen', () => ({ preventAutoHideAsync: jest.fn(() => Promise.resolve()), hideAsync: jest.fn(() => Promise.resolve()) }));

const App = require('../App').default;
const FILE = 'file:///data/game.html', say = (m) => act(async () => { await mockView.onMessage({ nativeEvent: { data: JSON.stringify(m) } }); });
let back = null;

beforeEach(async () => {
  jest.clearAllMocks(); mockView = null; await AsyncStorage.clear(); mockDownload.mockResolvedValue({ localUri: FILE });
  jest.spyOn(BackHandler, 'addEventListener').mockImplementation((_, f) => { back = f; return { remove() {} }; });
  jest.spyOn(BackHandler, 'exitApp').mockImplementation(() => {});
});
const open = async () => { render(<App />); await waitFor(() => screen.getByTestId('game')); };

test('shows the packed game, and nothing from the internet', async () => {
  await open(); expect(mockView.source).toEqual({ uri: FILE });
  const may = (url) => mockView.onShouldStartLoadWithRequest({ url }); expect(may(FILE)).toBe(true); expect(may('https://example.com/')).toBe(false); expect(may('http://example.com/')).toBe(false);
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
  await open(); const before = mockView; mockInject.mockClear(); await act(async () => { before.onContentProcessDidTerminate(); }); await waitFor(() => screen.getByTestId('game')); await say({ t: 'hello' }); expect(mockInject).toHaveBeenCalled();
});

test('says so when the game cannot be unpacked, and can try again', async () => {
  mockDownload.mockRejectedValueOnce(new Error('full')); render(<App />); await waitFor(() => screen.getByText('Try again')); const { fireEvent } = require('@testing-library/react-native'); fireEvent.press(screen.getByText('Try again')); await waitFor(() => screen.getByTestId('game'));
});

test('ignores messages it does not understand', async () => { await open(); await act(async () => { await mockView.onMessage({ nativeEvent: { data: 'not json' } }); }); await say({ t: 'something' }); });
