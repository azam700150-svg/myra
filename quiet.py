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
c = open(p).read()
badlo("void think(String q) {", r'''protected void onNewIntent(Intent i) { super.onNewIntent(i); setIntent(i); announce(i); }

void announce(Intent i) {
  String who = i.getStringExtra("caller");
  if (who == null || !CallReceiver.ringing) return;
  i.removeExtra("caller");
  if (android.os.Build.VERSION.SDK_INT >= 27) { setShowWhenLocked(true); setTurnScreenOn(true); }
  turn++; voice.stop();
  android.media.AudioManager am = (android.media.AudioManager) getSystemService("audio");
  for (int k = 0; k < 5; k++) try { am.adjustStreamVolume(2, -1, 0); } catch (Exception e) {}
  on = true; miss = 0;
  String s = "Boss, " + who + " ka call aa raha hai. Uthaun ya kaat dun?";
  js("say(" + JSONObject.quote(s) + ",'khush')");
  web.postDelayed(() -> voice.speak(s, TextToSpeech.QUEUE_FLUSH, null, "a"), 1200);
}

String callReply(String a) {
  android.telecom.TelecomManager t = (android.telecom.TelecomManager) getSystemService("telecom");
  try {
    if (a.contains("[answer]")) { t.acceptRingingCall(); on = false; CallReceiver.ringing = false; return "Call utha rahi hoon"; }
    if (a.contains("[reject]") && android.os.Build.VERSION.SDK_INT >= 28 && t.endCall()) { on = false; CallReceiver.ringing = false; return "Call kaat di"; }
  } catch (SecurityException e) { return "Call ki ijazat nahi hai"; }
  return "Uthao ya kaat do boliye";
}

void think(String q) {''')
badlo("String command(String a) {", "String command(String a) {\n if (CallReceiver.ringing) return callReply(a);")
badlo("JSONObject d = new JSONObject()", 'if (CallReceiver.ringing) rule = "Phone baj raha hai. User call uthane ko kahe to sirf [answer], kaatne ko kahe to sirf [reject], warna sirf [none] likho."; JSONObject d = new JSONObject()')
badlo("k < 300 &&", "k < (CallReceiver.ringing ? 35 : 300) &&")
badlo("ear.setRecognitionListener(", "web.postDelayed(() -> announce(getIntent()), 500);\n ear.setRecognitionListener(")
badlo('"android.permission.READ_CONTACTS"}', '"android.permission.READ_CONTACTS", "android.permission.READ_PHONE_STATE", "android.permission.READ_CALL_LOG", "android.permission.ANSWER_PHONE_CALLS"}')
open(p, "w").write(c)

open(p.replace("MainActivity", "CallReceiver"), "w").write(r'''package com.azam.myra;
import android.content.*;
import android.net.Uri;

public class CallReceiver extends BroadcastReceiver {
  static volatile boolean ringing = false;
  public void onReceive(Context x, Intent i) {
    ringing = "RINGING".equals(i.getStringExtra("state"));
    String num = i.getStringExtra("incoming_number");
    if (!ringing || num == null) return;
    String name = "number " + num;
    try (android.database.Cursor r = x.getContentResolver().query(
        Uri.withAppendedPath(android.provider.ContactsContract.PhoneLookup.CONTENT_FILTER_URI, Uri.encode(num)),
        new String[]{"display_name"}, null, null, null)) {
      if (r != null && r.moveToFirst()) name = r.getString(0);
    } catch (Exception e) {}
    final String who = name;
    final PendingResult pr = goAsync();
    new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
      if (ringing) x.startActivity(new Intent(x, MainActivity.class).addFlags(Intent.FLAG_ACTIVITY_NEW_TASK).putExtra("caller", who));
      pr.finish();
    }, 1500);
  }
}
''')

c = open(x).read()
badlo("<queries>", '''<uses-permission android:name="android.permission.READ_PHONE_STATE"/>
<uses-permission android:name="android.permission.READ_CALL_LOG"/>
<uses-permission android:name="android.permission.ANSWER_PHONE_CALLS"/>
<uses-permission android:name="android.permission.SYSTEM_ALERT_WINDOW"/>
<queries>''')
badlo('android:name=".MainActivity"', 'android:name=".MainActivity" android:launchMode="singleTask"')
badlo("</application>", '<receiver android:name=".CallReceiver" android:exported="true"><intent-filter><action android:name="android.intent.action.PHONE_STATE"/></intent-filter></receiver></application>')
open(x, "w").write(c)
c = open(p).read()
call = 'startActivity(new Intent(Intent.ACTION_CALL, android.net.Uri.parse("tel:" + android.net.Uri.encode(%s))));'
old = call % "found.get(name)"
late = 'String num = found.get(name); web.postDelayed(() -> ' + (call % "num")[:-1] + ', 3000);'
badlo(late if late in c else old, 'String num = found.get(name); pending = () -> ' + call % "num")
badlo("void think(String q) {", "Runnable pending;\nvoid think(String q) {")
badlo("if (on) listen(); else js(", "if (pending != null) { Runnable run = pending; pending = null; run.run(); } else if (on) listen(); else js(")
badlo("on = !on; miss = 0;", "on = !on; miss = 0; pending = null;")
open(p, "w").write(c)
c = open(p).read()
badlo("String callName(String n) {", r'''List<String> words(String s) {
  List<String> w = new ArrayList<>(Arrays.asList(s.toLowerCase().split("[^\\p{L}\\p{M}\\p{N}]+")));
  w.removeAll(Arrays.asList("", "md", "mohd", "mohammad", "mohammed", "muhammad"));
  return w;
}

String callName(String n) {
  if (checkSelfPermission("android.permission.CALL_PHONE") != 0 || checkSelfPermission("android.permission.READ_CONTACTS") != 0)
    return "Pehle call aur contacts ki ijazat dijiye";
  List<String> want = words(n);
  if (want.isEmpty()) return "Poora naam boliye";
  try {
    LinkedHashMap<String, String> found = new LinkedHashMap<>(), exact = new LinkedHashMap<>();
    try (android.database.Cursor r = getContentResolver().query(android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_URI,
        new String[]{"display_name", "data1"}, null, null, null)) {
      while (r.moveToNext()) {
        String name = r.getString(0), num = r.getString(1);
        if (name == null || num == null) continue;
        List<String> have = words(name);
        if (have.containsAll(want)) found.put(name, num);
        if (have.equals(want)) exact.put(name, num);
      }
    }
    if (!exact.isEmpty()) found = exact;
    if (found.isEmpty()) return n + " naam ka contact nahi mila";
    if (found.size() > 1) return "Kai naam mile: " + String.join(", ", found.keySet()) + ". Kisko lagaun, poora naam boliye";
    String name = found.keySet().iterator().next(), num = found.get(name);
    pending = () -> startActivity(new Intent(Intent.ACTION_CALL, android.net.Uri.parse("tel:" + android.net.Uri.encode(num))));
    return name + " ko call laga rahi hoon";
  } catch (Exception e) { return "Call nahi lag payi"; }
}

String oldCall(String n) {''')
open(p, "w").write(c)
c = open(p).read()
badlo('if (want.isEmpty()) return "Poora naam boliye";', r'''if (want.isEmpty()) return "Poora naam boliye";
  try {
    LinkedHashMap<String, String> f = new LinkedHashMap<>();
    android.net.Uri u = android.net.Uri.withAppendedPath(android.provider.ContactsContract.CommonDataKinds.Phone.CONTENT_FILTER_URI, android.net.Uri.encode(String.join(" ", want)));
    try (android.database.Cursor cur = getContentResolver().query(u, new String[]{"display_name", "data1"}, null, null, null)) {
      while (cur.moveToNext()) f.put(cur.getString(0), cur.getString(1));
    }
    if (f.size() == 1) {
      String cn = f.keySet().iterator().next(), ph = f.get(cn);
      pending = () -> startActivity(new Intent(Intent.ACTION_CALL, android.net.Uri.parse("tel:" + android.net.Uri.encode(ph))));
      return cn + " ko call laga rahi hoon";
    }
  } catch (Exception e) {}''')
open(p, "w").write(c)
import re
c = open(p).read()
badlo('if (found.isEmpty()) return n + " naam ka contact nahi mila";', 'if (found.isEmpty()) return missing(n);')
badlo("String callName(String n) {", r'''String missing(String n) {
  int total = 0;
  List<String> near = new ArrayList<>(), w = words(n);
  String key = w.isEmpty() ? n.toLowerCase() : w.get(0);
  if (key.length() > 3) key = key.substring(0, 3);
  try (android.database.Cursor r = getContentResolver().query(android.provider.ContactsContract.Contacts.CONTENT_URI,
      new String[]{"display_name"}, null, null, null)) {
    while (r.moveToNext()) {
      String s = r.getString(0);
      if (s == null) continue;
      total++;
      if (near.size() < 4 && s.toLowerCase().contains(key)) near.add(s);
    }
  } catch (Exception e) {}
  return n + " nahi mila. Maine " + total + " contacts dekhe. Milte-julte: " + (near.isEmpty() ? "koi nahi" : String.join(", ", near));
}

String callName(String n) {''')
badlo("r.startRecording();", "if (android.media.audiofx.NoiseSuppressor.isAvailable()) { android.media.audiofx.NoiseSuppressor ns = android.media.audiofx.NoiseSuppressor.create(r.getAudioSessionId()); if (ns != null) ns.setEnabled(true); }\n      r.startRecording();")
c, count = re.subn(r"if \(level > .*?\) \{ loud\+\+;", "if (level > Math.max(250, low * 2.5)) { loud++;", c)
assert count == 1
open(p, "w").write(c)
