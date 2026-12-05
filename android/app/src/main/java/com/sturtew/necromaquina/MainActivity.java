package com.sturtew.necromaquina;

import android.annotation.SuppressLint;
import android.content.Context;
import android.graphics.Color;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.os.VibratorManager;
import android.util.Log;
import android.view.Display;
import android.view.View;
import android.view.Window;
import android.view.WindowManager;
import android.webkit.ConsoleMessage;
import android.webkit.JavascriptInterface;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;
import android.widget.Toast;

import androidx.activity.ComponentActivity;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import androidx.webkit.WebViewAssetLoader;

import org.json.JSONObject;

/**
 * NECROMÁQUINA: O Evangelho da Ferrugem — Protocol: Nexus 2184
 * WebView em tela cheia com aceleração de hardware carregando o jogo de
 * app/src/main/assets/www (index.html + nm_sprites/). Os arquivos são servidos em
 * https://appassets.androidplatform.net/game/ — uma origem fixa, para que o
 * localStorage (progresso da vila) nunca mude entre versões e atualizações.
 * Pinça/arraste são tratados pelo próprio jogo.
 */
public class MainActivity extends ComponentActivity implements Updater.Host {

    private static final String TAG = "Necromaquina";
    private static final String GAME_URL = WebBundle.START_URL;
    private WebView webView;
    private WebBundle bundle;
    private Updater updater;
    private long lastBackAt = 0L;

    @SuppressLint({"SetJavaScriptEnabled", "JavascriptInterface"})
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        Window window = getWindow();
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        window.setFlags(WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED,
                WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) {
            WindowManager.LayoutParams lp = window.getAttributes();
            lp.layoutInDisplayCutoutMode = WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES;
            window.setAttributes(lp);
        }
        WindowCompat.setDecorFitsSystemWindows(window, false);
        // 1.17: taxa de atualização da tela (60/90/120 Hz) escolhida no jogo; por padrão o WebView entrega 60
        applyRefreshRate(getSharedPreferences("nm_app", MODE_PRIVATE).getInt("refresh_hz", 60));

        webView = new WebView(this);
        webView.setBackgroundColor(Color.parseColor("#1A0F0A"));
        // sem camada de hardware extra: a WebView já compõe na GPU; LAYER_TYPE_HARDWARE forçava
        // re-rasterizar a página inteira numa textura a cada quadro do canvas (FPS despencava)
        webView.setLayerType(View.LAYER_TYPE_NONE, null);
        webView.setOverScrollMode(View.OVER_SCROLL_NEVER);
        webView.setVerticalScrollBarEnabled(false);
        webView.setHorizontalScrollBarEnabled(false);
        webView.setHapticFeedbackEnabled(false);

        applyRefreshRate(getSharedPreferences("nm_app", MODE_PRIVATE).getInt("refresh_hz", 60));

        WebSettings s = webView.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);              // localStorage = progresso da vila
        s.setDatabaseEnabled(true);
        s.setAllowFileAccess(true);
        s.setAllowContentAccess(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setLoadWithOverviewMode(true);
        s.setUseWideViewPort(true);
        // zoom do navegador desligado: o jogo trata pinça e arraste com multitoque próprio
        s.setSupportZoom(false);
        s.setBuiltInZoomControls(false);
        s.setDisplayZoomControls(false);
        s.setTextZoom(100);
        // o jogo vem de arquivos locais (assets / pacote baixado): nada de cache HTTP da WebView
        s.setCacheMode(WebSettings.LOAD_NO_CACHE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            s.setSafeBrowsingEnabled(false);
        }
        if (BuildConfig.DEBUG) {
            WebView.setWebContentsDebuggingEnabled(true);  // chrome://inspect no PC
        }

        bundle = new WebBundle(this);
        updater = new Updater(this, bundle);
        final WebViewAssetLoader loader = bundle.buildLoader();
        webView.addJavascriptInterface(new NexusBridge(), "NexusAndroid");
        webView.setWebViewClient(new WebViewClient() {
            @Override
            public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                return loader.shouldInterceptRequest(request.getUrl());
            }

            @Override
            public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                // o jogo nunca sai da própria origem
                return !WebBundle.DOMAIN.equals(request.getUrl().getHost());
            }
        });
        webView.setWebChromeClient(new WebChromeClient() {
            @Override
            public boolean onConsoleMessage(ConsoleMessage m) {
                // logcat só em build de depuração ou para erros (cada mensagem cruza a ponte JNI)
                if (BuildConfig.DEBUG || m.messageLevel() == ConsoleMessage.MessageLevel.ERROR
                        || m.message().startsWith("[NM boot")) {
                    Log.d(TAG, m.message() + " (" + m.sourceId() + ":" + m.lineNumber() + ")");
                }
                return true;
            }
        });

        FrameLayout root = new FrameLayout(this);
        root.setBackgroundColor(Color.parseColor("#1A0F0A"));
        root.addView(webView, new FrameLayout.LayoutParams(
                FrameLayout.LayoutParams.MATCH_PARENT, FrameLayout.LayoutParams.MATCH_PARENT));
        setContentView(root);
        enterImmersiveMode();

        purgeCacheOnNewVersion();
        webView.loadUrl(gameUrl());
        updater.checkAuto();

        // Voltar: fecha modais / painéis do jogo; nunca sai sem confirmação
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                webView.evaluateJavascript(
                        "(function(){try{return window.nexusHandleBack?window.nexusHandleBack():false}catch(e){return false}})()",
                        value -> {
                            if (!"true".equals(value)) {
                                long now = SystemClock.elapsedRealtime();
                                if (now - lastBackAt < 2000) {
                                    finish();
                                } else {
                                    lastBackAt = now;
                                    Toast.makeText(MainActivity.this, R.string.exit_toast, Toast.LENGTH_SHORT).show();
                                }
                            }
                        });
            }
        });
    }

    /** Modo imersivo "sticky": esconde barras de status e navegação; reaparecem só com gesto. */
    private void enterImmersiveMode() {
        Window window = getWindow();
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(window, window.getDecorView());
        c.hide(WindowInsetsCompat.Type.systemBars());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.R) {
            //noinspection deprecation
            window.getDecorView().setSystemUiVisibility(
                    View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                            | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                            | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                            | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                            | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                            | View.SYSTEM_UI_FLAG_FULLSCREEN);
        }
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) enterImmersiveMode();
    }

    @Override
    protected void onPause() {
        if (webView != null) {
            webView.evaluateJavascript("window.nexusOnPause&&window.nexusOnPause()", null);
            webView.onPause();
        }
        super.onPause();
    }

    @Override
    protected void onResume() {
        super.onResume();
        enterImmersiveMode();
        if (webView != null) {
            webView.onResume();
            webView.evaluateJavascript("window.nexusOnResume&&window.nexusOnResume()", null);
        }
        if (updater != null) {
            updater.onResume();
            updater.checkOnResume();
        }
    }

    /** URL com a versão (?v=código.conteúdo): impede que a WebView reaproveite um HTML antigo. */
    private String gameUrl() {
        return GAME_URL + "?v=" + BuildConfig.VERSION_CODE + "." + (bundle != null ? bundle.currentVersion() : BuildConfig.WEB_VERSION);
    }

    /** APK novo ou conteúdo novo: limpa o cache da WebView (o progresso em localStorage/IndexedDB fica). */
    private void purgeCacheOnNewVersion() {
        android.content.SharedPreferences p = getSharedPreferences("nm_app", MODE_PRIVATE);
        String now = BuildConfig.VERSION_CODE + "." + bundle.currentVersion();
        if (!now.equals(p.getString("lastBuild", ""))) {
            webView.clearCache(true);
            p.edit().putString("lastBuild", now).apply();
        }
    }

    // ---------------------------------------------------------------- Updater.Host
    @Override
    public android.app.Activity activity() {
        return this;
    }

    /** Salva o jogo e recarrega com o conteúdo novo (mesma origem = mesmo progresso). */
    @Override
    public void reloadGame() {
        if (webView == null) return;
        webView.evaluateJavascript("(function(){try{saveState()}catch(e){}return true})()", v -> {
            bundle.selectActive();
            webView.clearCache(true);
            webView.loadUrl(gameUrl());
        });
    }

    @Override
    protected void onDestroy() {
        if (webView != null) {
            webView.removeJavascriptInterface("NexusAndroid");
            webView.stopLoading();
            webView.destroy();
            webView = null;
        }
        super.onDestroy();
    }

    /** Modo de tela com a mesma resolução e a taxa mais próxima de `hz` (sem passar dela). */
    private void applyRefreshRate(int hz) {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.M) return;
        try {
            Display d = Build.VERSION.SDK_INT >= Build.VERSION_CODES.R ? getDisplay() : getWindowManager().getDefaultDisplay();
            if (d == null) return;
            Display.Mode cur = d.getMode(), best = null;
            for (Display.Mode m : d.getSupportedModes()) {
                if (m.getPhysicalWidth() != cur.getPhysicalWidth() || m.getPhysicalHeight() != cur.getPhysicalHeight()) continue;
                float r = m.getRefreshRate();
                if (r > hz + 1.5f) continue;
                if (best == null || r > best.getRefreshRate()) best = m;
            }
            if (best == null) return;
            WindowManager.LayoutParams lp = getWindow().getAttributes();
            lp.preferredDisplayModeId = best.getModeId();
            lp.preferredRefreshRate = best.getRefreshRate();
            getWindow().setAttributes(lp);
            // Android 15+: pedido de taxa direto na view do jogo (o HyperOS costuma respeitar mais que o modo de tela).
            // Chamado por reflexão para compilar com compileSdk 34.
            if (webView != null) {
                try {
                    java.lang.reflect.Method m = View.class.getMethod("setRequestedFrameRate", float.class);
                    m.invoke(webView, best.getRefreshRate());
                } catch (NoSuchMethodException ignored) {
                } catch (Exception e) {
                    Log.w(TAG, "frameRate", e);
                }
            }
        } catch (Exception e) {
            Log.w(TAG, "refresh", e);
        }
    }

    /** {"modes":[60,90,120],"cur":60,"pref":60} */
    private String displayInfoJson() {
        try {
            JSONObject o = new JSONObject();
            org.json.JSONArray arr = new org.json.JSONArray();
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) {
                Display d = Build.VERSION.SDK_INT >= Build.VERSION_CODES.R ? getDisplay() : getWindowManager().getDefaultDisplay();
                if (d != null) {
                    Display.Mode cur = d.getMode();
                    java.util.TreeSet<Integer> rates = new java.util.TreeSet<>();
                    for (Display.Mode m : d.getSupportedModes())
                        if (m.getPhysicalWidth() == cur.getPhysicalWidth() && m.getPhysicalHeight() == cur.getPhysicalHeight()) rates.add(Math.round(m.getRefreshRate()));
                    for (Integer r : rates) arr.put(r);
                    o.put("cur", Math.round(d.getRefreshRate()));
                }
            }
            o.put("modes", arr);
            o.put("pref", getSharedPreferences("nm_app", MODE_PRIVATE).getInt("refresh_hz", 60));
            return o.toString();
        } catch (Exception e) {
            return "{}";
        }
    }

    /** Ponte JavaScript: window.NexusAndroid.vibrate(ms) / exitApp() / isNative() */
    public class NexusBridge {
        @JavascriptInterface
        public boolean isNative() {
            return true;
        }

        @JavascriptInterface
        public void vibrate(int ms) {
            int dur = Math.max(5, Math.min(ms, 400));
            try {
                Vibrator v;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                    VibratorManager vm = (VibratorManager) getSystemService(Context.VIBRATOR_MANAGER_SERVICE);
                    v = vm != null ? vm.getDefaultVibrator() : null;
                } else {
                    //noinspection deprecation
                    v = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
                }
                if (v == null || !v.hasVibrator()) return;
                if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                    v.vibrate(VibrationEffect.createOneShot(dur, VibrationEffect.DEFAULT_AMPLITUDE));
                } else {
                    //noinspection deprecation
                    v.vibrate(dur);
                }
            } catch (Exception e) {
                Log.w(TAG, "vibrate", e);
            }
        }

        /** {"versionName":"1.0.0","versionCode":1,"webVersion":1,"updates":true} */
        @JavascriptInterface
        public String appInfo() {
            try {
                JSONObject o = new JSONObject();
                o.put("versionName", BuildConfig.VERSION_NAME);
                o.put("versionCode", BuildConfig.VERSION_CODE);
                o.put("webVersion", bundle != null ? bundle.currentVersion() : BuildConfig.WEB_VERSION);
                o.put("updates", updater != null && updater.enabled());
                return o.toString();
            } catch (Exception e) {
                return "{}";
            }
        }

        @JavascriptInterface
        public void checkUpdates() {
            runOnUiThread(() -> {
                if (updater != null) updater.check(true);
            });
        }

        /** Taxa da tela pedida pelo jogo (Configurações › Taxa de Quadros). Fica salva para a próxima abertura. */
        @JavascriptInterface
        public void setRefreshRate(int hz) {
            final int v = Math.max(30, Math.min(hz, 165));
            getSharedPreferences("nm_app", MODE_PRIVATE).edit().putInt("refresh_hz", v).apply();
            runOnUiThread(() -> applyRefreshRate(v));
        }

        @JavascriptInterface
        public String displayInfo() {
            return displayInfoJson();
        }

        @JavascriptInterface
        public void exitApp() {
            runOnUiThread(MainActivity.this::finishAndRemoveTask);
        }
    }
}
