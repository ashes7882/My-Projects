package com.daybreakthieves.game;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageInfo;
import android.graphics.Insets;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.view.Gravity;
import android.view.View;
import android.view.Window;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.window.OnBackInvokedDispatcher;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** The phone around the game: shows the web files that are packed inside the app, and never goes online. */
public class MainActivity extends Activity {
    // An address that Google keeps free for exactly this use. Nothing is ever fetched from it: every request is answered from the app's own files.
    static final String HOST = "appassets.androidplatform.net";
    static final String HOME = "https://" + HOST + "/index.html";
    static final String SPARE = "file:///android_asset/www/index.html";
    static final int OLDEST = 111; // the first web view that knows everything the page is drawn with

    WebView web;
    FrameLayout root;
    private boolean onSpare;

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        Window w = getWindow();
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (Build.VERSION.SDK_INT >= 28) {
            WindowManager.LayoutParams p = w.getAttributes();
            p.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            w.setAttributes(p);
        }
        root = new FrameLayout(this);
        root.setBackgroundColor(getColor(R.color.night));
        root.setOnApplyWindowInsetsListener((v, in) -> { clearOfTheEdges(v, in); return in; });
        setContentView(root);
        wholeScreen();
        if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(OnBackInvokedDispatcher.PRIORITY_DEFAULT, this::back);

        int have = webViewVersion();
        if (have > 0 && have < OLDEST) askForUpdate(); else openGame();
    }

    private void openGame() {
        onSpare = false;
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.night));
        web.setOverScrollMode(View.OVER_SCROLL_NEVER);
        web.setVerticalScrollBarEnabled(false);
        web.setHorizontalScrollBarEnabled(false);
        web.setLongClickable(false);
        web.setOnLongClickListener(v -> true); // no text selection, no buzz
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true); // where the game keeps its save
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setTextZoom(100); // the pages are laid out for one text size
        s.setSupportZoom(false);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        web.addJavascriptInterface(new Phone(), "Phone");
        web.setWebViewClient(new Files());
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        web.loadUrl(HOME);
    }

    // ---------- the screen ----------

    @SuppressWarnings("deprecation")
    private void wholeScreen() {
        Window w = getWindow();
        if (Build.VERSION.SDK_INT >= 30) {
            w.setDecorFitsSystemWindows(false);
            WindowInsetsController c = w.getInsetsController();
            if (c != null) {
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        } else {
            w.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
    }

    /** Keeps the game out from under a camera hole or a bar that is showing. */
    private void clearOfTheEdges(View v, WindowInsets in) {
        if (Build.VERSION.SDK_INT >= 30) {
            Insets i = in.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
            v.setPadding(i.left, i.top, i.right, i.bottom);
        } else if (Build.VERSION.SDK_INT >= 28 && in.getDisplayCutout() != null) {
            v.setPadding(in.getDisplayCutout().getSafeInsetLeft(), in.getDisplayCutout().getSafeInsetTop(), in.getDisplayCutout().getSafeInsetRight(), in.getDisplayCutout().getSafeInsetBottom());
        } else {
            v.setPadding(0, 0, 0, 0);
        }
    }

    @Override
    public void onWindowFocusChanged(boolean has) {
        super.onWindowFocusChanged(has);
        if (has) wholeScreen();
    }

    // ---------- going away and coming back ----------

    @Override
    protected void onPause() {
        super.onPause();
        if (web != null) { web.onPause(); web.pauseTimers(); }
    }

    @Override
    protected void onResume() {
        super.onResume();
        if (web != null) { web.resumeTimers(); web.onResume(); }
    }

    @Override
    protected void onDestroy() {
        if (web != null) { root.removeView(web); web.destroy(); web = null; }
        super.onDestroy();
    }

    /** The back button: the game steps back by itself, and only from its title screen does the app close. */
    void back() {
        if (web == null) { moveTaskToBack(true); return; }
        web.evaluateJavascript("!!(window.phoneBack&&phoneBack())", r -> { if (!"true".equals(r)) moveTaskToBack(true); });
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onBackPressed() { back(); }

    // ---------- the game's files ----------

    class Files extends WebViewClient {
        @Override
        public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest q) {
            Uri u = q.getUrl();
            if ("file".equals(u.getScheme()) || "data".equals(u.getScheme()) || "blob".equals(u.getScheme())) return null;
            return HOST.equals(u.getHost()) ? file(u.getPath()) : nothing(403, "Forbidden");
        }

        @Override
        public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest q) { return true; } // the game has no links

        @Override
        public void onReceivedError(WebView v, WebResourceRequest q, WebResourceError e) {
            if (q.isForMainFrame() && !onSpare) { onSpare = true; v.loadUrl(SPARE); } // the plain way in, should the usual one ever fail
        }

        @Override
        public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) { // the phone ran out of memory: start the page again instead of closing the app
            root.removeAllViews();
            v.destroy();
            web = null;
            openGame();
            return true;
        }
    }

    WebResourceResponse file(String path) {
        String p = path == null || path.isEmpty() || path.equals("/") ? "/index.html" : path;
        if (p.contains("..")) return nothing(404, "Not Found");
        try {
            InputStream in = getAssets().open("www" + p);
            String type = typeOf(p);
            Map<String, String> h = new HashMap<>();
            h.put("Cache-Control", "no-store");
            return new WebResourceResponse(type, type.startsWith("text/") ? "utf-8" : null, 200, "OK", h, in);
        } catch (IOException e) {
            return nothing(404, "Not Found");
        }
    }

    static WebResourceResponse nothing(int code, String why) {
        return new WebResourceResponse("text/plain", "utf-8", code, why, new HashMap<>(), new ByteArrayInputStream(new byte[0]));
    }

    static String typeOf(String p) {
        switch (p.substring(p.lastIndexOf('.') + 1).toLowerCase(Locale.ROOT)) {
            case "html": return "text/html";
            case "js": return "text/javascript";
            case "css": return "text/css";
            case "webp": return "image/webp";
            case "png": return "image/png";
            case "svg": return "image/svg+xml";
            case "woff2": return "font/woff2";
            case "json": return "application/json";
            default: return "application/octet-stream";
        }
    }

    // ---------- what the game may ask the phone ----------

    class Phone {
        private SharedPreferences box() { return getSharedPreferences("game", Context.MODE_PRIVATE); }

        /** A second copy of the save, written straight to the phone. */
        @JavascriptInterface
        public void keep(String k, String v) { if (v == null) box().edit().remove(k).apply(); else box().edit().putString(k, v).apply(); }

        @JavascriptInterface
        public String kept(String k) { return box().getString(k, null); }

        @JavascriptInterface
        public String about() { return Build.MANUFACTURER + " " + Build.MODEL + ", Android " + Build.VERSION.RELEASE + ", web view " + webViewVersion(); }

        @JavascriptInterface
        public String version() { return versionName(); }

        /** Opens the phone's own share menu, so the player chooses where the text goes and sees it before it is sent. */
        @JavascriptInterface
        public void share(String text) {
            runOnUiThread(() -> startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, text), getString(R.string.send_with))));
        }

        @JavascriptInterface
        public void hint(String text) { runOnUiThread(() -> Toast.makeText(MainActivity.this, text, Toast.LENGTH_SHORT).show()); }
    }

    String versionName() {
        try { return getPackageManager().getPackageInfo(getPackageName(), 0).versionName; } catch (Exception e) { return "?"; }
    }

    static int webViewVersion() {
        try {
            PackageInfo p = WebView.getCurrentWebViewPackage();
            return p == null || p.versionName == null ? 0 : Integer.parseInt(p.versionName.split("\\.")[0]);
        } catch (RuntimeException e) { return 0; }
    }

    // ---------- a phone whose web view is too old ----------

    void askForUpdate() {
        LinearLayout box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setGravity(Gravity.CENTER);
        int pad = (int) (32 * getResources().getDisplayMetrics().density);
        box.setPadding(pad, pad, pad, pad);
        TextView t = new TextView(this), m = new TextView(this);
        t.setText(R.string.old_title); t.setTextSize(24); t.setTextColor(0xFFE6BD6C); t.setGravity(Gravity.CENTER);
        m.setText(R.string.old_text); m.setTextSize(17); m.setTextColor(0xFFF4EAD7); m.setGravity(Gravity.CENTER); m.setPadding(0, pad / 2, 0, pad);
        Button b = new Button(this);
        b.setText(R.string.old_button);
        b.setOnClickListener(v -> { try { startActivity(new Intent(Intent.ACTION_VIEW, Uri.parse("market://details?id=com.google.android.webview"))); } catch (RuntimeException e) { finish(); } });
        box.addView(t); box.addView(m); box.addView(b);
        root.addView(box, new FrameLayout.LayoutParams(-1, -1));
    }
}
