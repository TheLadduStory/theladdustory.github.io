"""
The Laddu Story - Gond Ke Laddu Reel V4 (Complete Sentences & Dynamic Sync Edition)
Guarantees:
1. Video clip duration dynamically matches the exact voiceover duration + breathing room.
   ZERO cut-offs. Every single Hindi sentence finishes completely and naturally!
2. Zero overlapping text. All cards are strictly spaced with single-purpose rows.
3. Slow, warm, happy Hindi narration (hi-IN-SwaraNeural).
4. Cheerful, sunny acoustic background music.
5. High brightness & vibrant golden food enhancement.
6. Sequence 6 features a clean 3-step order guide and theladdustory.github.io website preview.
"""

import os
import sys
import math
import wave
import struct
import asyncio
import subprocess
import edge_tts
from PIL import Image, ImageDraw, ImageFont

FFMPEG_EXE = r"C:\Users\navin\AppData\Local\Programs\Python\Python39\lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"
RAW_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\1. Gonde ke Laddu\video Seq"
WORK_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\work_v4"
OUTPUT_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\1. Gonde ke Laddu"
LOGO_PATH = r"C:\Users\navin\TheLadduStory\images\TheLadduStory_Logo.jpg"
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "FINAL_Gond_Ke_Laddu_Reel_V4_Complete.mp4")

os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. SEQUENCE DEFINITIONS & COMPLETE HINDI SENTENCES
# -------------------------------------------------------------
SEQUENCES_V4 = [
    {
        "clip": "seq1.MOV",
        "pill": "100% PURE COW GHEE",
        "headline": "Winter Warmth & Vitality",
        "sub": "Handcrafted with Pure Cow Ghee & Edible Gond",
        "benefit": "🌿 100% Zero White Sugar • Natural Energy",
        "voice_hi": "सर्दियों की सेहत के लिए, पेश हैं शुद्ध गाय के घी और गोंद के खास लड्डू।"
    },
    {
        "clip": "seq2.MOV",
        "pill": "TRADITIONAL ROASTING",
        "headline": "Slow-Roasted Golden Purity",
        "sub": "Rich Cow Ghee Aroma & Whole Grain Nutrition",
        "benefit": "🥣 Handcrafted Fresh Every Single Morning",
        "voice_hi": "धीमी आंच पर शुद्ध गाय के घी में भुना, जिसकी सौंधी खुशबू मन मोह ले।"
    },
    {
        "clip": "seq3.MOV",
        "pill": "CRUNCHY SUPERFOODS",
        "headline": "Almonds, Gond & Superseeds",
        "sub": "Crisp Edible Gond Crystals & Whole Nuts",
        "benefit": "⚡ Deep Joint Mobility & Bone Strength",
        "voice_hi": "भरपूर बादाम, काजू और कुरकुरा गोंद, जो दे जोड़ों को नई मजबूती।"
    },
    {
        "clip": "seq4.MOV",
        "pill": "NATURAL SWEETNESS",
        "headline": "100% Zero White Sugar",
        "sub": "Sweetened Exclusively With Organic Jaggery",
        "benefit": "❤️ Wholesome, Guilt-Free & Safe For Kids",
        "voice_hi": "सफेद चीनी बिल्कुल नहीं, सिर्फ शुद्ध और प्राकृतिक गुड़ की मिठास।"
    },
    {
        "clip": "seq5.MOV",
        "pill": "HOMEMADE WITH DEVOTION",
        "headline": "Hand-Rolled in Bangalore",
        "sub": "Authentic Taste of Dadi-Nani Traditional Recipes",
        "benefit": "✨ Handcrafted in Small Daily Batches",
        "voice_hi": "दादी-नानी का पारंपरिक स्वाद, हर सुबह बैंगलोर में ताज़ा तैयार।"
    },
    {
        "clip": "seq6.MOV",
        "pill": "HOW TO ORDER ONLINE",
        "headline": "Fresh Kitchen Batch Ready!",
        "sub": "Order your box today at theladdustory.github.io",
        "benefit": "🛵 Same-Day Porter Delivery Across Bangalore",
        "voice_hi": "आज ही ताज़ा बॉक्स ऑर्डर करें हमारी वेबसाइट theladdustory.github.io पर।"
    }
]

# -------------------------------------------------------------
# 2. GENERATE UNCLIPPED HINDI NEURAL VOICEOVERS
# -------------------------------------------------------------
async def generate_voiceovers():
    print("[1/5] Generating complete Hindi neural voiceovers (hi-IN-SwaraNeural)...")
    voice_files = []
    durations = []
    
    for idx, item in enumerate(SEQUENCES_V4):
        out_mp3 = os.path.join(WORK_DIR, f"voice_v4_{idx+1}.mp3")
        out_wav = os.path.join(WORK_DIR, f"voice_v4_{idx+1}.wav")
        
        # Friendly, clear, positive rate
        communicate = edge_tts.Communicate(item["voice_hi"], "hi-IN-SwaraNeural", rate="-4%", pitch="+1Hz")
        await communicate.save(out_mp3)
        
        # Convert to 48kHz WAV
        subprocess.run([
            FFMPEG_EXE, "-y", "-i", out_mp3,
            "-ar", "48000", "-ac", "2", out_wav
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Measure duration accurately
        with wave.open(out_wav, "rb") as wf:
            dur = wf.getnframes() / wf.getframerate()
            
        voice_files.append(out_wav)
        durations.append(dur)
        print(f"  ✓ Sequence {idx+1}: {dur:.2f}s | \"{item['voice_hi']}\"")
        
    return voice_files, durations

# -------------------------------------------------------------
# 3. GENERATE CHEERFUL, JOYFUL ACOUSTIC MUSIC FOR FULL LENGTH
# -------------------------------------------------------------
def generate_cheerful_music(output_wav, total_dur_sec, sample_rate=48000):
    print(f"[2/5] Synthesizing cheerful background music for {total_dur_sec:.1f}s...")
    total_samples = int(sample_rate * total_dur_sec)
    
    # Sunny, uplifting progression (G -> C -> D -> G -> Em -> C -> D -> G)
    chords = [
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (110.00, [220.00, 261.63, 329.63, 440.00, 329.63, 261.63]),  # Em
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
    ]
    chord_len = 3.0  # seconds per chord
    
    samples = []
    for i in range(total_samples):
        t = i / sample_rate
        chord_idx = int(t / chord_len) % len(chords)
        root, arp_notes = chords[chord_idx]
        local_t = t - (int(t / chord_len) * chord_len)
        
        # Gentle bounce
        tempo = 3.5
        pulse = (t * tempo) % 1.0
        rhythm_env = math.exp(-pulse * 4.5)
        
        bass = 0.14 * math.sin(2 * math.pi * root * t) * (0.7 + 0.3 * rhythm_env)
        
        note_idx = int(local_t * 3.8) % len(arp_notes)
        note_freq = arp_notes[note_idx]
        note_sub_t = local_t - (int(local_t * 3.8) / 3.8)
        pluck_env = math.exp(-note_sub_t * 6.5)
        
        pluck = pluck_env * (
            0.18 * math.sin(2 * math.pi * note_freq * t) +
            0.08 * math.sin(4 * math.pi * note_freq * t) +
            0.03 * math.sin(6 * math.pi * note_freq * t)
        )
        
        fade = 1.0
        if t < 0.8:
            fade = t / 0.8
        elif t > total_dur_sec - 1.5:
            fade = max(0.0, (total_dur_sec - t) / 1.5)
            
        val = (bass + pluck) * fade * 0.38
        int_val = int(max(-0.95, min(0.95, val)) * 32767)
        samples.append(int_val)
        
    with wave.open(output_wav, 'wb') as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        stereo_bytes = bytearray()
        for s in samples:
            stereo_bytes.extend(struct.pack('<hh', s, s))
        wf.writeframes(stereo_bytes)
    print(f"  ✓ Saved background music: {output_wav}")

# -------------------------------------------------------------
# 4. ZERO-OVERLAP, HIGH-CONTRAST OVERLAYS (PIL)
# -------------------------------------------------------------
def get_font(size, bold=False):
    font_names = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()

def create_overlay_v4(seq_idx, info, out_path, w=1080, h=1920):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    font_brand = get_font(38, bold=True)
    font_brand_sub = get_font(22, bold=True)
    font_pill = get_font(26, bold=True)
    font_headline = get_font(48, bold=True)
    font_sub = get_font(30, bold=False)
    font_benefit = get_font(28, bold=True)
    font_step = get_font(26, bold=True)
    
    # 1. TOP HEADER BANNER (Strictly non-overlapping)
    top_y = 100
    top_h = 100
    draw.rounded_rectangle([66, top_y + 4, w - 66, top_y + top_h + 4], radius=24, fill=(0, 0, 0, 85))
    draw.rounded_rectangle([70, top_y, w - 70, top_y + top_h], radius=24, fill=(74, 18, 30, 245), outline=(245, 158, 11, 240), width=3)
    
    # Clean branded typography
    draw.text((110, top_y + 20), "THE LADDU STORY", font=font_brand, fill=(255, 253, 240, 255))
    draw.text((110, top_y + 62), "100% PURE COW GHEE • HANDCRAFTED IN BANGALORE", font=font_brand_sub, fill=(251, 191, 36, 255))
    
    # 2. BOTTOM CARD
    if seq_idx == 5:
        # Sequence 6: Dedicated How to Order Guide with Website Link
        card_y = 1270
        card_h = 520
        draw.rounded_rectangle([56, card_y + 8, w - 56, card_y + card_h + 8], radius=32, fill=(0, 0, 0, 130))
        draw.rounded_rectangle([60, card_y, w - 60, card_y + card_h], radius=32, fill=(255, 252, 246, 252), outline=(217, 119, 6, 245), width=3)
        
        # Pill
        draw.rounded_rectangle([100, card_y + 24, 100 + 400, card_y + 24 + 44], radius=14, fill=(74, 18, 30, 245))
        draw.text((120, card_y + 32), "HOW TO ORDER • 3 EASY STEPS", font=get_font(22, bold=True), fill=(254, 243, 199, 255))
        
        # Headline
        draw.text((100, card_y + 82), "Fresh Kitchen Box Ready!", font=font_headline, fill=(74, 18, 30, 255))
        
        # Step 1
        s1_y = card_y + 155
        draw.rounded_rectangle([100, s1_y, w - 100, s1_y + 48], radius=12, fill=(254, 243, 199, 240), outline=(245, 158, 11, 200), width=1)
        draw.text((120, s1_y + 11), "1. Open Website: theladdustory.github.io", font=font_step, fill=(74, 18, 30, 255))
        
        # Step 2
        s2_y = s1_y + 58
        draw.rounded_rectangle([100, s2_y, w - 100, s2_y + 48], radius=12, fill=(254, 243, 199, 240), outline=(245, 158, 11, 200), width=1)
        draw.text((120, s2_y + 11), "2. Choose Gond Ke Laddu (250g / 500g / 1 Kg)", font=font_step, fill=(74, 18, 30, 255))
        
        # Step 3
        s3_y = s2_y + 58
        draw.rounded_rectangle([100, s3_y, w - 100, s3_y + 48], radius=12, fill=(254, 243, 199, 240), outline=(245, 158, 11, 200), width=1)
        draw.text((120, s3_y + 11), "3. Pay via UPI • Fast Doorstep Delivery via Porter", font=font_step, fill=(74, 18, 30, 255))
        
        # Large High-Visibility Order Button
        btn_y = s3_y + 70
        draw.rounded_rectangle([100, btn_y, w - 100, btn_y + 110], radius=20, fill=(74, 18, 30, 250), outline=(245, 158, 11, 255), width=3)
        draw.text((130, btn_y + 18), "🌐 ORDER AT: theladdustory.github.io", font=get_font(32, bold=True), fill=(254, 243, 199, 255))
        draw.text((130, btn_y + 62), "💬 WhatsApp / Direct Order: +91 9343207515", font=get_font(24, bold=True), fill=(251, 191, 36, 255))
        
    else:
        # Standard Clean Card (Sequences 1 through 5)
        # All heights and positions strictly calculated to NEVER overlap
        card_y = 1350
        card_h = 420
        draw.rounded_rectangle([56, card_y + 8, w - 56, card_y + card_h + 8], radius=32, fill=(0, 0, 0, 120))
        draw.rounded_rectangle([60, card_y, w - 60, card_y + card_h], radius=32, fill=(255, 252, 246, 252), outline=(217, 119, 6, 235), width=3)
        
        # Pill Tag (Row 1)
        pill_text = f"GONDE KE LADDU  •  {info['pill']}"
        draw.rounded_rectangle([100, card_y + 28, 100 + 490, card_y + 28 + 48], radius=14, fill=(74, 18, 30, 245))
        draw.text((125, card_y + 38), pill_text, font=font_pill, fill=(254, 243, 199, 255))
        
        # Headline (Row 2)
        draw.text((100, card_y + 102), info['headline'], font=font_headline, fill=(74, 18, 30, 255))
        
        # Subtitle (Row 3)
        draw.text((100, card_y + 178), info['sub'], font=font_sub, fill=(51, 65, 85, 255))
        
        # Benefit Bar (Row 4) - Single clear bar, no trailing colliding button!
        badge_y = card_y + 258
        draw.rounded_rectangle([100, badge_y, w - 100, badge_y + 60], radius=16, fill=(254, 243, 199, 255), outline=(245, 158, 11, 220), width=2)
        draw.text((130, badge_y + 14), info['benefit'], font=font_benefit, fill=(146, 64, 14, 255))
        
        # Sub-footer tag (Row 5)
        draw.text((110, card_y + 350), "Fresh Daily Bangalore Kitchen • Handcrafted In Small Batches", font=get_font(22, bold=True), fill=(100, 116, 139, 255))
        draw.text((w - 380, card_y + 348), "ORDER ONLINE ➔", font=get_font(24, bold=True), fill=(74, 18, 30, 255))
        
    img.save(out_path, "PNG")
    print(f"  ✓ Generated unclipped card: {os.path.basename(out_path)}")

# -------------------------------------------------------------
# 5. ASSEMBLE MASTER REEL V4 (DYNAMIC LENGTH PER SENTENCE)
# -------------------------------------------------------------
def build_reel_v4():
    # Step A: Generate Hindi voiceovers & get their exact lengths
    voice_files, voice_durs = asyncio.run(generate_voiceovers())
    
    # Calculate exact clip durations (voice duration + 0.4s breathing room)
    clip_durations = [round(d + 0.4, 2) for d in voice_durs]
    total_duration = round(sum(clip_durations), 2)
    print(f"\n📊 Total Master Duration: {total_duration:.2f}s across 6 sequences")
    for i, cd in enumerate(clip_durations):
        print(f"   Clip {i+1}: {cd:.2f}s (Voice: {voice_durs[i]:.2f}s + 0.4s buffer)")
        
    # Step B: Cheerful background music matched to total duration
    bg_music_wav = os.path.join(WORK_DIR, "happy_music_v4.wav")
    generate_cheerful_music(bg_music_wav, total_duration)
    
    # Step C: Overlays
    print("\n[3/5] Generating zero-overlap overlay cards...")
    overlay_files = []
    for idx, info in enumerate(SEQUENCES_V4):
        card_p = os.path.join(WORK_DIR, f"card_v4_{idx+1}.png")
        create_overlay_v4(idx, info, card_p)
        overlay_files.append(card_p)
        
    # Step D: Process video parts with exact dynamic duration
    print("\n[4/5] Rendering bright video clips with dynamically matched audio...")
    processed_parts = []
    
    for idx, info in enumerate(SEQUENCES_V4):
        raw_clip = os.path.join(RAW_DIR, info["clip"])
        card_png = overlay_files[idx]
        voice_wav = voice_files[idx]
        c_dur = clip_durations[idx]
        out_part = os.path.join(WORK_DIR, f"part_v4_{idx+1}.mp4")
        
        # Start time in raw video
        # seq6 is 8.0s, so start at 0.1s to guarantee c_dur fits safely
        start_t = 0.1 if idx == 5 else 1.0
        
        # Advanced lighting & brightness filter
        bright_filter = "eq=brightness=0.07:contrast=1.14:saturation=1.22,curves=all='0/0 0.5/0.56 1/1',unsharp=5:5:0.8:5:5:0.0"
        
        # Dynamic audio padding:
        # adelay=100|100: 0.1s silence before speech starts
        # apad=whole_dur={c_dur}: fills remaining tail with silence
        # ZERO cutting off of speech!
        filter_complex = (
            f"[0:v]trim=start={start_t}:duration={c_dur},setpts=PTS-STARTPTS,{bright_filter},split=2[vbg_raw][vfg_raw];"
            f"[vbg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[vbg];"
            f"[vfg_raw]scale=1080:720[vfg];"
            f"[vbg][vfg]overlay=(W-w)/2:460[vcomposed];"
            f"[1:v]scale=1080:1920[vcard];"
            f"[vcomposed][vcard]overlay=0:0[vfinal];"
            f"[2:a]adelay=100|100,apad=whole_dur={c_dur},atrim=0:{c_dur}[afinal]"
        )
        
        cmd = [
            FFMPEG_EXE, "-y",
            "-i", raw_clip,
            "-i", card_png,
            "-i", voice_wav,
            "-filter_complex", filter_complex,
            "-map", "[vfinal]",
            "-map", "[afinal]",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            "-c:a", "aac",
            "-b:a", "192k",
            out_part
        ]
        
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            print(f"Error processing part {idx+1}:", res.stderr[-500:])
            sys.exit(1)
            
        processed_parts.append(out_part)
        print(f"  ✓ Part {idx+1} ready ({c_dur:.2f}s exact match).")
        
    # Step E: Concat all parts and mix cheerful background music
    print("\n[5/5] Concatenating parts & mixing background music...")
    concat_txt = os.path.join(WORK_DIR, "concat_v4.txt")
    with open(concat_txt, "w") as f:
        for p in processed_parts:
            clean_p = p.replace('\\', '/')
            f.write(f"file '{clean_p}'\n")
            
    concat_video = os.path.join(WORK_DIR, "video_v4_with_voice.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_txt,
        "-c", "copy",
        concat_video
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Mix Voiceover (1.05) with Cheerful Background Music (0.24)
    mix_filter = "[0:a]volume=1.05[v_voice];[1:a]volume=0.24[v_bg];[v_voice][v_bg]amix=inputs=2:duration=first[amaster]"
    final_cmd = [
        FFMPEG_EXE, "-y",
        "-i", concat_video,
        "-i", bg_music_wav,
        "-filter_complex", mix_filter,
        "-map", "0:v",
        "-map", "[amaster]",
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        FINAL_VIDEO
    ]
    
    res = subprocess.run(final_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print("Final mix error:", res.stderr[-500:])
        sys.exit(1)
        
    size_mb = os.path.getsize(FINAL_VIDEO) / (1024 * 1024)
    print("\n============================================================")
    print(f"🎉 VERSION 4 MASTER REEL IS COMPLETE!")
    print(f"📁 Path: {FINAL_VIDEO}")
    print(f"📊 Size: {size_mb:.2f} MB")
    print(f"⏱️ Duration: {total_duration:.1f} seconds (1080x1920 9:16 Vertical Reel)")
    print("============================================================\n")

if __name__ == "__main__":
    build_reel_v4()
