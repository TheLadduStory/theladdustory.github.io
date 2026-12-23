"""
The Laddu Story - Gond Ke Laddu Reel V3 (Hindi Voiceover & Extended 30s Edition)
Features:
1. Slow, warm, happy Hindi narration (hi-IN-SwaraNeural) with full, natural sentences
2. Extended duration: exactly 30.0 seconds (~5.0 seconds per sequence)
3. Enhanced video lighting, brightness, and warm golden color grading
4. Ultra-clean typography with 100% complete and clear words
5. Sequence 6 Order Guide with website link, steps, and theladdustory.github.io preview
6. Happy, upbeat, feeling-good acoustic background music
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
WORK_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\work_v3"
OUTPUT_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\1. Gonde ke Laddu"
LOGO_PATH = r"C:\Users\navin\TheLadduStory\images\TheLadduStory_Logo.jpg"
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "FINAL_Gond_Ke_Laddu_Reel_V3_Hindi.mp4")

os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. SEQUENCE CONFIGURATION (HINDI VOICEOVER & 30s TIMELINE)
# -------------------------------------------------------------
SEQUENCES_V3 = [
    {
        "clip": "seq1.MOV",
        "pill": "100% PURE COW GHEE",
        "headline": "Winter Warmth & Vitality",
        "sub": "Handcrafted with 100% Pure Cow Ghee & Edible Gond",
        "benefit": "🌿 100% Zero White Sugar • Natural Energy",
        # Spoken slow in warm, affectionate Hindi:
        "voice_hi": "सर्दियों की सेहत और अंदरूनी ताकत के लिए, पेश हैं हमारे शुद्ध गाय के घी और गोंद के खास लड्डू।"
    },
    {
        "clip": "seq2.MOV",
        "pill": "TRADITIONAL ROASTING",
        "headline": "Slow-Roasted Golden Purity",
        "sub": "Rich Cow Ghee Aroma & Whole Grain Nutrition",
        "benefit": "🥣 Handcrafted Fresh Every Single Morning",
        "voice_hi": "धीमी आंच पर शुद्ध गाय के घी में सुनहरा भुना हुआ, जिसकी सौंधी खुशबू पूरे किचन को महका देती है।"
    },
    {
        "clip": "seq3.MOV",
        "pill": "CRUNCHY SUPERFOODS",
        "headline": "Almonds, Gond & Superseeds",
        "sub": "Crisp Edible Gond Crystals & Premium Whole Nuts",
        "benefit": "⚡ Deep Joint Mobility & Bone Strength",
        "voice_hi": "इसमें हैं भरपूर बादाम, कुरकुरा गोंद और मगज के बीज, जो आपकी हड्डियों और जोड़ों को भरपूर पोषण देते हैं।"
    },
    {
        "clip": "seq4.MOV",
        "pill": "NATURAL SWEETNESS",
        "headline": "100% Zero White Sugar",
        "sub": "Sweetened Exclusively With Organic Jaggery",
        "benefit": "❤️ Wholesome, Guilt-Free & Safe For Kids",
        "voice_hi": "सफेद चीनी बिल्कुल नहीं! इसे हमने सिर्फ शुद्ध और प्राकृतिक गुड़ की मिठास से तैयार किया है।"
    },
    {
        "clip": "seq5.MOV",
        "pill": "HOMEMADE WITH DEVOTION",
        "headline": "Hand-Rolled in Bangalore",
        "sub": "Authentic Taste of Dadi-Nani Traditional Recipes",
        "benefit": "✨ Handcrafted in Small Daily Batches",
        "voice_hi": "दादी-नानी के प्यार और पारंपरिक स्वाद के साथ, हर सुबह बैंगलोर में ताज़ा हाथ से बनाए जाते हैं।"
    },
    {
        "clip": "seq6.MOV",
        "pill": "ORDER ONLINE • EASY STEPS",
        "headline": "Order Fresh to Your Doorstep!",
        "sub": "Website: theladdustory.github.io • Call: 9343207515",
        "benefit": "🛵 Same-Day Porter Delivery Across Bangalore",
        "voice_hi": "आज ही ताज़ा बॉक्स मंगाने के लिए हमारी वेबसाइट theladdustory.github.io पर जाएं, और शुद्ध स्वाद का आनंद लें!"
    }
]

# -------------------------------------------------------------
# 2. GENERATE SLOW, HAPPY HINDI NEURAL VOICEOVERS
# -------------------------------------------------------------
async def generate_hindi_voiceovers():
    print("[1/5] Generating slow, warm Hindi neural voiceovers (hi-IN-SwaraNeural)...")
    voice_files = []
    for idx, item in enumerate(SEQUENCES_V3):
        out_mp3 = os.path.join(WORK_DIR, f"voice_hi_{idx+1}.mp3")
        out_wav = os.path.join(WORK_DIR, f"voice_hi_{idx+1}.wav")
        # Rate -10% ensures slow, relaxed, dignified pacing with clear articulation
        communicate = edge_tts.Communicate(item["voice_hi"], "hi-IN-SwaraNeural", rate="-10%", pitch="+1Hz")
        await communicate.save(out_mp3)
        # Convert to standard 48kHz WAV
        subprocess.run([
            FFMPEG_EXE, "-y", "-i", out_mp3,
            "-ar", "48000", "-ac", "2", out_wav
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        voice_files.append(out_wav)
        print(f"  ✓ Hindi Voice {idx+1} ready: \"{item['voice_hi'][:35]}...\"")
    return voice_files

# -------------------------------------------------------------
# 3. GENERATE CHEERFUL, HAPPY ACOUSTIC MUSIC (30 SECONDS)
# -------------------------------------------------------------
def generate_happy_acoustic_30s(output_wav, duration_sec=30.0, sample_rate=48000):
    print(f"[2/5] Synthesizing cheerful 30-second acoustic background music...")
    total_samples = int(sample_rate * duration_sec)
    
    # 12-chord warm, joyful progression across 30 seconds (~2.5s per chord)
    # G -> C -> D -> G -> Em -> C -> D -> G -> C -> D -> G -> G
    chords = [
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (110.00, [220.00, 261.63, 329.63, 440.00, 329.63, 261.63]),  # Em
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G (final ring)
    ]
    chord_len = duration_sec / len(chords)
    
    samples = []
    for i in range(total_samples):
        t = i / sample_rate
        chord_idx = min(int(t / chord_len), len(chords) - 1)
        root, arp_notes = chords[chord_idx]
        local_t = t - (chord_idx * chord_len)
        
        # Warm acoustic rhythm pulse
        tempo = 3.6
        pulse = (t * tempo) % 1.0
        rhythm_env = math.exp(-pulse * 4.8)
        
        # Rounded bass note
        bass = 0.15 * math.sin(2 * math.pi * root * t) * (0.65 + 0.35 * rhythm_env)
        
        # Chime/acoustic pluck arpeggio
        note_idx = int(local_t * 3.8) % len(arp_notes)
        note_freq = arp_notes[note_idx]
        note_sub_t = local_t - (int(local_t * 3.8) / 3.8)
        pluck_env = math.exp(-note_sub_t * 6.5)
        
        pluck = pluck_env * (
            0.18 * math.sin(2 * math.pi * note_freq * t) +
            0.09 * math.sin(4 * math.pi * note_freq * t) +
            0.03 * math.sin(6 * math.pi * note_freq * t)
        )
        
        # Master fade in & out
        fade = 1.0
        if t < 0.8:
            fade = t / 0.8
        elif t > duration_sec - 1.5:
            fade = max(0.0, (duration_sec - t) / 1.5)
            
        val = (bass + pluck) * fade * 0.40  # Soft and pleasant under voice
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
    print(f"  ✓ Saved 30s happy music: {output_wav}")

# -------------------------------------------------------------
# 4. ULTRA-CLEAN & CRYSTAL-CLEAR OVERLAYS (PIL)
# -------------------------------------------------------------
def get_font(size, bold=False):
    font_names = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()

def create_overlay_v3(seq_idx, info, out_path, w=1080, h=1920):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    font_brand = get_font(38, bold=True)
    font_brand_sub = get_font(26, bold=True)
    font_pill = get_font(28, bold=True)
    font_headline = get_font(52, bold=True)
    font_sub = get_font(32, bold=False)
    font_benefit = get_font(30, bold=True)
    font_step = get_font(26, bold=True)
    
    # 1. TOP ROYAL HEADER (Clean, Bold & Branded)
    top_y = 100
    top_h = 105
    # Shadow
    draw.rounded_rectangle([66, top_y + 4, w - 66, top_y + top_h + 4], radius=26, fill=(0, 0, 0, 85))
    # Bar
    draw.rounded_rectangle([70, top_y, w - 70, top_y + top_h], radius=26, fill=(74, 18, 30, 245), outline=(245, 158, 11, 240), width=3)
    
    # Optional Logo embed on top left
    if os.path.exists(LOGO_PATH):
        try:
            logo_img = Image.open(LOGO_PATH).convert("RGBA").resize((75, 75))
            # Mask with rounded corners
            mask = Image.new("L", (75, 75), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, 75, 75], radius=18, fill=255)
            img.paste(logo_img, (90, top_y + 15), mask)
            draw.text((180, top_y + 24), "THE LADDU STORY", font=font_brand, fill=(255, 253, 240, 255))
            draw.text((180, top_y + 64), "100% PURE COW GHEE & ORGANIC JAGGERY", font=get_font(20, bold=True), fill=(251, 191, 36, 255))
        except Exception:
            draw.text((115, top_y + 30), "THE LADDU STORY", font=font_brand, fill=(255, 253, 240, 255))
            draw.text((545, top_y + 37), "• 100% PURE COW GHEE •", font=font_brand_sub, fill=(251, 191, 36, 255))
    else:
        draw.text((115, top_y + 30), "THE LADDU STORY", font=font_brand, fill=(255, 253, 240, 255))
        draw.text((545, top_y + 37), "• 100% PURE COW GHEE •", font=font_brand_sub, fill=(251, 191, 36, 255))
        
    # 2. BOTTOM CARD (Clean Ivory Card)
    # If Sequence 6: Specialized Order & Website Guide Card!
    if seq_idx == 5:
        # Sequence 6: Full How to Order & Website Link Card!
        card_y = 1270
        card_h = 510
        draw.rounded_rectangle([56, card_y + 8, w - 56, card_y + card_h + 8], radius=34, fill=(0, 0, 0, 130))
        draw.rounded_rectangle([60, card_y, w - 60, card_y + card_h], radius=34, fill=(255, 252, 246, 252), outline=(217, 119, 6, 245), width=3)
        
        # Pill
        draw.rounded_rectangle([100, card_y + 28, 100 + 440, card_y + 28 + 48], radius=16, fill=(74, 18, 30, 245))
        draw.text((125, card_y + 36), "HOW TO ORDER • 3 EASY STEPS", font=font_pill, fill=(254, 243, 199, 255))
        
        # Main Headline
        draw.text((100, card_y + 92), "Fresh Kitchen Box Ready!", font=font_headline, fill=(74, 18, 30, 255))
        
        # Step-by-step clean visual guide
        steps_y = card_y + 168
        # Step 1
        draw.rounded_rectangle([100, steps_y, w - 100, steps_y + 52], radius=14, fill=(254, 243, 199, 240), outline=(245, 158, 11, 200), width=1)
        draw.text((120, steps_y + 12), "1. Tap Website Link: theladdustory.github.io", font=font_step, fill=(74, 18, 30, 255))
        
        # Step 2
        draw.rounded_rectangle([100, steps_y + 62, w - 100, steps_y + 62 + 52], radius=14, fill=(254, 243, 199, 240), outline=(245, 158, 11, 200), width=1)
        draw.text((120, steps_y + 74), "2. Select Gond Ke Laddu (250g / 500g / 1 Kg)", font=font_step, fill=(74, 18, 30, 255))
        
        # Step 3
        draw.rounded_rectangle([100, steps_y + 124, w - 100, steps_y + 124 + 52], radius=14, fill=(254, 243, 199, 240), outline=(245, 158, 11, 200), width=1)
        draw.text((120, steps_y + 136), "3. Pay via UPI & Receive Same-Day via Porter", font=font_step, fill=(74, 18, 30, 255))
        
        # Big Prominent Website Button at bottom
        web_btn_y = card_y + 368
        draw.rounded_rectangle([100, web_btn_y, w - 100, web_btn_y + 105], radius=22, fill=(74, 18, 30, 250), outline=(245, 158, 11, 255), width=3)
        draw.text((130, web_btn_y + 18), "🌐 ORDER AT: theladdustory.github.io", font=get_font(34, bold=True), fill=(254, 243, 199, 255))
        draw.text((130, web_btn_y + 60), "💬 WhatsApp / Direct Hotline: +91 9343207515", font=get_font(26, bold=True), fill=(251, 191, 36, 255))
        
    else:
        # Standard Clean Sequence Card (Sequences 1 through 5)
        card_y = 1350
        card_h = 420
        draw.rounded_rectangle([56, card_y + 8, w - 56, card_y + card_h + 8], radius=34, fill=(0, 0, 0, 120))
        draw.rounded_rectangle([60, card_y, w - 60, card_y + card_h], radius=34, fill=(255, 252, 246, 252), outline=(217, 119, 6, 235), width=3)
        
        # Pill Tag
        pill_text = f"GONDE KE LADDU  •  {info['pill']}"
        draw.rounded_rectangle([100, card_y + 32, 100 + 540, card_y + 32 + 52], radius=16, fill=(74, 18, 30, 245))
        draw.text((125, card_y + 42), pill_text, font=font_pill, fill=(254, 243, 199, 255))
        
        # Headline
        draw.text((100, card_y + 112), info['headline'], font=font_headline, fill=(74, 18, 30, 255))
        
        # Subtitle
        draw.text((100, card_y + 195), info['sub'], font=font_sub, fill=(51, 65, 85, 255))
        
        # Benefit Badge Bar
        badge_y = card_y + 285
        draw.rounded_rectangle([100, badge_y, w - 100, badge_y + 80], radius=20, fill=(254, 243, 199, 255), outline=(245, 158, 11, 240), width=2)
        draw.text((130, badge_y + 20), info['benefit'], font=font_benefit, fill=(146, 64, 14, 255))
        draw.text((w - 410, badge_y + 22), "ORDER ONLINE ➔", font=font_pill, fill=(74, 18, 30, 255))
        
    img.save(out_path, "PNG")
    print(f"  ✓ Generated card V3: {os.path.basename(out_path)}")

# -------------------------------------------------------------
# 5. ASSEMBLE 30-SECOND REEL V3 WITH BRIGHT VIDEO & HINDI VOICE
# -------------------------------------------------------------
def build_reel_v3():
    # Step 1: Slow Hindi Neural Voiceovers
    voice_files = asyncio.run(generate_hindi_voiceovers())
    
    # Step 2: 30-Second Cheerful Acoustic Music
    bg_music_wav = os.path.join(WORK_DIR, "happy_music_30s.wav")
    generate_happy_acoustic_30s(bg_music_wav, duration_sec=30.0)
    
    # Step 3: Overlay Cards
    print("\n[3/5] Generating V3 overlay cards with website guide...")
    overlay_files = []
    for idx, info in enumerate(SEQUENCES_V3):
        overlay_p = os.path.join(WORK_DIR, f"card_v3_{idx+1}.png")
        create_overlay_v3(idx, info, overlay_p)
        overlay_files.append(overlay_p)
        
    # Step 4: Process and Brighten Individual 5.0-Second Clips
    print("\n[4/5] Enhancing video lighting/brightness and syncing Hindi voice...")
    clip_dur = 5.0  # Exactly 5.0 seconds per clip -> 6 * 5.0s = 30.0s total duration!
    processed_parts = []
    
    for idx, info in enumerate(SEQUENCES_V3):
        raw_clip = os.path.join(RAW_DIR, info["clip"])
        card_png = overlay_files[idx]
        voice_wav = voice_files[idx]
        out_part = os.path.join(WORK_DIR, f"part_v3_{idx+1}.mp4")
        
        # Start time in raw video
        start_t = 1.0 if idx < 5 else 0.5
        
        # LIGHTING & BRIGHTNESS ENHANCEMENT FILTER:
        # eq: brightness +0.07, contrast 1.14, saturation 1.22
        # curves: lifts midtones so shadows are soft and food radiates warm gold
        # unsharp: enhances crispness of dry fruits, sesame/melon seeds and ghee
        bright_filter = "eq=brightness=0.07:contrast=1.14:saturation=1.22,curves=all='0/0 0.5/0.56 1/1',unsharp=5:5:0.8:5:5:0.0"
        
        filter_complex = (
            f"[0:v]trim=start={start_t}:duration={clip_dur},setpts=PTS-STARTPTS,{bright_filter},split=2[vbg_raw][vfg_raw];"
            f"[vbg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[vbg];"
            f"[vfg_raw]scale=1080:720[vfg];"
            f"[vbg][vfg]overlay=(W-w)/2:460[vcomposed];"
            f"[1:v]scale=1080:1920[vcard];"
            f"[vcomposed][vcard]overlay=0:0[vfinal];"
            f"[2:a]apad=whole_dur={clip_dur},atrim=0:{clip_dur}[afinal]"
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
            print("FFmpeg error:", res.stderr[-500:])
            sys.exit(1)
        processed_parts.append(out_part)
        print(f"  ✓ Part {idx+1} ready (5.0s brightened + slow Hindi voice synced).")
        
    # Step 5: Concat all 6 parts and mix 30s background music
    print("\n[5/5] Concatenating 30-second master & mixing background music...")
    concat_txt = os.path.join(WORK_DIR, "concat_v3.txt")
    with open(concat_txt, "w") as f:
        for p in processed_parts:
            clean_p = p.replace('\\', '/')
            f.write(f"file '{clean_p}'\n")
            
    concat_video = os.path.join(WORK_DIR, "video_v3_with_voice.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_txt,
        "-c", "copy",
        concat_video
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Master audio mix: Hindi Voice (volume 1.05) + Cheerful Acoustic Music (volume 0.25)
    mix_filter = "[0:a]volume=1.05[v_voice];[1:a]volume=0.25[v_bg];[v_voice][v_bg]amix=inputs=2:duration=first[amaster]"
    final_cmd = [
        FFMPEG_EXE, "-y",
        "-i", concat_video,
        "-i", bg_music_wav,
        "-filter_complex", mix_filter,
        "-map", "0:v",
        "-map", "[amaster]",
        "-c:v", "copy",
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
    print(f"🎉 VERSION 3 REEL (30s HINDI EDITION) IS READY!")
    print(f"📁 Path: {FINAL_VIDEO}")
    print(f"📊 Size: {size_mb:.2f} MB")
    print(f"⏱️ Duration: 30.0 seconds (1080x1920 9:16 Vertical Reel)")
    print("============================================================\n")

if __name__ == "__main__":
    build_reel_v3()
