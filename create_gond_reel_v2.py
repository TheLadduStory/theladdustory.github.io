"""
The Laddu Story - Gond Ke Laddu Reel Generator V2
Features:
- "Pure Cow Ghee" (no A2 mention)
- Neural expressive friendly voiceover (en-IN-NeerjaExpressiveNeural)
- Cheerful, sunny, happy acoustic background music
- Ultra-clean, bold, high-contrast captions
- Standard 1080x1920 9:16 Instagram Reel export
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
WORK_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\work_v2"
OUTPUT_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\1. Gonde ke Laddu"
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "FINAL_Gond_Ke_Laddu_Reel_V2.mp4")

os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. SEQUENCE CONFIGURATION (CLEAN TEXT & VOICEOVER)
# -------------------------------------------------------------
SEQUENCES_V2 = [
    {
        "clip": "seq1.MOV",
        "pill": "100% PURE COW GHEE",
        "headline": "Winter Warmth & Vitality",
        "sub": "Handcrafted with Pure Cow Ghee & Edible Gond (Dink)",
        "benefit": "🌿 100% Zero White Sugar",
        "voice": "Traditional winter nourishment, handcrafted with 100% Pure Cow Ghee and crunchy edible gond."
    },
    {
        "clip": "seq2.MOV",
        "pill": "TRADITIONAL ROASTING",
        "headline": "Slow-Roasted Golden Purity",
        "sub": "Aroma of pure desi cow ghee & freshly roasted grains",
        "benefit": "🥣 Handcrafted Fresh Daily",
        "voice": "Slow-roasted to golden perfection, with an authentic aroma filling our kitchen."
    },
    {
        "clip": "seq3.MOV",
        "pill": "CRUNCHY SUPERFOODS",
        "headline": "Whole Nuts & Crisp Gond",
        "sub": "Almonds, cashews, melon seeds & crunchy fried gond crystals",
        "benefit": "⚡ Strength, Mobility & Energy",
        "voice": "Loaded with whole almonds, crisp gond crystals, and crunchy melon seeds."
    },
    {
        "clip": "seq4.MOV",
        "pill": "ORGANIC JAGGERY",
        "headline": "100% Zero White Sugar",
        "sub": "Sweetened only with wholesome, unrefined organic jaggery",
        "benefit": "❤️ Wholesome & Guilt-Free",
        "voice": "Zero white sugar, sweetened only with wholesome organic jaggery."
    },
    {
        "clip": "seq5.MOV",
        "pill": "HAND-ROLLED IN BANGALORE",
        "headline": "Made With Love & Devotion",
        "sub": "Authentic taste of traditional dadi-nani recipes",
        "benefit": "✨ Hand-Rolled in Small Batches",
        "voice": "Hand-rolled with motherly love and care, fresh every morning in Bangalore."
    },
    {
        "clip": "seq6.MOV",
        "pill": "DOORSTEP DELIVERY",
        "headline": "Fresh Kitchen Batch Ready!",
        "sub": "Doorstep Porter delivery across Bangalore",
        "benefit": "📦 theladdustory.github.io",
        "voice": "Fresh kitchen batch ready! Order your box today for doorstep delivery."
    }
]

# -------------------------------------------------------------
# 2. GENERATE EXPRESSIVE NEURAL VOICEOVERS
# -------------------------------------------------------------
async def generate_voiceovers():
    print("[1/5] Generating lovely neural voiceovers (en-IN-NeerjaExpressiveNeural)...")
    voice_files = []
    for idx, item in enumerate(SEQUENCES_V2):
        out_mp3 = os.path.join(WORK_DIR, f"voice_{idx+1}.mp3")
        out_wav = os.path.join(WORK_DIR, f"voice_{idx+1}.wav")
        communicate = edge_tts.Communicate(item["voice"], "en-IN-NeerjaExpressiveNeural", rate="+3%", pitch="+1Hz")
        await communicate.save(out_mp3)
        # Convert to 48kHz WAV
        subprocess.run([
            FFMPEG_EXE, "-y", "-i", out_mp3,
            "-ar", "48000", "-ac", "2", out_wav
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        voice_files.append(out_wav)
        print(f"  ✓ Voice {idx+1} ready: \"{item['voice'][:40]}...\"")
    return voice_files

# -------------------------------------------------------------
# 3. GENERATE CHEERFUL, HAPPY BACKGROUND MUSIC
# -------------------------------------------------------------
def generate_happy_acoustic_music(output_wav, duration_sec=20.0, sample_rate=48000):
    print(f"[2/5] Synthesizing cheerful, happy acoustic melody ({duration_sec}s)...")
    total_samples = int(sample_rate * duration_sec)
    
    # Joyful, sunny chord progression (G Major -> C Major -> D Major -> G Major)
    # Notes in Hz:
    # G3=196.00, B3=246.94, D4=293.66, G4=392.00, A4=440.00, B4=493.88, D5=587.33, E5=659.25
    chords = [
        # (root, bright arpeggio notes)
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
        (110.00, [220.00, 261.63, 329.63, 440.00, 329.63, 261.63]),  # Em
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (146.83, [293.66, 369.99, 440.00, 587.33, 440.00, 369.99]),  # D
        (98.00,  [196.00, 246.94, 293.66, 392.00, 493.88, 392.00]),  # G
    ]
    chord_len = duration_sec / len(chords)
    
    samples = []
    for i in range(total_samples):
        t = i / sample_rate
        chord_idx = min(int(t / chord_len), len(chords) - 1)
        root, arp_notes = chords[chord_idx]
        local_t = t - (chord_idx * chord_len)
        
        # Bouncy, joyful rhythm pulse
        tempo = 3.6  # pulses per second
        pulse_phase = (t * tempo) % 1.0
        rhythm_env = math.exp(-pulse_phase * 5.0)
        
        # Sunny bass note with bounce
        bass = 0.16 * math.sin(2 * math.pi * root * t) * (0.6 + 0.4 * rhythm_env)
        
        # Bright acoustic glockenspiel / guitar pluck
        note_idx = int(local_t * 4.0) % len(arp_notes)
        note_freq = arp_notes[note_idx]
        note_sub_t = local_t - (int(local_t * 4.0) / 4.0)
        pluck_env = math.exp(-note_sub_t * 7.0)
        
        pluck = pluck_env * (
            0.20 * math.sin(2 * math.pi * note_freq * t) +
            0.10 * math.sin(4 * math.pi * note_freq * t) +
            0.04 * math.sin(6 * math.pi * note_freq * t)
        )
        
        # Fade in & out
        fade = 1.0
        if t < 0.8:
            fade = t / 0.8
        elif t > duration_sec - 1.2:
            fade = max(0.0, (duration_sec - t) / 1.2)
            
        val = (bass + pluck) * fade * 0.45  # Keep background music pleasant and non-intrusive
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
    print(f"  ✓ Saved happy music: {output_wav}")

# -------------------------------------------------------------
# 4. ULTRA-CLEAN & BOLD OVERLAY CARDS (PIL)
# -------------------------------------------------------------
def get_font(size, bold=False):
    font_names = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()

def create_overlay_v2(seq_idx, info, out_path, w=1080, h=1920):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    font_brand = get_font(38, bold=True)
    font_brand_sub = get_font(26, bold=True)
    font_pill = get_font(30, bold=True)
    font_headline = get_font(54, bold=True)
    font_sub = get_font(34, bold=False)
    font_benefit = get_font(32, bold=True)
    
    # 1. TOP HEADER (Royal Maroon & Bright Gold Border)
    top_y = 110
    top_h = 105
    # Shadow
    draw.rounded_rectangle([66, top_y + 4, w - 66, top_y + top_h + 4], radius=26, fill=(0, 0, 0, 80))
    # Bar
    draw.rounded_rectangle([70, top_y, w - 70, top_y + top_h], radius=26, fill=(74, 18, 30, 245), outline=(245, 158, 11, 240), width=3)
    
    draw.text((115, top_y + 30), "THE LADDU STORY", font=font_brand, fill=(255, 253, 240, 255))
    draw.text((545, top_y + 37), "• PURE COW GHEE & JAGGERY •", font=font_brand_sub, fill=(251, 191, 36, 255))
    
    # 2. BOTTOM CARD (Clean, High-Contrast Luxury Ivory Card)
    card_y = 1360
    card_h = 410
    
    # Deep soft shadow
    draw.rounded_rectangle([56, card_y + 8, w - 56, card_y + card_h + 8], radius=34, fill=(0, 0, 0, 120))
    # Card surface: Crisp warm ivory with golden amber trim
    draw.rounded_rectangle([60, card_y, w - 60, card_y + card_h], radius=34, fill=(255, 252, 246, 252), outline=(217, 119, 6, 235), width=3)
    
    # Category Pill
    pill_text = f"GONDE KE LADDU  •  {info['pill']}"
    draw.rounded_rectangle([100, card_y + 32, 100 + 520, card_y + 32 + 52], radius=16, fill=(74, 18, 30, 245))
    draw.text((125, card_y + 42), pill_text, font=font_pill, fill=(254, 243, 199, 255))
    
    # Bold Headline
    draw.text((100, card_y + 112), info['headline'], font=font_headline, fill=(74, 18, 30, 255))
    
    # Clean Subtitle
    draw.text((100, card_y + 195), info['sub'], font=font_sub, fill=(51, 65, 85, 255))
    
    # Benefit Badge Bar
    badge_y = card_y + 280
    draw.rounded_rectangle([100, badge_y, w - 100, badge_y + 75], radius=20, fill=(254, 243, 199, 255), outline=(245, 158, 11, 240), width=2)
    draw.text((130, badge_y + 18), info['benefit'], font=font_benefit, fill=(146, 64, 14, 255))
    
    # Call to action arrow
    draw.text((w - 410, badge_y + 20), "ORDER ONLINE ➔", font=font_pill, fill=(74, 18, 30, 255))
    
    img.save(out_path, "PNG")
    print(f"  ✓ Generated clean card: {os.path.basename(out_path)}")

# -------------------------------------------------------------
# 5. ASSEMBLE MASTER REEL V2
# -------------------------------------------------------------
def build_reel_v2():
    # Step A: Voiceovers
    voice_files = asyncio.run(generate_voiceovers())
    
    # Step B: Cheerful Background Music
    bg_music_wav = os.path.join(WORK_DIR, "happy_music.wav")
    generate_happy_acoustic_music(bg_music_wav, duration_sec=20.0)
    
    # Step C: Overlays
    print("\n[3/5] Generating ultra-clean overlay cards...")
    overlay_files = []
    for idx, info in enumerate(SEQUENCES_V2):
        overlay_p = os.path.join(WORK_DIR, f"card_v2_{idx+1}.png")
        create_overlay_v2(idx, info, overlay_p)
        overlay_files.append(overlay_p)
        
    # Step D: Process Individual Video Parts with Voice
    print("\n[4/5] Trimming clips and syncing with voiceover...")
    clip_dur = 3.33
    processed_parts = []
    
    for idx, info in enumerate(SEQUENCES_V2):
        raw_clip = os.path.join(RAW_DIR, info["clip"])
        card_png = overlay_files[idx]
        voice_wav = voice_files[idx]
        out_part = os.path.join(WORK_DIR, f"part_v2_{idx+1}.mp4")
        
        start_t = 1.0 if idx < 5 else 0.5
        
        # Video styling:
        # Background: soft blur
        # Foreground: crisp centered food action
        # Card overlay on top
        # Audio: voiceover padded to exactly clip_dur
        filter_complex = (
            f"[0:v]trim=start={start_t}:duration={clip_dur},setpts=PTS-STARTPTS,split=2[vbg_raw][vfg_raw];"
            f"[vbg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[vbg];"
            f"[vfg_raw]scale=1080:720[vfg];"
            f"[vbg][vfg]overlay=(W-w)/2:500[vcomposed];"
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
            "-crf", "21",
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
        print(f"  ✓ Part {idx+1} ready (video + voiceover synced).")
        
    # Step E: Concat and Mix Background Music
    print("\n[5/5] Concatenating parts & mixing happy background music...")
    concat_txt = os.path.join(WORK_DIR, "concat_v2.txt")
    with open(concat_txt, "w") as f:
        for p in processed_parts:
            clean_p = p.replace('\\', '/')
            f.write(f"file '{clean_p}'\n")
            
    concat_video = os.path.join(WORK_DIR, "video_with_voice.mp4")
    subprocess.run([
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_txt,
        "-c", "copy",
        concat_video
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    
    # Mix Video Voice (volume 1.0) with Happy Background Music (volume 0.28)
    mix_filter = "[0:a]volume=1.0[v_voice];[1:a]volume=0.28[v_bg];[v_voice][v_bg]amix=inputs=2:duration=first[amaster]"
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
    print(f"🎉 VERSION 2 REEL WITH NEURAL VOICE & HAPPY MUSIC IS READY!")
    print(f"📁 Path: {FINAL_VIDEO}")
    print(f"📊 Size: {size_mb:.2f} MB")
    print(f"⏱️ Duration: ~20 seconds (1080x1920 9:16 Vertical Reel)")
    print("============================================================\n")

if __name__ == "__main__":
    build_reel_v2()
