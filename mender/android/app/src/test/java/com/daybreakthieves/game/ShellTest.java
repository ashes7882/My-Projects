package com.daybreakthieves.game;

import static org.junit.Assert.assertEquals;
import static org.junit.Assert.assertFalse;
import static org.junit.Assert.assertNotNull;
import static org.junit.Assert.assertNull;
import static org.junit.Assert.assertTrue;

import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Looper;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;

import org.junit.Test;
import org.junit.runner.RunWith;
import org.robolectric.Robolectric;
import org.robolectric.RobolectricTestRunner;
import org.robolectric.RuntimeEnvironment;
import org.robolectric.Shadows;
import org.robolectric.android.controller.ActivityController;
import org.robolectric.annotation.Config;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Runs the app's shell in a simulated Android, on the oldest version it supports, two in between and the newest. */
@RunWith(RobolectricTestRunner.class)
@Config(sdk = {26, 29, 33, 36})
public class ShellTest {
    static WebResourceRequest ask(String url, boolean main) {
        return new WebResourceRequest() {
            public Uri getUrl() { return Uri.parse(url); }
            public boolean isForMainFrame() { return main; }
            public boolean isRedirect() { return false; }
            public boolean hasGesture() { return false; }
            public String getMethod() { return "GET"; }
            public Map<String, String> getRequestHeaders() { return Collections.emptyMap(); }
        };
    }

    static byte[] read(InputStream in) throws Exception {
        ByteArrayOutputStream out = new ByteArrayOutputStream(); byte[] b = new byte[8192]; for (int n; (n = in.read(b)) > 0; ) out.write(b, 0, n); return out.toByteArray();
    }

    @Test
    public void opensRestsAndComesBack() {
        ActivityController<MainActivity> c = Robolectric.buildActivity(MainActivity.class).setup();
        MainActivity a = c.get();
        assertNotNull(a.web);
        assertEquals(MainActivity.HOME, Shadows.shadowOf(a.web).getLastLoadedUrl());
        assertTrue(a.web.getSettings().getJavaScriptEnabled());
        assertTrue(a.web.getSettings().getDomStorageEnabled());
        assertFalse(a.web.getSettings().getAllowFileAccess());
        c.pause().stop().start().resume();
        a.back();
        Shadows.shadowOf(Looper.getMainLooper()).idle();
        c.pause().stop().destroy();
        assertNull(a.web);
    }

    @Test
    public void everyFileThePageNamesIsInTheApp() throws Exception {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        WebResourceResponse r = a.new Files().shouldInterceptRequest(a.web, ask(MainActivity.HOME, true));
        assertEquals(200, r.getStatusCode());
        assertEquals("text/html", r.getMimeType());
        String page = new String(read(r.getData()), "UTF-8");
        assertTrue(page.contains("js/phone-start.js") && page.contains("js/phone.js"));
        List<String> names = new ArrayList<>();
        Matcher m = Pattern.compile("(?:src|href)=\"([^\"]+)\"").matcher(page);
        while (m.find()) names.add(m.group(1));
        assertTrue(names.size() > 20);
        for (String n : new String[]{"room/morning", "room/citynight", "room/cityday", "room/gallery2", "who/lamp2", "who/pruett", "nim3/whole"}) names.add("art3d/" + n + ".webp");
        for (String n : names) {
            WebResourceResponse f = a.new Files().shouldInterceptRequest(a.web, ask("https://" + MainActivity.HOST + "/" + n, false));
            assertEquals(n, 200, f.getStatusCode());
            assertTrue(n, read(f.getData()).length > 40);
            assertFalse(n, f.getMimeType().equals("application/octet-stream"));
        }
    }

    @Test
    public void nothingElseGetsThrough() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        MainActivity.Files f = a.new Files();
        assertEquals(403, f.shouldInterceptRequest(a.web, ask("https://example.com/x.js", false)).getStatusCode());
        assertEquals(404, f.shouldInterceptRequest(a.web, ask("https://" + MainActivity.HOST + "/no/such.webp", false)).getStatusCode());
        assertEquals(404, a.file("/../AndroidManifest.xml").getStatusCode());
        assertTrue(f.shouldOverrideUrlLoading(a.web, ask("https://example.com/", true)));
    }

    @Test
    public void hasASpareWayIn() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        a.new Files().onReceivedError(a.web, ask(MainActivity.HOME, true), (WebResourceError) null);
        assertEquals(MainActivity.SPARE, Shadows.shadowOf(a.web).getLastLoadedUrl());
    }

    @Test
    public void startsThePageAgainWhenThePhoneRunsOutOfMemory() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        WebView old = a.web;
        assertTrue(a.new Files().onRenderProcessGone(old, null));
        assertTrue(a.web != null && a.web != old);
        assertEquals(MainActivity.HOME, Shadows.shadowOf(a.web).getLastLoadedUrl());
    }

    @Test
    public void keepsASecondCopyOfTheSave() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        a.new Phone().keep("daybreak.save", "{\"v\":2}");
        MainActivity b = Robolectric.buildActivity(MainActivity.class).setup().get();
        assertEquals("{\"v\":2}", b.new Phone().kept("daybreak.save"));
        assertNull(b.new Phone().kept("something.else"));
    }

    @Test
    public void feedbackOpensTheShareMenuAndSendsNothingByItself() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        a.new Phone().share("hello");
        Shadows.shadowOf(Looper.getMainLooper()).idle();
        Intent i = Shadows.shadowOf(a).getNextStartedActivity();
        assertEquals(Intent.ACTION_CHOOSER, i.getAction());
        Intent inner = i.getParcelableExtra(Intent.EXTRA_INTENT);
        assertEquals("hello", inner.getStringExtra(Intent.EXTRA_TEXT));
        assertNull(Shadows.shadowOf(a).getNextStartedActivity());
    }

    @Test
    public void asksForNoPermissions() throws Exception {
        Context c = RuntimeEnvironment.getApplication();
        PackageInfo p = c.getPackageManager().getPackageInfo(c.getPackageName(), PackageManager.GET_PERMISSIONS);
        assertTrue(p.requestedPermissions == null || p.requestedPermissions.length == 0);
    }

    @Test
    public void explainsAnOldWebView() {
        MainActivity a = Robolectric.buildActivity(MainActivity.class).setup().get();
        a.root.removeAllViews();
        a.askForUpdate();
        assertEquals(1, a.root.getChildCount());
    }
}
