package com.sturtew.necromaquina;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.ActivityNotFoundException;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.util.Log;
import android.widget.Toast;

import androidx.core.content.FileProvider;

import org.json.JSONObject;

import java.io.BufferedInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;

/**
 * Atualizações sem perder o progresso.
 *
 * Ao abrir o app (no máximo a cada 3 h) ou pelo botão "Verificar atualizações" do jogo,
 * consulta UPDATE_BASE + "update.json":
 * <pre>
 * { "web": { "version": 2, "minVersionCode": 1, "url": ".../www-bundle.zip", "sha256": "..." },
 *   "apk": { "versionCode": 2, "versionName": "1.1.0", "url": ".../Necromaquina.apk", "sha256": "..." } }
 * </pre>
 * - web: baixa o jogo novo em segundo plano, confere o SHA-256 e instala em files/www_live.
 *   Pergunta se quer reiniciar agora (o jogo é salvo antes).
 * - apk: oferece baixar e instalar o APK novo, assinado com a MESMA chave — o Android
 *   instala por cima e mantém todos os dados do app.
 */
final class Updater {

    interface Host {
        Activity activity();

        void reloadGame();
    }

    private static final String TAG = "NecromaquinaUpdate";
    private static final String PREFS = "nm_update";
    // 1.6.0: confere a cada abertura do app e ao voltar para ele depois de 20 min (antes: no máximo a cada 3 h)
    private static final long AUTO_INTERVAL_MS = 20L * 60 * 1000;

    private final Host host;
    private final WebBundle bundle;
    private volatile boolean busy;
    private File pendingApk;

    Updater(Host host, WebBundle bundle) {
        this.host = host;
        this.bundle = bundle;
    }

    boolean enabled() {
        return BuildConfig.UPDATE_BASE != null && BuildConfig.UPDATE_BASE.startsWith("https://");
    }

    /** Ao abrir o app: sempre confere. */
    void checkAuto() {
        check(false);
    }

    /** Ao voltar para o app: confere se a última checagem bem-sucedida tem mais de 20 min. */
    void checkOnResume() {
        long last = prefs().getLong("lastCheck", 0);
        if (System.currentTimeMillis() - last >= AUTO_INTERVAL_MS) check(false);
    }

    void check(final boolean manual) {
        if (!enabled()) {
            if (manual) toast("Canal de atualização não configurado nesta versão.");
            return;
        }
        if (busy) {
            if (manual) toast("Já estou verificando atualizações…");
            return;
        }
        busy = true;
        if (manual) toast("Procurando atualizações…");
        new Thread(() -> {
            boolean found = false;
            try {
                JSONObject m = new JSONObject(httpText(BuildConfig.UPDATE_BASE + "update.json?t=" + System.currentTimeMillis()));
                JSONObject apk = m.optJSONObject("apk");
                if (apk != null && apk.optInt("versionCode", 0) > BuildConfig.VERSION_CODE) {
                    found = true;
                    offerApk(apk);
                }
                JSONObject web = m.optJSONObject("web");
                if (web != null) {
                    int v = web.optInt("version", 0);
                    int minCode = web.optInt("minVersionCode", 1);
                    if (v > bundle.currentVersion() && BuildConfig.VERSION_CODE >= minCode) {
                        found = true;
                        installWeb(web, v);
                    }
                }
                prefs().edit().putLong("lastCheck", System.currentTimeMillis()).remove("lastError").apply();
                if (manual && !found) toast("Você já está na versão mais recente (conteúdo " + bundle.currentVersion() + ").");
            } catch (Exception e) {
                Log.w(TAG, "check", e);
                prefs().edit().putString("lastError", String.valueOf(e.getMessage())).apply();
                if (manual) toast("Não foi possível atualizar agora (" + e.getMessage() + "). Confira a internet e tente de novo.");
            } finally {
                busy = false;
            }
        }, "nm-update").start();
    }

    // ---------------------------------------------------------------- conteúdo do jogo
    private void installWeb(JSONObject web, int version) throws Exception {
        toast("Baixando a atualização do jogo…");
        File zip = new File(host.activity().getCacheDir(), "www-bundle.zip");
        download(web.getString("url"), zip, web.optString("sha256", ""));
        bundle.install(zip, version);
        //noinspection ResultOfMethodCallIgnored
        zip.delete();
        final String notes = web.optString("notes", "");
        ui(() -> new AlertDialog.Builder(host.activity(), AlertDialog.THEME_DEVICE_DEFAULT_DARK)
                .setTitle("Atualização instalada")
                .setMessage("Uma nova versão do jogo foi baixada" + (notes.isEmpty() ? "" : " (" + notes + ")")
                        + ".\n\nSeu progresso está salvo e continua igual. Reiniciar o jogo agora?")
                .setPositiveButton("Reiniciar agora", (d, w) -> host.reloadGame())
                .setNegativeButton("Depois", null)
                .show());
    }

    // ---------------------------------------------------------------- APK novo
    private void offerApk(final JSONObject apk) {
        final String name = apk.optString("versionName", "nova");
        final String notes = apk.optString("notes", "");
        ui(() -> new AlertDialog.Builder(host.activity(), AlertDialog.THEME_DEVICE_DEFAULT_DARK)
                .setTitle("Nova versão " + name)
                .setMessage((notes.isEmpty() ? "" : notes + "\n\n")
                        + "O app será atualizado por cima da versão atual. Seu progresso não será perdido.")
                .setPositiveButton("Baixar e instalar", (d, w) -> downloadApk(apk))
                .setNegativeButton("Agora não", null)
                .show());
    }

    private void downloadApk(final JSONObject apk) {
        toast("Baixando atualização…");
        new Thread(() -> {
            try {
                File dir = new File(host.activity().getExternalFilesDir(null), "updates");
                if (!dir.exists() && !dir.mkdirs()) throw new IOException("mkdir");
                File f = new File(dir, "Necromaquina.apk");
                download(apk.getString("url"), f, apk.optString("sha256", ""));
                ui(() -> installApk(f));
            } catch (Exception e) {
                Log.w(TAG, "apk", e);
                toast("Falha ao baixar a atualização. Tente de novo mais tarde.");
            }
        }, "nm-apk").start();
    }

    /** Chamado no onResume: retoma a instalação depois que o usuário libera "instalar apps". */
    void onResume() {
        if (pendingApk != null && canInstall()) {
            File f = pendingApk;
            pendingApk = null;
            installApk(f);
        }
    }

    private boolean canInstall() {
        return Build.VERSION.SDK_INT < Build.VERSION_CODES.O
                || host.activity().getPackageManager().canRequestPackageInstalls();
    }

    private void installApk(File f) {
        Activity a = host.activity();
        if (!canInstall()) {
            pendingApk = f;
            toast("Permita \"Instalar apps desconhecidos\" para o Necromáquina e volte ao jogo.");
            try {
                a.startActivity(new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                        Uri.parse("package:" + a.getPackageName())));
            } catch (ActivityNotFoundException ignored) {
            }
            return;
        }
        try {
            Uri uri = FileProvider.getUriForFile(a, a.getPackageName() + ".fileprovider", f);
            Intent i = new Intent(Intent.ACTION_VIEW)
                    .setDataAndType(uri, "application/vnd.android.package-archive")
                    .addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION | Intent.FLAG_ACTIVITY_NEW_TASK);
            a.startActivity(i);
        } catch (Exception e) {
            Log.w(TAG, "install", e);
            toast("Não consegui abrir o instalador. O APK está em Android/data/" + a.getPackageName() + "/files/updates.");
        }
    }

    // ---------------------------------------------------------------- rede
    private static HttpURLConnection open(String url) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(15000);
        c.setReadTimeout(60000);
        c.setInstanceFollowRedirects(true);
        c.setUseCaches(false);
        c.setRequestProperty("User-Agent", "Necromaquina/" + BuildConfig.VERSION_NAME);
        c.setRequestProperty("Cache-Control", "no-cache");
        int code = c.getResponseCode();
        if (code / 100 != 2) {
            c.disconnect();
            throw new IOException("HTTP " + code + " " + url);
        }
        return c;
    }

    private static String httpText(String url) throws IOException {
        HttpURLConnection c = open(url);
        try (InputStream is = new BufferedInputStream(c.getInputStream())) {
            ByteArrayOutputStream bo = new ByteArrayOutputStream();
            byte[] buf = new byte[16384];
            int n;
            while ((n = is.read(buf)) > 0) {
                bo.write(buf, 0, n);
                if (bo.size() > 1_000_000) throw new IOException("update.json grande demais");
            }
            return new String(bo.toByteArray(), StandardCharsets.UTF_8);
        } finally {
            c.disconnect();
        }
    }

    private static void download(String url, File out, String sha256) throws Exception {
        File tmp = new File(out.getParentFile(), out.getName() + ".part");
        HttpURLConnection c = open(url);
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        try (InputStream is = new BufferedInputStream(c.getInputStream()); OutputStream os = new FileOutputStream(tmp)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = is.read(buf)) > 0) {
                md.update(buf, 0, n);
                os.write(buf, 0, n);
            }
        } finally {
            c.disconnect();
        }
        if (sha256 != null && !sha256.isEmpty()) {
            StringBuilder sb = new StringBuilder();
            for (byte b : md.digest()) sb.append(String.format("%02x", b));
            if (!sb.toString().equalsIgnoreCase(sha256.trim())) {
                //noinspection ResultOfMethodCallIgnored
                tmp.delete();
                throw new IOException("SHA-256 não confere");
            }
        }
        if (out.exists() && !out.delete()) throw new IOException("delete " + out);
        if (!tmp.renameTo(out)) throw new IOException("rename " + tmp);
    }

    // ---------------------------------------------------------------- util
    private SharedPreferences prefs() {
        return host.activity().getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    private void ui(Runnable r) {
        Activity a = host.activity();
        if (a == null || a.isFinishing()) return;
        a.runOnUiThread(() -> {
            if (!a.isFinishing() && !a.isDestroyed()) r.run();
        });
    }

    private void toast(final String msg) {
        ui(() -> Toast.makeText(host.activity(), msg, Toast.LENGTH_LONG).show());
    }

    @SuppressWarnings("unused")
    static String sha256Of(File f) throws Exception {
        MessageDigest md = MessageDigest.getInstance("SHA-256");
        try (InputStream is = new FileInputStream(f)) {
            byte[] buf = new byte[65536];
            int n;
            while ((n = is.read(buf)) > 0) md.update(buf, 0, n);
        }
        StringBuilder sb = new StringBuilder();
        for (byte b : md.digest()) sb.append(String.format("%02x", b));
        return sb.toString();
    }
}
