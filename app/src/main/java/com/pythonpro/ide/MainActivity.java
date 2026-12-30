package com.pythonpro.ide;

import android.annotation.SuppressLint;
import android.app.Activity;
import android.os.Bundle;
import android.webkit.JavascriptInterface;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;

import com.chaquo.python.PyObject;
import com.chaquo.python.Python;
import com.chaquo.python.android.AndroidPlatform;

import org.json.JSONObject;

import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {
    private WebView webView;
    private PyObject engine;
    private final ExecutorService executor = Executors.newSingleThreadExecutor();

    @SuppressLint("SetJavaScriptEnabled")
    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);

        if (!Python.isStarted()) {
            Python.start(new AndroidPlatform(this));
        }
        Python py = Python.getInstance();
        engine = py.getModule("ide_engine");
        engine.callAttr("init_workspace", getFilesDir().getAbsolutePath());

        webView = new WebView(this);
        WebSettings ws = webView.getSettings();
        ws.setJavaScriptEnabled(true);
        ws.setDomStorageEnabled(true);
        ws.setAllowFileAccess(true);
        webView.setWebViewClient(new WebViewClient());
        webView.addJavascriptInterface(new Bridge(), "AndroidBridge");
        setContentView(webView);
        webView.loadUrl("file:///android_asset/index.html");
    }

    private void sendToJs(final String callbackName, final String jsonPayload) {
        runOnUiThread(() -> {
            String escaped = JSONObject.quote(jsonPayload);
            webView.evaluateJavascript(callbackName + "(" + escaped + ");", null);
        });
    }

    public class Bridge {
        @JavascriptInterface
        public String listProjects() {
            return engine.callAttr("list_projects").toString();
        }

        @JavascriptInterface
        public String loadProject(String name) {
            return engine.callAttr("load_project", name).toString();
        }

        @JavascriptInterface
        public void saveProject(String name, String code) {
            engine.callAttr("save_project", name, code);
        }

        @JavascriptInterface
        public String createProject(String name) {
            return engine.callAttr("create_project", name).toString();
        }

        @JavascriptInterface
        public String deleteProject(String name) {
            return engine.callAttr("delete_project", name).toString();
        }

        @JavascriptInterface
        public void runCodeAsync(final String filename, final String code) {
            executor.execute(() -> {
                String res = engine.callAttr("run_code", filename, code).toString();
                sendToJs("onCodeResult", res);
            });
        }

        @JavascriptInterface
        public void runTerminalAsync(final String cmd) {
            executor.execute(() -> {
                String res = engine.callAttr("run_terminal", cmd).toString();
                sendToJs("onTerminalResult", res);
            });
        }
    }
}
