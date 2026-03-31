import subprocess, threading, time
import numpy as np

CLAP_THRESHOLD = 0.6
CLAP_COOLDOWN  = 2.0
SAMPLE_RATE    = 44100
BLOCK_SIZE     = 1024
TRIGGER_PHRASE = "daddy's home"
YOUTUBE_URL    = "https://youtu.be/pAgnJDJN4VA?si=c8X-1aUXuzF0_3fI&t=8"

last_trigger = 0
triggered    = False

def set_brightness():
    script = """tell application "System Events"
    repeat 16 times
        key code 145
        delay 0.02
    end repeat
    repeat 12 times
        key code 144
        delay 0.02
    end repeat
end tell"""
    subprocess.run(["osascript", "-e", script], capture_output=True)

def do_the_thing():
    global triggered
    if triggered:
        return
    triggered = True
    print("🎸 DADDY'S HOME — launching...")
    threading.Thread(target=set_brightness, daemon=True).start()
    subprocess.Popen(["open", "-a", "Claude"])
    subprocess.Popen(["open", "-a", "Brave Browser", YOUTUBE_URL])
    time.sleep(3)
    triggered = False

def clap_listener():
    global last_trigger
    import sounddevice as sd
    def callback(indata, frames, time_info, status):
        global last_trigger
        volume = np.linalg.norm(indata) / np.sqrt(len(indata))
        if volume > CLAP_THRESHOLD:
            now = time.time()
            if now - last_trigger > CLAP_COOLDOWN:
                last_trigger = now
                print(f"👏 Clap detected (vol={volume:.2f})")
                threading.Thread(target=do_the_thing, daemon=True).start()
    print("👂 Listening for claps...")
    with sd.InputStream(callback=callback, channels=1, samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE):
        while True:
            time.sleep(0.1)

def voice_listener():
    import speech_recognition as sr
    r = sr.Recognizer()
    r.energy_threshold = 300
    r.dynamic_energy_threshold = True
    print(f"🎤 Listening for \"{TRIGGER_PHRASE}\"...")
    with sr.Microphone() as source:
        r.adjust_for_ambient_noise(source, duration=1)
        while True:
            try:
                audio = r.listen(source, timeout=5, phrase_time_limit=4)
                text = r.recognize_google(audio).lower()
                print(f"   heard: {text}")
                if TRIGGER_PHRASE in text:
                    print("🗣️  Phrase detected!")
                    threading.Thread(target=do_the_thing, daemon=True).start()
            except (sr.WaitTimeoutError, sr.UnknownValueError):
                pass
            except sr.RequestError as e:
                print(f"   Speech API error: {e}")
                time.sleep(2)

if __name__ == "__main__":
    print("=" * 48)
    print("  daddy's home — ready")
    print("  Trigger : clap loud  OR  say \"daddy's home\"")
    print("  Stop    : type 'q' + Enter")
    print("=" * 48)
    threading.Thread(target=clap_listener, daemon=True).start()
    threading.Thread(target=voice_listener, daemon=True).start()
    try:
        while True:
            cmd = input()
            if cmd.strip().lower() == "q":
                print("👋 Stopped.")
                break
    except KeyboardInterrupt:
        print("\n👋 Stopped.")
