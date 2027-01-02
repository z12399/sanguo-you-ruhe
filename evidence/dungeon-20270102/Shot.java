// 常駐在模擬器裡的截圖小工具（2027-01-02）：和系統的 screencap 看到的一樣，只是不用每張都重新啟動一次程式，而且只送要看的那幾列，快很多。只適用 Android 9～11。
// 走 adb forward tcp:<埠> localabstract:sgshot（adb shell 的輸出在 Windows 會把換行改掉，不能拿來傳圖）。
// 一行一個指令：y0 y1（要哪幾列）；回 4 個位元組的長度（大端序）＋RGBA 像素。長度 0＝這張沒拍到。
// 編譯：javac -source 8 -target 8 -cp android.jar Shot.java；d8 Shot.class --output shot.jar；放到 /data/local/tmp/sgshot.jar
import android.graphics.Bitmap;
import android.graphics.Rect;
import android.net.LocalServerSocket;
import android.net.LocalSocket;
import java.io.BufferedReader;
import java.io.DataOutputStream;
import java.io.InputStreamReader;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;

public class Shot {
    public static void main(String[] a) throws Exception {
        int W = Integer.parseInt(a[0]); Method m = null;
        for (Method x : Class.forName("android.view.SurfaceControl").getDeclaredMethods()) {
            Class<?>[] p = x.getParameterTypes();
            if (x.getName().equals("screenshot") && p.length == 4 && p[0] == Rect.class && x.getReturnType() == Bitmap.class) m = x;
        }
        m.setAccessible(true); ByteBuffer buf = ByteBuffer.allocate(W * 1920 * 4); LocalServerSocket ss = new LocalServerSocket("sgshot"); System.out.println("ready"); System.out.flush();
        while (true) {
            LocalSocket c = ss.accept();
            try {
                DataOutputStream out = new DataOutputStream(c.getOutputStream()); BufferedReader r = new BufferedReader(new InputStreamReader(c.getInputStream())); String s;
                while ((s = r.readLine()) != null) {
                    int n = 0;
                    try {
                        String[] q = s.trim().split(" +"); int y0 = Integer.parseInt(q[0]), y1 = Integer.parseInt(q[1]);
                        Bitmap h = (Bitmap) m.invoke(null, new Rect(0, y0, W, y1), W, y1 - y0, 0), b = h.copy(Bitmap.Config.ARGB_8888, false); buf.clear(); b.copyPixelsToBuffer(buf); h.recycle(); b.recycle(); n = buf.position();
                    } catch (Throwable e) { n = 0; }
                    out.writeInt(n); out.write(buf.array(), 0, n); out.flush();
                }
            } catch (java.io.IOException e) { } finally { c.close(); }
        }
    }
}
