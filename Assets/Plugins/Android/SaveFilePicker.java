package com.lemrov.files;

import android.app.Activity;
import android.app.Fragment;
import android.content.Intent;
import android.net.Uri;
import android.os.Bundle;

import com.unity3d.player.UnityPlayer;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;

/**
 * Android's own "save to" and "open" screens (Downloads, Drive, ...) for save files, called by SaveFiles.cs. An
 * invisible fragment asks for the screen and gets its answer, so no manifest entry or permission is needed.
 * Answers go to GameRunner.OnFilePicker: "ok", "cancel" or "error: why".
 */
public class SaveFilePicker extends Fragment {
    private static final int SAVE = 7301, OPEN = 7302;
    /** Far more than any save: a wrong pick (a video) is refused instead of filling the phone. */
    private static final long MAX_BYTES = 32L * 1024 * 1024;

    /** Asks where to save a copy of the file at path, suggesting name. */
    public static void save(Activity activity, String path, String name) { start(activity, SAVE, path, name); }

    /** Asks for a file and copies it to path. */
    public static void open(Activity activity, String path) { start(activity, OPEN, path, ""); }

    private static void start(final Activity activity, final int mode, final String path, final String name) {
        activity.runOnUiThread(new Runnable() {
            @Override public void run() {
                try {
                    SaveFilePicker f = new SaveFilePicker();
                    Bundle args = new Bundle();
                    args.putInt("mode", mode);
                    args.putString("path", path);
                    args.putString("name", name);
                    f.setArguments(args);
                    activity.getFragmentManager().beginTransaction().add(f, "LemrovFiles").commitAllowingStateLoss();
                } catch (Exception e) { answer("error: " + e.getMessage()); }
            }
        });
    }

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        if (saved != null) return; // rebuilt by Android while its screen is open: the answer still comes here
        try {
            boolean saving = getArguments().getInt("mode") == SAVE;
            Intent i = new Intent(saving ? Intent.ACTION_CREATE_DOCUMENT : Intent.ACTION_OPEN_DOCUMENT);
            i.addCategory(Intent.CATEGORY_OPENABLE);
            i.setType(saving ? "text/plain" : "*/*");
            if (saving) i.putExtra(Intent.EXTRA_TITLE, getArguments().getString("name"));
            startActivityForResult(i, getArguments().getInt("mode"));
        } catch (Exception e) {
            answer("error: this phone has no file screen");
            leave();
        }
    }

    @Override public void onActivityResult(int request, int result, Intent data) {
        final Uri uri = result == Activity.RESULT_OK && data != null ? data.getData() : null;
        final Activity activity = getActivity();
        final String path = getArguments().getString("path");
        final boolean saving = request == SAVE;
        leave();
        if (uri == null || activity == null) { answer("cancel"); return; }
        // Off the main thread: a cloud drive may have to fetch the file first.
        new Thread(new Runnable() {
            @Override public void run() {
                try {
                    if (saving) {
                        try (InputStream in = new FileInputStream(path);
                             OutputStream out = activity.getContentResolver().openOutputStream(uri)) { copy(in, out); }
                    } else {
                        try (InputStream in = activity.getContentResolver().openInputStream(uri);
                             OutputStream out = new FileOutputStream(new File(path))) { copy(in, out); }
                    }
                    answer("ok");
                } catch (Exception e) { answer("error: " + e.getMessage()); }
            }
        }).start();
    }

    private void leave() {
        if (getFragmentManager() != null) getFragmentManager().beginTransaction().remove(this).commitAllowingStateLoss();
    }

    private static void copy(InputStream in, OutputStream out) throws IOException {
        if (in == null || out == null) throw new IOException("the file can't be opened");
        byte[] buffer = new byte[16384];
        long total = 0;
        int n;
        while ((n = in.read(buffer)) > 0) {
            total += n;
            if (total > MAX_BYTES) throw new IOException("the file is too big to be a save");
            out.write(buffer, 0, n);
        }
        out.flush();
    }

    private static void answer(String message) { UnityPlayer.UnitySendMessage("Lemrov", "OnFilePicker", message); }
}
