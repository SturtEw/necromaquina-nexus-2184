# Ponte JavaScript <-> Android usada pelo jogo (window.NexusAndroid)
-keepclassmembers class com.sturtew.necromaquina.MainActivity$NexusBridge {
    @android.webkit.JavascriptInterface <methods>;
}
-keepattributes JavascriptInterface
-keep class com.sturtew.necromaquina.MainActivity$NexusBridge { *; }
