package local.puente.gestos;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.media.projection.MediaProjectionManager;
import android.os.*;
import android.webkit.*;
import java.io.*;
import java.lang.ref.WeakReference;

public class Main extends Activity {
    private static final String HOST="appassets.androidplatform.net";
    static WeakReference<Main> active=new WeakReference<>(null);
    private WebView web;
    private PermissionRequest pending;
    private boolean sharing;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        active=new WeakReference<>(this);
        web=new WebView(this);
        setContentView(web);
        // Long camera sessions: keep the screen on while this view is visible.
        web.setKeepScreenOn(true);
        web.setOnApplyWindowInsetsListener((v,insets)->{
            if(Build.VERSION.SDK_INT>=30){
                android.graphics.Insets bars=insets.getInsets(android.view.WindowInsets.Type.systemBars() | android.view.WindowInsets.Type.displayCutout());
                v.setPadding(bars.left,bars.top,bars.right,bars.bottom);
            }else{
                v.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());
            }
            return insets;
        });
        web.requestApplyInsets();
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest req){return true;}
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest req){
                String path=req.getUrl().getPath();
                if(HOST.equals(req.getUrl().getHost()) && "https".equals(req.getUrl().getScheme())
                        && path!=null && !path.contains("..") && path.startsWith("/")){
                    String type=path.endsWith(".html")?"text/html":path.endsWith(".css")?"text/css":
                        path.endsWith(".js")||path.endsWith(".mjs")?"text/javascript":
                        path.endsWith(".wasm")?"application/wasm":path.endsWith(".svg")?"image/svg+xml":"application/octet-stream";
                    try{return new WebResourceResponse(type,type.startsWith("text/")?"UTF-8":null,
                        getAssets().open(path.substring(1)));}catch(IOException ignored){}
                }
                return new WebResourceResponse("text/plain","UTF-8",null);
            }
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onPermissionRequest(PermissionRequest req){
                if(!"https".equals(req.getOrigin().getScheme())||!HOST.equals(req.getOrigin().getHost())||req.getResources().length!=1||
                   !PermissionRequest.RESOURCE_VIDEO_CAPTURE.equals(req.getResources()[0])){
                    req.deny();return;
                }
                if(checkSelfPermission(Manifest.permission.CAMERA)==PackageManager.PERMISSION_GRANTED)
                    req.grant(req.getResources());
                else{pending=req;requestPermissions(new String[]{Manifest.permission.CAMERA},4);}
            }
            @Override public void onPermissionRequestCanceled(PermissionRequest r){if(pending==r)pending=null;}
        });
        web.addJavascriptInterface(new Bridge(),"Puente");
        web.loadUrl("https://"+HOST+"/index.html");
    }

    public final class Bridge {
        @JavascriptInterface public boolean canShare(){return Build.VERSION.SDK_INT>=34;}
        @JavascriptInterface public void share(){
            if(canShare())runOnUiThread(()->{
                sharing=true;
                startActivityForResult(getSystemService(MediaProjectionManager.class).createScreenCaptureIntent(),9);
            });
        }
        @JavascriptInterface public void ack(){Projection.waiting=false;}
        @JavascriptInterface public void stopShare(){
            runOnUiThread(()->{sharing=false;stopService(new Intent(Main.this,Projection.class));});
        }
    }
    @Override public void onRequestPermissionsResult(int code,String[] names,int[] results){
        super.onRequestPermissionsResult(code,names,results);
        if(code==4&&pending!=null){
            if(results.length>0&&results[0]==PackageManager.PERMISSION_GRANTED)pending.grant(pending.getResources());
            else pending.deny();
            pending=null;
        }
    }
    @Override protected void onActivityResult(int request,int result,Intent data){
        super.onActivityResult(request,result,data);
        if(request==9&&sharing){
            if(result==RESULT_OK&&data!=null)
                startForegroundService(new Intent(this,Projection.class).putExtra("token",data));
            else endProjection();
        }
    }
    void frame(String encoded){
        if(sharing && !isDestroyed())web.evaluateJavascript("window.onProjectionFrame('"+encoded+"')",null);
        else Projection.waiting=false;
    }
    void endProjection(){
        if(sharing&&!isDestroyed()){sharing=false;web.evaluateJavascript("window.onProjectionEnd()",null);}
    }
    // Release the camera in background. Skipped while a system permission or
    // screen capture dialog is open, and while sharing another app.
    @Override protected void onPause(){
        if(!sharing&&pending==null){
            web.evaluateJavascript("window.onNativePause&&window.onNativePause()",null);
            web.onPause();
        }
        super.onPause();
    }
    @Override protected void onResume(){
        super.onResume();
        web.onResume();
        web.evaluateJavascript("window.onNativeResume&&window.onNativeResume()",null);
    }
    @Override protected void onDestroy(){
        sharing=false;active.clear();stopService(new Intent(this,Projection.class));
        web.destroy();super.onDestroy();
    }
}
