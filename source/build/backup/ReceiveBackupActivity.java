package com.t30.rideplanner;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.widget.Toast;
import java.io.IOException;

/** Share-sheet target: receives a backup from the older app and opens Ride Planner to review it. */
public final class ReceiveBackupActivity extends Activity {
    private static final String MARKER = "ride-planner-export";

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        String text = null;
        try {
            Intent intent = getIntent();
            text = intent.getStringExtra(Intent.EXTRA_TEXT);
            Uri file = intent.getParcelableExtra(Intent.EXTRA_STREAM);
            // Only files another app shares on purpose, never paths into this app's own storage.
            if (text == null && file != null && "content".equals(file.getScheme())) text = BackupBridge.read(this, file);
        } catch (IOException | RuntimeException ignored) { }
        if (text == null || text.length() > BackupBridge.MAX_BYTES || !text.contains(MARKER)) {
            Toast.makeText(this, "That is not a Ride Planner backup.", Toast.LENGTH_LONG).show();
        } else {
            BackupBridge.deliver(text);
            Intent open = getPackageManager().getLaunchIntentForPackage(getPackageName());
            if (open != null) startActivity(open.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK));
        }
        finish();
    }
}
