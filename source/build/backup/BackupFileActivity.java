package com.t30.rideplanner;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;
import android.widget.Toast;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;

/** Opens Android's own file screens, so no storage permission is needed. */
public final class BackupFileActivity extends Activity {
    static final String MODE = "mode", NAME = "name", PICK = "pick", SAVE = "save";
    private static final int PICK_CODE = 51, SAVE_CODE = 52;
    private String outgoing;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        if (state != null) { outgoing = state.getString(SAVE); return; }
        try {
            if (SAVE.equals(getIntent().getStringExtra(MODE))) {
                outgoing = BackupBridge.takeOutgoing();
                if (outgoing == null) { finish(); return; }
                String name = getIntent().getStringExtra(NAME);
                startActivityForResult(new Intent(Intent.ACTION_CREATE_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("application/json").putExtra(Intent.EXTRA_TITLE, name == null ? "ride-planner-backup.json" : name), SAVE_CODE);
            } else {
                // Some file managers label .json files as plain text or unknown data.
                startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), PICK_CODE);
            }
        } catch (RuntimeException e) { done("No file app is available on this phone."); }
    }

    @Override protected void onSaveInstanceState(Bundle state) {
        super.onSaveInstanceState(state);
        // Saved state has a small size limit. A larger backup is simply exported again.
        if (outgoing != null && outgoing.length() < 100000) state.putString(SAVE, outgoing);
    }

    @Override protected void onActivityResult(int request, int result, Intent data) {
        Uri uri = result == RESULT_OK && data != null ? data.getData() : null;
        if (uri == null) { finish(); return; }
        try {
            if (request == PICK_CODE) {
                BackupBridge.deliver(BackupBridge.read(this, uri));
                finish();
                return;
            }
            if (outgoing == null) { done("Backup was not saved. Please export again."); return; }
            try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
                if (out == null) throw new IOException("unwritable");
                out.write(outgoing.getBytes(StandardCharsets.UTF_8));
            }
            done("Backup saved.");
        } catch (IOException | RuntimeException e) {
            done(request == PICK_CODE ? "Could not read that file." : "Backup was not saved. Try another folder.");
        }
    }

    private void done(String message) {
        Toast.makeText(this, message, Toast.LENGTH_LONG).show();
        finish();
    }
}
