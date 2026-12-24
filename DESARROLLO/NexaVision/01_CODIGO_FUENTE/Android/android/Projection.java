package local.puente.gestos;

import android.app.*;
import android.content.*;
import android.content.pm.ServiceInfo;
import android.graphics.*;
import android.hardware.display.*;
import android.media.*;
import android.media.projection.*;
import android.os.*;
import android.util.Base64;
import android.view.WindowManager;
import java.io.ByteArrayOutputStream;

public class Projection extends Service {
    static volatile boolean waiting;
    private MediaProjection projection;
    private VirtualDisplay display;
    private ImageReader reader;
    private final Handler ui=new Handler(Looper.getMainLooper());
    private HandlerThread worker;
    private long last;
    private int density;

    @Override public IBinder onBind(Intent intent){return null;}

    @Override public int onStartCommand(Intent i,int flags,int id){
        if(i==null||"stop".equals(i.getAction())){stopSelf();return START_NOT_STICKY;}
        NotificationManager nm=getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel("active","Captura activa",NotificationManager.IMPORTANCE_LOW));
        PendingIntent stop=PendingIntent.getService(this,1,new Intent(this,Projection.class).setAction("stop"),
            PendingIntent.FLAG_IMMUTABLE|PendingIntent.FLAG_UPDATE_CURRENT);
        Notification notification=new Notification.Builder(this,"active")
            .setSmallIcon(android.R.drawable.ic_menu_camera).setContentTitle("Puente · captura activa")
            .setContentText("Analizando la imagen en el dispositivo").setOngoing(true)
            .addAction(new Notification.Action.Builder(null,"Detener",stop).build()).build();
        startForeground(9,notification,ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION);
        try{
            Intent data=i.getParcelableExtra("token",Intent.class);
            projection=getSystemService(MediaProjectionManager.class).getMediaProjection(Activity.RESULT_OK,data);
            worker=new HandlerThread("Captura");
            worker.start();waiting=false;
            density=getResources().getDisplayMetrics().densityDpi;
            projection.registerCallback(new MediaProjection.Callback(){
                @Override public void onStop(){stopSelf();}
                @Override public void onCapturedContentResize(int w,int h){if(projection!=null)resize(w,h);}
            },ui);
            Rect r=getSystemService(WindowManager.class).getMaximumWindowMetrics().getBounds();
            resize(r.width(),r.height());
        }catch(RuntimeException e){stopSelf();}
        return START_NOT_STICKY;
    }

    private void resize(int w,int h){
        if(w<2||h<2)return;
        double ratio=Math.min(1.0,640.0/Math.max(w,h));
        w=Math.max(2,(int)(w*ratio));h=Math.max(2,(int)(h*ratio));
        if(reader!=null&&w==reader.getWidth()&&h==reader.getHeight())return;
        ImageReader old=reader;
        reader=ImageReader.newInstance(w,h,PixelFormat.RGBA_8888,3);
        reader.setOnImageAvailableListener(this::image,new Handler(worker.getLooper()));
        if(display==null)display=projection.createVirtualDisplay("Puente",w,h,density,
            DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,reader.getSurface(),null,ui);
        else{display.resize(w,h,density);display.setSurface(reader.getSurface());}
        if(old!=null)old.close();
    }

    private void image(ImageReader source){
        try(Image img=source.acquireLatestImage()){
            if(img==null||waiting||SystemClock.elapsedRealtime()-last<40)return;
            last=SystemClock.elapsedRealtime();
            Image.Plane plane=img.getPlanes()[0];
            int stride=plane.getRowStride()/plane.getPixelStride();
            Bitmap wide=Bitmap.createBitmap(stride,img.getHeight(),Bitmap.Config.ARGB_8888);
            wide.copyPixelsFromBuffer(plane.getBuffer());
            Bitmap cut=Bitmap.createBitmap(wide,0,0,img.getWidth(),img.getHeight());
            ByteArrayOutputStream stream=new ByteArrayOutputStream();
            cut.compress(Bitmap.CompressFormat.JPEG,72,stream);
            if(cut!=wide)cut.recycle();
            wide.recycle();
            String jpeg=Base64.encodeToString(stream.toByteArray(),Base64.NO_WRAP);
            waiting=true;
            ui.post(()->{Main a=Main.active.get();if(a!=null)a.frame(jpeg);else stopSelf();});
        }catch(IllegalStateException ignored){/* El sistema está cambiando la superficie. */}
        catch(RuntimeException e){stopSelf();}
    }

    @Override public void onDestroy(){
        if(display!=null)display.release();
        if(reader!=null)reader.close();
        if(projection!=null){projection.stop();projection=null;}
        if(worker!=null)worker.quitSafely();
        waiting=false;
        Main a=Main.active.get();if(a!=null)a.endProjection();
        super.onDestroy();
    }
}
