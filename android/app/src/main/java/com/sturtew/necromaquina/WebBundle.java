package com.sturtew.necromaquina;

import android.content.Context;
import android.content.res.AssetManager;
import android.webkit.WebResourceResponse;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.webkit.WebViewAssetLoader;

import java.io.BufferedInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;

/**
 * Conteúdo do jogo servido em https://appassets.androidplatform.net/game/.
 *
 * A origem é sempre a mesma, então o localStorage / IndexedDB (progresso da vila)
 * continua intacto quando o jogo é atualizado — seja por um APK novo, seja por um
 * pacote de conteúdo baixado (files/www_live), que tem prioridade sobre os assets
 * enquanto for mais novo que o jogo embutido no APK.
 */
final class WebBundle {

    static final String DOMAIN = "appassets.androidplatform.net";
    static final String PREFIX = "/game/";
    static final String START_URL = "https://" + DOMAIN + PREFIX + "index.html";

    private static final String LIVE = "www_live";
    private static final String STAGING = "www_staging";
    private static final String OLD = "www_old";
    private static final String VERSION_FILE = "BUNDLE_VERSION";

    private final Context ctx;
    private volatile File active;   // pasta usada nesta sessão (null = assets do APK)

    WebBundle(Context ctx) {
        this.ctx = ctx.getApplicationContext();
        selectActive();
    }

    /** Escolhe a fonte do jogo. Chamado ao abrir e antes de recarregar após uma atualização. */
    void selectActive() {
        File live = new File(ctx.getFilesDir(), LIVE);
        int lv = readVersion(live);
        if (lv > BuildConfig.WEB_VERSION && new File(live, "index.html").isFile()) {
            active = live;
        } else {
            active = null;
            // o APK instalado já é mais novo que o pacote baixado: descarta o pacote antigo
            if (live.exists()) deleteRecursive(live);
        }
    }

    int currentVersion() {
        return Math.max(BuildConfig.WEB_VERSION, readVersion(new File(ctx.getFilesDir(), LIVE)));
    }

    WebViewAssetLoader buildLoader() {
        return new WebViewAssetLoader.Builder()
                .setDomain(DOMAIN)
                .addPathHandler(PREFIX, new GamePathHandler())
                .build();
    }

    /** Instala um pacote www-bundle.zip já verificado (troca atômica de pastas). */
    void install(File zip, int version) throws IOException {
        File files = ctx.getFilesDir();
        File staging = new File(files, STAGING);
        File live = new File(files, LIVE);
        File old = new File(files, OLD);
        deleteRecursive(staging);
        deleteRecursive(old);
        if (!staging.mkdirs()) throw new IOException("staging");
        String root = staging.getCanonicalPath() + File.separator;
        try (ZipInputStream zis = new ZipInputStream(new BufferedInputStream(new FileInputStream(zip)))) {
            ZipEntry e;
            byte[] buf = new byte[65536];
            while ((e = zis.getNextEntry()) != null) {
                File out = new File(staging, e.getName());
                if (!out.getCanonicalPath().startsWith(root)) throw new IOException("entrada inválida: " + e.getName());
                if (e.isDirectory()) {
                    //noinspection ResultOfMethodCallIgnored
                    out.mkdirs();
                    continue;
                }
                File parent = out.getParentFile();
                if (parent != null && !parent.exists() && !parent.mkdirs()) throw new IOException("mkdir");
                try (OutputStream os = new FileOutputStream(out)) {
                    int n;
                    while ((n = zis.read(buf)) > 0) os.write(buf, 0, n);
                }
            }
        }
        if (!new File(staging, "index.html").isFile()) {
            deleteRecursive(staging);
            throw new IOException("pacote sem index.html");
        }
        try (OutputStream os = new FileOutputStream(new File(staging, VERSION_FILE))) {
            os.write(String.valueOf(version).getBytes(StandardCharsets.UTF_8));
        }
        if (live.exists() && !live.renameTo(old)) throw new IOException("rename live");
        if (!staging.renameTo(live)) {
            //noinspection ResultOfMethodCallIgnored
            old.renameTo(live);
            throw new IOException("rename staging");
        }
        deleteRecursive(old);
    }

    private static int readVersion(File dir) {
        File f = new File(dir, VERSION_FILE);
        if (!f.isFile()) return 0;
        try (InputStream is = new FileInputStream(f)) {
            byte[] b = new byte[32];
            int n = is.read(b);
            return n > 0 ? Integer.parseInt(new String(b, 0, n, StandardCharsets.UTF_8).trim()) : 0;
        } catch (Exception e) {
            return 0;
        }
    }

    static void deleteRecursive(File f) {
        if (f == null || !f.exists()) return;
        File[] kids = f.listFiles();
        if (kids != null) for (File k : kids) deleteRecursive(k);
        //noinspection ResultOfMethodCallIgnored
        f.delete();
    }

    private static String mimeOf(String path) {
        String p = path.toLowerCase();
        if (p.endsWith(".html") || p.endsWith(".htm")) return "text/html";
        if (p.endsWith(".js")) return "application/javascript";
        if (p.endsWith(".css")) return "text/css";
        if (p.endsWith(".json")) return "application/json";
        if (p.endsWith(".webp")) return "image/webp";
        if (p.endsWith(".png")) return "image/png";
        if (p.endsWith(".jpg") || p.endsWith(".jpeg")) return "image/jpeg";
        if (p.endsWith(".svg")) return "image/svg+xml";
        if (p.endsWith(".mp3")) return "audio/mpeg";
        if (p.endsWith(".ogg")) return "audio/ogg";
        if (p.endsWith(".wav")) return "audio/wav";
        if (p.endsWith(".woff2")) return "font/woff2";
        return "application/octet-stream";
    }

    private final class GamePathHandler implements WebViewAssetLoader.PathHandler {
        @Nullable
        @Override
        public WebResourceResponse handle(@NonNull String path) {
            if (path.isEmpty() || path.endsWith("/")) path = path + "index.html";
            if (path.contains("..")) return null;
            String mime = mimeOf(path);
            String enc = mime.startsWith("text/") || mime.endsWith("javascript") || mime.endsWith("json") ? "utf-8" : null;
            try {
                File dir = active;
                WebResourceResponse r = null;
                if (dir != null) {
                    File f = new File(dir, path);
                    if (f.isFile()) r = new WebResourceResponse(mime, enc, new BufferedInputStream(new FileInputStream(f)));
                }
                if (r == null) {
                    AssetManager am = ctx.getAssets();
                    r = new WebResourceResponse(mime, enc, am.open("www/" + path, AssetManager.ACCESS_STREAMING));
                }
                java.util.Map<String, String> h = new java.util.HashMap<>();
                h.put("Cache-Control", "no-store, max-age=0");
                r.setResponseHeaders(h);
                return r;
            } catch (IOException e) {
                WebResourceResponse r = new WebResourceResponse("text/plain", "utf-8", null);
                r.setStatusCodeAndReasonPhrase(404, "Not Found");
                return r;
            }
        }
    }
}
