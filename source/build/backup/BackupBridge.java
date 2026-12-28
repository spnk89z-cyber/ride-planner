package com.t30.rideplanner;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.net.Uri;
import android.webkit.JavascriptInterface;
import android.webkit.WebView;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.lang.ref.WeakReference;

/**
 * Hands ride backups between Android (share sheet, file picker) and the web app.
 * It carries text only. The web app validates it and asks the rider before restoring.
 */
public final class BackupBridge {
    static final int MAX_BYTES = 5 * 1024 * 1024;
    private static WeakReference<Activity> owner = new WeakReference<>(null);
    private static WeakReference<WebView> page = new WeakReference<>(null);
    private static String incoming, outgoing;
    private final Activity activity;

    private BackupBridge(Activity activity) { this.activity = activity; }

    /** Called by MainActivity.onCreate before the page loads. */
    public static void attach(Activity activity, WebView web) {
        owner = new WeakReference<>(activity);
        page = new WeakReference<>(web);
        web.addJavascriptInterface(new BackupBridge(activity), "T30Backup");
    }

    /** The backup waiting to be reviewed, or an empty string. Each backup is returned once. */
    @JavascriptInterface public String takeIncoming() {
        synchronized (BackupBridge.class) {
            String text = incoming;
            incoming = null;
            return text == null ? "" : text;
        }
    }

    @JavascriptInterface public void pick() { open(BackupFileActivity.PICK, null); }

    @JavascriptInterface public void save(String text, String name) {
        synchronized (BackupBridge.class) { outgoing = text; }
        open(BackupFileActivity.SAVE, name);
    }

    private void open(String mode, String name) {
        activity.runOnUiThread(() -> activity.startActivity(new Intent(activity, BackupFileActivity.class)
            .putExtra(BackupFileActivity.MODE, mode).putExtra(BackupFileActivity.NAME, name)));
    }

    static synchronized String takeOutgoing() {
        String text = outgoing;
        outgoing = null;
        return text;
    }

    /** UI thread only. A page that has not finished loading asks for the backup itself. */
    static void deliver(String text) {
        synchronized (BackupBridge.class) { incoming = text; }
        Activity main = owner.get();
        WebView web = page.get();
        if (main != null && web != null && !main.isDestroyed() && !main.isFinishing())
            web.evaluateJavascript("window.rpIncoming&&rpIncoming()", null);
    }

    static String read(Context context, Uri uri) throws IOException {
        try (InputStream in = context.getContentResolver().openInputStream(uri)) {
            if (in == null) throw new IOException("unreadable");
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[16384];
            for (int n; (n = in.read(buffer)) > 0; ) {
                if (out.size() + n > MAX_BYTES) throw new IOException("too large");
                out.write(buffer, 0, n);
            }
            return out.toString("UTF-8");
        }
    }
}
