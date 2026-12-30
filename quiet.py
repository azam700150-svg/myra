p = "app/src/main/java/com/azam/myra/MainActivity.java"
c = open(p).read()

def badlo(a, b):
    global c
    assert a in c, a
    c = c.replace(a, b)

badlo("void listen() {", '''void quiet(boolean q) {
  android.media.AudioManager am = (android.media.AudioManager) getSystemService("audio");
  for (int s : new int[]{1, 3})
    try { am.adjustStreamVolume(s, q ? -100 : 100, 0); } catch (Exception e) {}
}
void listen() {''')
badlo("ear.startListening(i);", "quiet(true); ear.startListening(i);")
badlo('runOnUiThread(() -> voice.speak(out, TextToSpeech.QUEUE_FLUSH, null, "a"));',
      'runOnUiThread(() -> { quiet(false); voice.speak(out, TextToSpeech.QUEUE_FLUSH, null, "a"); });')
badlo("else { on = false; js(", "else { on = false; web.postDelayed(() -> quiet(false), 600); js(")
badlo("else { ear.cancel(); ", "else { ear.cancel(); web.postDelayed(() -> quiet(false), 600); ")
badlo("super.onStop(); on = false;", "super.onStop(); quiet(false); on = false;")
open(p, "w").write(c)
