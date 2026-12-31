p = "app/src/main/java/com/azam/myra/MainActivity.java"
c = open(p).read()

def badlo(a, b):
    global c
    assert a in c, a
    c = c.replace(a, b)

badlo("void listen() {", r'''volatile int turn = 0;
void listen() {
  final int my = ++turn;
  js("state('Boliye...')");
  new Thread(() -> {
    ByteArrayOutputStream all = new ByteArrayOutputStream();
    android.media.AudioRecord r = null;
    int loud = 0, quiet = 0;
    try {
      int size = Math.max(android.media.AudioRecord.getMinBufferSize(16000, 16, 2), 6400);
      r = new android.media.AudioRecord(6, 16000, 16, 2, size);
      r.startRecording();
      byte[] buf = new byte[3200];
      double low = 100000;
      for (int k = 0; k < 300 && on && my == turn; k++) {
        int n = r.read(buf, 0, buf.length);
        if (n <= 0) break;
        all.write(buf, 0, n);
        double sum = 0;
        for (int j = 0; j + 1 < n; j += 2) {
          short v = (short) ((buf[j] & 255) | (buf[j + 1] << 8));
          sum += (double) v * v;
        }
        double level = Math.sqrt(sum / (n / 2));
        low = Math.min(low, level);
        if (level > Math.max(120, low * 2)) { loud++; quiet = 0; } else quiet++;
        if (loud >= 3 && quiet >= 15) break;
        if (loud < 3 && k >= 80) break;
      }
    } catch (Exception e) {
      runOnUiThread(() -> { on = false; js("state('Mic nahi khula')"); });
      return;
    } finally {
      if (r != null) r.release();
    }
    if (!on || my != turn) return;
    if (loud < 3) {
      runOnUiThread(() -> {
        if (++miss < 3) listen();
        else { on = false; js("state('Mic band. Kuch sunai nahi diya')"); }
      });
      return;
    }
    miss = 0;
    js("state('Soch rahi hoon...')");
    think("AUDIO:" + android.util.Base64.encodeToString(wav(all.toByteArray()), 2));
  }).start();
}

byte[] wav(byte[] d) {
  java.nio.ByteBuffer b = java.nio.ByteBuffer.allocate(44 + d.length).order(java.nio.ByteOrder.LITTLE_ENDIAN);
  b.put("RIFF".getBytes()).putInt(36 + d.length).put("WAVEfmt ".getBytes()).putInt(16);
  b.putShort((short) 1).putShort((short) 1).putInt(16000).putInt(32000);
  b.putShort((short) 2).putShort((short) 16).put("data".getBytes()).putInt(d.length).put(d);
  return b.array();
}

void oldListen() {''')

badlo("ear.cancel(); voice.stop();", "voice.stop();")
badlo('new JSONObject().put("text", q)',
      'q.startsWith("AUDIO:") ? new JSONObject().put("inline_data", new JSONObject().put("mime_type", "audio/wav").put("data", q.substring(6))) : new JSONObject().put("text", q)')
open(p, "w").write(c)
c = open(p).read()
badlo("quiet >= 15", "quiet >= 8")
open(p, "w").write(c)
