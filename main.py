import os
import time
import subprocess
import speech_recognition as sr
from gtts import gTTS
from google import genai

# 1. जेमिनी API सेटअप
GEMINI_API_KEY = "AQ.Ab8RN6JyN35mp6Mk3SriXQOxsyKv-RyRori13iA5SmL6GJex5Q"
client = genai.Client(api_key=GEMINI_API_KEY)


def speak(text):
    print(f"Jarvis: {text}")
    try:
        tts = gTTS(text=text, lang="hi")
        filename = "jarvis_voice.mp3"
        tts.save(filename)

        # MPV प्लेयर का उपयोग करके ऑडियो चलाएं
        subprocess.run(
            ["mpv", filename], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )
        if os.path.exists(filename):
            os.remove(filename)
    except Exception as e:
        print(f"Audio Error: {e}")


def listen():
    recognizer = sr.Recognizer()
    os.system("rm -f audio.wav")
    os.system("termux-microphone-record -r 16000 -c 1 -f audio.wav")
    time.sleep(5)
    os.system("termux-microphone-record -q")
    os.system("ffmpeg -y -i audio.wav -ar 16000 -ac 1 clean.wav")
    with sr.AudioFile("clean.wav") as source:
        audio = recognizer.record(source)
        try:

            query = recognizer.recognize_google(audio)
            return query.lower()
        except Exception:

            return ""
def control_phone(command):
    # टॉर्च
    if (
        "टॉर्च चालू" in command
        or "flashlight on" in command
        or "लाइट जलाओ" in command
    ):
        os.system("termux-torch on")
        speak("टॉर्च चालू कर दी गई है।")
        return True
    elif (
        "टॉर्च बंद" in command
        or "flashlight off" in command
        or "लाइट बंद" in command
    ):
        os.system("termux-torch off")
        speak("टॉर्च बंद कर दी गई है।")
        return True

    # बैटरी स्टेटस
    elif "बैटरी" in command or "battery" in command:
        try:
            status = subprocess.check_output(["termux-battery-status"]).decode("utf-8")
            import json

            data = json.loads(status)
            speak(f"फोन की बैटरी {data['percentage']} प्रतिशत है।")
        except Exception:
            speak("बैटरी की जानकारी नहीं मिल पा रही है।")
        return True

    # वाइब्रेट
    elif "वाइब्रेट" in command or "vibrate" in command:
        os.system("termux-vibrate -d 1000")
        speak("फ़ोन वाइब्रेट किया गया।")
        return True

    # कॉल करना
    elif "कॉल" in command or "call" in command:
        digits = "".join(filter(str.isdigit, command))
        if len(digits) >= 10:
            os.system(f"termux-telephony-call {digits}")
            speak(f"{digits} पर कॉल लगाया जा रहा है।")
        else:
            speak("कृपया पूरा 10 अंकों का नंबर बोलें।")
        return True

    # ऐप्स खोलना
    elif "यूट्यूब" in command or "youtube" in command:
        os.system(
            "am start -a android.intent.action.VIEW -d https://www.youtube.com"
        )
        speak("यूट्यूब खोल रहा हूँ।")
        return True
    elif "व्हाट्सएप" in command or "whatsapp" in command:
        os.system("monkey -p com.whatsapp -c android.intent.category.LAUNCHER 1")
        speak("व्हाट्सएप खोल रहा हूँ।")
        return True

    return False


def ask_ai(prompt):
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=f"तुम Jarvis हो। संक्षिप्त और स्मार्ट हिंदी में जवाब दो: {prompt}",
        )
        return response.text.replace("*", "")
    except Exception as e:
        return f"AI से जुड़ने में समस्या आ रही है: {e}"


if __name__ == "__main__":
    speak("सिस्टम ऑनलाइन है। मैं जार्विस हूँ, बताइए क्या सेवा करूँ?")

    while True:
        user_command = listen()
        if not user_command:
            continue

        if (
            "बंद हो जाओ" in user_command
            or "exit" in user_command
            or "stop" in user_command
        ):
            speak("अलविदा, सिस्टम बंद कर रहा हूँ।")
            break

        handled = control_phone(user_command)

        if not handled:
            ai_reply = ask_ai(user_command)
            speak(ai_reply)
