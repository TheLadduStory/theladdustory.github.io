import asyncio
import os
import subprocess
import edge_tts

sentences = [
    "सर्दियों की सेहत के लिए, पेश हैं शुद्ध गाय के घी और गोंद के खास लड्डू।",
    "धीमी आंच पर शुद्ध गाय के घी में भुना, जिसकी सौंधी खुशबू मन मोह ले।",
    "भरपूर बादाम, काजू और कुरकुरा गोंद, जो दे जोड़ों को नई मजबूती।",
    "सफेद चीनी बिल्कुल नहीं, सिर्फ शुद्ध और प्राकृतिक गुड़ की मिठास।",
    "दादी-नानी का पारंपरिक स्वाद, हर सुबह बैंगलोर में ताज़ा तैयार।",
    "आज ही ताज़ा बॉक्स ऑर्डर करें हमारी वेबसाइट theladdustory.github.io पर।"
]

ffmpeg = r"C:\Users\navin\AppData\Local\Programs\Python\Python39\lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"

async def check():
    for i, s in enumerate(sentences):
        mp3 = f"test_{i+1}.mp3"
        comm = edge_tts.Communicate(s, "hi-IN-SwaraNeural", rate="-4%", pitch="+1Hz")
        await comm.save(mp3)
        res = subprocess.run([ffmpeg, "-i", mp3], stderr=subprocess.PIPE, text=True)
        for line in res.stderr.splitlines():
            if "Duration" in line:
                dur_str = line.split("Duration:")[1].split(",")[0].strip()
                h, m, sec = dur_str.split(":")
                total_s = float(h)*3600 + float(m)*60 + float(sec)
                print(f"Sentence {i+1}: {total_s:.2f}s -> {s}")
        if os.path.exists(mp3):
            os.remove(mp3)

if __name__ == "__main__":
    asyncio.run(check())
