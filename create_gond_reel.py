"""
The Laddu Story - Gond Ke Laddu Reel Generator
Combines 6 raw video clips, adds royal branded captions, generates warm background music,
and renders a high-definition 1080x1920 9:16 vertical Reel for Instagram / WhatsApp.
"""

import os
import sys
import math
import wave
import struct
import subprocess
from PIL import Image, ImageDraw, ImageFont

FFMPEG_EXE = r"C:\Users\navin\AppData\Local\Programs\Python\Python39\lib\site-packages\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"
RAW_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\1. Gonde ke Laddu\video Seq"
WORK_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\work"
OUTPUT_DIR = r"C:\Users\navin\TheLadduStory\raw_videos\1. Gonde ke Laddu"
FINAL_VIDEO = os.path.join(OUTPUT_DIR, "FINAL_Gond_Ke_Laddu_Reel.mp4")

os.makedirs(WORK_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# -------------------------------------------------------------
# 1. GENERATE WARM, HAPPY, TRUSTED BACKGROUND AUDIO
# -------------------------------------------------------------
def generate_warm_acoustic_audio(output_wav, duration_sec=20.0, sample_rate=48000):
    print(f"[1/4] Generating warm acoustic melody ({duration_sec}s)...")
    total_samples = int(sample_rate * duration_sec)
    
    # Warm uplifting chord progression: C -> G -> Am -> F -> C -> G -> F -> C
    # Notes in Hz:
    # C3=130.81, E3=164.81, G3=196.00, C4=261.63, D4=293.66, E4=329.63, G4=392.00, A4=440.00, C5=523.25
    chords = [
        # (root, notes for arpeggio)
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (98.00,  [196.00, 246.94, 293.66, 392.00, 293.66, 246.94]),  # G
        (110.00, [220.00, 261.63, 329.63, 440.00, 329.63, 261.63]),  # Am
        (87.31,  [174.61, 220.00, 261.63, 349.23, 261.63, 220.00]),  # F
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 329.63]),  # C
        (98.00,  [196.00, 246.94, 293.66, 392.00, 293.66, 246.94]),  # G
        (87.31,  [174.61, 220.00, 261.63, 349.23, 261.63, 220.00]),  # F
        (130.81, [261.63, 329.63, 392.00, 523.25, 392.00, 261.63]),  # C
    ]
    chord_len = duration_sec / len(chords)  # ~2.5s per chord
    
    samples = []
    for i in range(total_samples):
        t = i / sample_rate
        chord_idx = min(int(t / chord_len), len(chords) - 1)
        root, arp_notes = chords[chord_idx]
        local_t = t - (chord_idx * chord_len)
        
        # Soft bass drone with rich warm harmonics
        bass = 0.22 * math.sin(2 * math.pi * root * t) + 0.08 * math.sin(4 * math.pi * root * t)
        
        # Acoustic pluck / chime arpeggio
        note_rate = 3.5  # notes per second
        note_idx = int(local_t * note_rate) % len(arp_notes)
        note_freq = arp_notes[note_idx]
        note_sub_t = local_t - (int(local_t * note_rate) / note_rate)
        # Pluck envelope: sharp attack, smooth exponential decay
        env = math.exp(-note_sub_t * 6.5)
        # Warm chime sound (fundamental + gentle 2nd and 3rd harmonics)
        pluck = env * (
            0.28 * math.sin(2 * math.pi * note_freq * t) +
            0.12 * math.sin(4 * math.pi * note_freq * t) +
            0.05 * math.sin(6 * math.pi * note_freq * t)
        )
        
        # Master volume curve (fade in 1s, fade out last 1.5s)
        fade = 1.0
        if t < 1.0:
            fade = t / 1.0
        elif t > duration_sec - 1.5:
            fade = max(0.0, (duration_sec - t) / 1.5)
            
        val = (bass + pluck) * fade * 0.75
        val = max(-0.95, min(0.95, val))
        int_val = int(val * 32767)
        samples.append(int_val)
        
    with wave.open(output_wav, 'wb') as wf:
        wf.setnchannels(2)  # Stereo
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        stereo_bytes = bytearray()
        for s in samples:
            stereo_bytes.extend(struct.pack('<hh', s, s))
        wf.writeframes(stereo_bytes)
        
    print(f"  ✓ Saved audio: {output_wav}")


# -------------------------------------------------------------
# 2. GENERATE BRANDED 9:16 OVERLAY CARDS (PIL)
# -------------------------------------------------------------
SEQUENCES_INFO = [
    {
        "clip": "seq1.MOV",
        "tag": "100% PURE DESI COW GHEE",
        "title": "Winter Nourishment & Vitality",
        "sub": "Handcrafted with Pure A2 Cow Ghee & Edible Gond (Dink)",
        "badge": "🌿 100% Zero White Sugar"
    },
    {
        "clip": "seq2.MOV",
        "tag": "TRADITIONAL ROASTING",
        "title": "Slow-Roasted Golden Purity",
        "sub": "Aroma of pure ghee & freshly ground whole grains",
        "badge": "🥣 Made Fresh Daily"
    },
    {
        "clip": "seq3.MOV",
        "tag": "CRUNCHY SUPERFOODS",
        "title": "Rich Dry Fruits & Crisp Gond",
        "sub": "Almonds, cashews, melon seeds & crunchy fried gond",
        "badge": "⚡ Bone & Joint Health"
    },
    {
        "clip": "seq4.MOV",
        "tag": "AUTHENTIC WELLNESS",
        "title": "Pure Organic Jaggery Sweetness",
        "sub": "Zero white sugar, zero preservatives, zero artificial glucose",
        "badge": "❤️ Postpartum & Immunity"
    },
    {
        "clip": "seq5.MOV",
        "tag": "HOMEMADE WITH DEVOTION",
        "title": "Hand-Rolled in Bangalore",
        "sub": "Authentic taste of dadi-nani's kitchen traditions",
        "badge": "✨ Handcrafted in Small Batches"
    },
    {
        "clip": "seq6.MOV",
        "tag": "DOORSTEP DELIVERY",
        "title": "Fresh Kitchen Batch Ready!",
        "sub": "Same-day Porter doorstep delivery across Bangalore",
        "badge": "📦 theladdustory.github.io"
    }
]

def get_font(size, bold=False):
    # Try system fonts on Windows
    font_names = ["segoeuib.ttf", "arialbd.ttf"] if bold else ["segoeui.ttf", "arial.ttf"]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()

def create_overlay_card(seq_idx, info, out_path, w=1080, h=1920):
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    font_brand = get_font(36, bold=True)
    font_tag = get_font(28, bold=True)
    font_title = get_font(52, bold=True)
    font_sub = get_font(32, bold=False)
    font_badge = get_font(30, bold=True)
    
    # 1. TOP HEADER BANNER (Royal Maroon with Gold accents)
    header_top = 110
    header_h = 100
    # Soft shadow
    draw.rounded_rectangle([76, header_top + 4, w - 76, header_top + header_h + 4], radius=24, fill=(0, 0, 0, 70))
    # Main bar
    draw.rounded_rectangle([80, header_top, w - 80, header_top + header_h], radius=24, fill=(74, 18, 30, 240), outline=(245, 158, 11, 230), width=3)
    
    brand_text = "THE LADDU STORY"
    tagline_text = "• PURE DESI COW GHEE •"
    draw.text((120, header_top + 28), brand_text, font=font_brand, fill=(255, 253, 240, 255))
    draw.text((530, header_top + 34), tagline_text, font=font_tag, fill=(251, 191, 36, 255))
    
    # 2. BOTTOM CAPTION CARD (Floating Glassmorphism Card)
    card_top = 1380
    card_h = 380
    
    # Card soft drop shadow
    draw.rounded_rectangle([66, card_top + 6, w - 66, card_top + card_h + 6], radius=32, fill=(0, 0, 0, 110))
    # Card body: warm cream/parchment tone with luxury gold border
    draw.rounded_rectangle([70, card_top, w - 70, card_top + card_h], radius=32, fill=(253, 248, 240, 245), outline=(217, 119, 6, 220), width=3)
    
    # Category / Stage pill tag
    tag_w = 480
    tag_h = 48
    draw.rounded_rectangle([110, card_top + 34, 110 + tag_w, card_top + 34 + tag_h], radius=16, fill=(74, 18, 30, 240))
    draw.text((130, card_top + 42), f"GONDE KE LADDU • {info['tag']}", font=font_tag, fill=(254, 243, 199, 255))
    
    # Title
    draw.text((110, card_top + 105), info['title'], font=font_title, fill=(74, 18, 30, 255))
    
    # Subtitle (2-line wrap friendly)
    draw.text((110, card_top + 185), info['sub'], font=font_sub, fill=(71, 85, 105, 255))
    
    # Bottom Benefit Pill Badge
    draw.rounded_rectangle([110, card_top + 265, w - 110, card_top + 335], radius=18, fill=(254, 243, 199, 250), outline=(245, 158, 11, 240), width=2)
    draw.text((140, card_top + 282), info['badge'], font=font_badge, fill=(146, 64, 14, 255))
    
    # Call to action tiny tag
    draw.text((w - 430, card_top + 285), "ORDER ONLINE ➔", font=font_tag, fill=(74, 18, 30, 255))
    
    img.save(out_path, "PNG")
    print(f"  ✓ Generated overlay: {os.path.basename(out_path)}")


# -------------------------------------------------------------
# 3. BUILD THE REEL (FFMPEG COMPOSE)
# -------------------------------------------------------------
def build_reel():
    print("\n[2/4] Generating overlay cards for each sequence...")
    overlay_files = []
    for idx, info in enumerate(SEQUENCES_INFO):
        overlay_path = os.path.join(WORK_DIR, f"overlay_seq_{idx+1}.png")
        create_overlay_card(idx, info, overlay_path)
        overlay_files.append(overlay_path)
        
    audio_wav = os.path.join(WORK_DIR, "background_music.wav")
    generate_warm_acoustic_audio(audio_wav, duration_sec=20.0)
    
    print("\n[3/4] Processing and trimming individual clips to 9:16 vertical...")
    # Each sequence will be trimmed to 3.33 seconds -> 6 clips * 3.33s = ~20 seconds total
    clip_duration = 3.33
    processed_clips = []
    
    for idx, info in enumerate(SEQUENCES_INFO):
        raw_clip = os.path.join(RAW_DIR, info["clip"])
        overlay_png = overlay_files[idx]
        out_clip = os.path.join(WORK_DIR, f"part_{idx+1}.mp4")
        
        if not os.path.exists(raw_clip):
            print(f"ERROR: Raw clip not found: {raw_clip}")
            sys.exit(1)
            
        print(f"  Processing {info['clip']} (trimming {clip_duration}s & styling)...")
        
        # FFmpeg filter:
        # 1. Take raw 1920x1080
        # 2. Background: split -> scale to 1080x1920 (crop/zoom) with gblur
        # 3. Foreground: scale to 1080x608 (sharp 16:9 box in center, or 1080x1080)
        # 4. Overlay foreground in center
        # 5. Overlay brand card PNG on top
        # We start trim from 1.0s into the clip to avoid initial camera shake
        start_time = 1.0 if idx < 5 else 0.5
        
        filter_complex = (
            f"[0:v]trim=start={start_time}:duration={clip_duration},setpts=PTS-STARTPTS,split=2[vbg_raw][vfg_raw];"
            f"[vbg_raw]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=25:5[vbg];"
            f"[vfg_raw]scale=1080:720[vfg];"
            f"[vbg][vfg]overlay=(W-w)/2:500[vcomposed];"
            f"[1:v]scale=1080:1920[vcard];"
            f"[vcomposed][vcard]overlay=0:0[vfinal]"
        )
        
        cmd = [
            FFMPEG_EXE, "-y",
            "-i", raw_clip,
            "-i", overlay_png,
            "-filter_complex", filter_complex,
            "-map", "[vfinal]",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "22",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            out_clip
        ]
        
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode != 0:
            print("FFmpeg error:", res.stderr[-500:])
            sys.exit(1)
        processed_clips.append(out_clip)
        print(f"    ✓ Part {idx+1} ready.")
        
    print("\n[4/4] Concatenating clips and mixing warm background audio...")
    concat_txt = os.path.join(WORK_DIR, "concat_list.txt")
    with open(concat_txt, "w") as f:
        for c in processed_clips:
            # Escape path for ffmpeg concat
            clean_p = c.replace('\\', '/')
            f.write(f"file '{clean_p}'\n")
            
    # Final merge with background music
    final_cmd = [
        FFMPEG_EXE, "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", concat_txt,
        "-i", audio_wav,
        "-c:v", "copy",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        FINAL_VIDEO
    ]
    
    res = subprocess.run(final_cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print("Final merge error:", res.stderr[-500:])
        sys.exit(1)
        
    size_mb = os.path.getsize(FINAL_VIDEO) / (1024 * 1024)
    print("\n============================================================")
    print(f"🎉 FINAL REEL SUCCESSFULLY CREATED!")
    print(f"📁 Path: {FINAL_VIDEO}")
    print(f"📊 Size: {size_mb:.2f} MB")
    print(f"⏱️ Duration: ~20 seconds (1080x1920 9:16 Vertical Reel)")
    print("============================================================\n")

if __name__ == "__main__":
    build_reel()
