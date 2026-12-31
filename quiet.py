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
c = open(p).read()
badlo("void think(String q) {", r'''String command(String a) {
  java.util.regex.Matcher m = java.util.regex.Pattern.compile("\\[(open|call):([^\\]]+)\\]").matcher(a);
  if (!m.find()) return a;
  String v = m.group(2).trim();
  return m.group(1).equals("open") ? openApp(v.toLowerCase()) : callName(v);
}

String openApp(String n) {
  String k = n.contains("whatsapp") ? "com.whatsapp" : n.contains("facebook") ? "com.facebook.katana"
    : n.contains("insta") ? "com.instagram.android" : n.contains("youtube") ? "com.google.android.youtube" : null;
  Intent i = k == null ? null : getPackageManager().getLaunchIntentForPackage(k);
  if (i == null) return "Ye app nahi khol payi";
  try { startActivity(i); return n + " khol rahi hoon"; }
  catch (Exception e) { return "Ye app nahi khol payi"; }
}

String callName(String n) {
  if (checkSelfPermission("android.permission.CALL_PHONE") != 0 || checkSelfPermission("android.permission.READ_CONTACTS") != 0)
    return "Pehle call aur contacts ki ijazat dijiye";
  try {
    LinkedHashMap<String, String> found = new LinkedHashMap<>();
    android.net.Uri u = android.net.Uri.withAppendedPath(android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_FILTER_URI, android.net.Uri.encode(n));
    try (android.database.Cursor r = getContentResolver().query(u, new String[]{"display_name", "data1"}, null, null, null)) {
      while (r.moveToNext()) {
        if (r.getString(0).equalsIgnoreCase(n)) { found.clear(); found.put(r.getString(0), r.getString(1)); break; }
        found.put(r.getString(0), r.getString(1));
      }
    }
    if (found.isEmpty()) return n + " naam ka contact nahi mila";
    if (found.size() > 1) return "Kai naam mile: " + String.join(", ", found.keySet()) + ". Poore naam ke saath dobara boliye";
    String name = found.keySet().iterator().next();
    on = false;
    startActivity(new Intent(Intent.ACTION_CALL, android.net.Uri.parse("tel:" + android.net.Uri.encode(found.get(name)))));
    return name + " ko call laga rahi hoon";
  } catch (Exception e) { return "Call nahi lag payi"; }
}

void think(String q) {''')
badlo("final String out = a;", "final String out = command(a);")
badlo("Abhi tum phone ka koi kaam nahi kar sakti, kabhi mat kaho ki kar diya.",
      "App kholne ko kahe to sirf [open:whatsapp], [open:facebook], [open:instagram] ya [open:youtube] likho. Call lagane ko saaf kahe to sirf [call:naam] likho, naam English akshar mein. Phone ka aur koi kaam nahi kar sakti, kabhi mat kaho ki kar diya.")
badlo('new String[]{"android.permission.RECORD_AUDIO"}',
      'new String[]{"android.permission.RECORD_AUDIO", "android.permission.CALL_PHONE", "android.permission.READ_CONTACTS"}')
open(p, "w").write(c)

x = "app/src/main/AndroidManifest.xml"
c = open(x).read()
badlo("<queries>", '''<uses-permission android:name="android.permission.CALL_PHONE"/>
<uses-permission android:name="android.permission.READ_CONTACTS"/>
<queries>
<package android:name="com.whatsapp"/>
<package android:name="com.facebook.katana"/>
<package android:name="com.instagram.android"/>
<package android:name="com.google.android.youtube"/>''')
open(x, "w").write(c)
