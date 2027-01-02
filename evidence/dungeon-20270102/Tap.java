// 常駐在模擬器裡的點擊小工具（2027-01-02）：和系統的 `input tap`／`input swipe` 完全一樣的做法，只是不用每點一下就重新啟動一次程式（每下省約 0.6 秒）。
// 不模仿真人的手勢。從標準輸入一行一個指令：tap x y｜swipe x1 y1 x2 y2 毫秒，做完回一行 ok。
// 編譯：javac -source 8 -target 8 -cp android.jar Tap.java；d8 Tap.class --output tap.jar；放到 /data/local/tmp/sgtap.jar
import android.os.SystemClock;
import android.view.InputDevice;
import android.view.InputEvent;
import android.view.MotionEvent;
import java.io.BufferedReader;
import java.io.InputStreamReader;
import java.lang.reflect.Method;

public class Tap {
    static Object im; static Method inject; static int dev = 0;

    static void send(int action, long down, long when, float x, float y, float pressure) throws Exception {
        MotionEvent e = MotionEvent.obtain(down, when, action, x, y, pressure, 1f, 0, 1f, 1f, dev, 0);
        e.setSource(InputDevice.SOURCE_TOUCHSCREEN); inject.invoke(im, e, 2); e.recycle();      // 2＝等這個事件處理完
    }

    public static void main(String[] a) throws Exception {
        Class<?> c = Class.forName("android.hardware.input.InputManager"); im = c.getMethod("getInstance").invoke(null); inject = c.getMethod("injectInputEvent", InputEvent.class, int.class);
        for (int id : InputDevice.getDeviceIds()) { InputDevice d = InputDevice.getDevice(id); if (d != null && (d.getSources() & InputDevice.SOURCE_TOUCHSCREEN) == InputDevice.SOURCE_TOUCHSCREEN) { dev = id; break; } }
        BufferedReader r = new BufferedReader(new InputStreamReader(System.in)); System.out.println("ready"); System.out.flush(); String s;
        while ((s = r.readLine()) != null) {
            String[] q = s.trim().split(" +");
            try {
                long t = SystemClock.uptimeMillis();
                if (q[0].equals("tap")) { float x = Float.parseFloat(q[1]), y = Float.parseFloat(q[2]); send(MotionEvent.ACTION_DOWN, t, t, x, y, 1f); send(MotionEvent.ACTION_UP, t, t, x, y, 0f); }
                else if (q[0].equals("swipe")) {
                    float x1 = Float.parseFloat(q[1]), y1 = Float.parseFloat(q[2]), x2 = Float.parseFloat(q[3]), y2 = Float.parseFloat(q[4]); long ms = Long.parseLong(q[5]), now = t;
                    send(MotionEvent.ACTION_DOWN, t, t, x1, y1, 1f);
                    while (now < t + ms) { float k = (float) (now - t) / ms; send(MotionEvent.ACTION_MOVE, t, now, x1 + (x2 - x1) * k, y1 + (y2 - y1) * k, 1f); now = SystemClock.uptimeMillis(); }
                    send(MotionEvent.ACTION_UP, t, now, x2, y2, 0f);
                } else if (!q[0].equals("ping")) throw new Exception("?");
                System.out.println("ok");
            } catch (Throwable e) { System.out.println("err " + e); }
            System.out.flush();
        }
    }
}
