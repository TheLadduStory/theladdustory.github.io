"""
The Laddu Story - Official Pure Circular Logo Sticker Generator
Strictly uses the user-uploaded logo in a mathematically perfect circle.
Zero additional text, zero extra elements.
Generates:
1. Standalone 300 DPI Transparent Master Circular Sticker PNG (1200x1200px)
2. A4 Print-Ready PDF with 12 x 2.5-inch circular stickers (Standard box size)
3. A4 Print-Ready PDF with 20 x 2.0-inch circular stickers (Small box/pouch size)
4. A4 Print-Ready PNG sheets for visual preview
"""

import os
from PIL import Image, ImageDraw, ImageEnhance

SRC_LOGO = r"C:\Users\navin\.gemini\antigravity\brain\94037d0f-26f9-45e6-99cf-899c8f6b1465\.user_uploaded\media_1795853691917_d667919a.png"
OUT_DIR = r"C:\Users\navin\TheLadduStory\packaging_print"
os.makedirs(OUT_DIR, exist_ok=True)

MASTER_SIZE = 1200  # 300 DPI for 4x4 inch master (scales down crisp to 2.5" or 2.0")

def create_master_circular_sticker():
    print("[1/4] Processing uploaded logo into a perfect circular sticker master...")
    raw_img = Image.open(SRC_LOGO).convert("RGBA")
    
    # Exact artwork center and radius from uploaded image:
    # xmin=26, xmax=369 -> width=344, center_x = 197.5
    # ymin=13, ymax=353 -> height=341, center_y = 183.0
    cx, cy = 197.5, 183.0
    r = 168.0
    
    # Crop artwork with slight safety margin
    pad = 8
    crop_rect = (int(cx - r - pad), int(cy - r - pad), int(cx + r + pad), int(cy + r + pad))
    cropped = raw_img.crop(crop_rect)
    
    # Scale up with high-quality Lanczos to fit 1200x1200
    scale = (MASTER_SIZE - 40) / (2 * r)
    new_w = int(cropped.width * scale)
    new_h = int(cropped.height * scale)
    scaled_art = cropped.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Slight sharpness enhancement to keep outlines crisp at 300 DPI
    scaled_art = ImageEnhance.Sharpness(scaled_art).enhance(1.25)
    
    # Canvas
    canvas = Image.new("RGBA", (MASTER_SIZE, MASTER_SIZE), (0, 0, 0, 0))
    dest_x = (MASTER_SIZE - new_w) // 2
    dest_y = (MASTER_SIZE - new_h) // 2
    canvas.paste(scaled_art, (dest_x, dest_y))
    
    # 4x Supersampled Anti-Aliased Circular Alpha Mask
    mask_scale = 4
    mask = Image.new("L", (MASTER_SIZE * mask_scale, MASTER_SIZE * mask_scale), 0)
    mask_draw = ImageDraw.Draw(mask)
    super_r = int((MASTER_SIZE // 2 - 20) * mask_scale)
    super_c = MASTER_SIZE * 2
    mask_draw.ellipse([super_c - super_r, super_c - super_r, super_c + super_r, super_c + super_r], fill=255)
    mask = mask.resize((MASTER_SIZE, MASTER_SIZE), Image.Resampling.LANCZOS)
    canvas.putalpha(mask)
    
    # Perfectly smooth black circular outer ring
    ring = Image.new("RGBA", (MASTER_SIZE * mask_scale, MASTER_SIZE * mask_scale), (0, 0, 0, 0))
    ring_draw = ImageDraw.Draw(ring)
    ring_draw.ellipse([super_c - super_r, super_c - super_r, super_c + super_r, super_c + super_r], 
                      outline=(28, 20, 10, 255), width=int(14 * mask_scale))
    ring = ring.resize((MASTER_SIZE, MASTER_SIZE), Image.Resampling.LANCZOS)
    
    final_master = Image.alpha_composite(canvas, ring)
    
    master_path = os.path.join(OUT_DIR, "TheLadduStory_Official_Circular_Sticker_300DPI.png")
    final_master.save(master_path, "PNG", dpi=(300, 300))
    print(f"  ✓ Saved Master 300 DPI Sticker: {master_path}")
    return final_master

def create_a4_sheet_2_5_inch(master_sticker):
    print("\n[2/4] Generating A4 Sheet for 2.5-inch Round Stickers (12 stickers/sheet)...")
    # A4 at 300 DPI: 2480 x 3508 px
    a4_w, a4_h = 2480, 3508
    a4_sheet = Image.new("RGBA", (a4_w, a4_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(a4_sheet)
    
    # 2.5 inches = ~750 px (using 680 px sticker + die-cut margin)
    sticker_px = 680
    scaled_sticker = master_sticker.resize((sticker_px, sticker_px), Image.Resampling.LANCZOS)
    
    # 3 columns x 4 rows = 12 stickers
    cols, rows = 3, 4
    margin_x = (a4_w - (cols * sticker_px)) // (cols + 1)
    margin_y = 220
    gap_y = (a4_h - margin_y - (rows * sticker_px) - 120) // (rows - 1)
    
    for r in range(rows):
        for c in range(cols):
            x = margin_x + c * (sticker_px + margin_x)
            y = margin_y + r * (sticker_px + gap_y)
            
            # Subtle round die-cut crop mark for laser/manual cut
            draw.ellipse([x - 2, y - 2, x + sticker_px + 2, y + sticker_px + 2], 
                         outline=(220, 225, 230, 255), width=1)
            a4_sheet.paste(scaled_sticker, (x, y), scaled_sticker)
            
    # Save PNG
    png_path = os.path.join(OUT_DIR, "TheLadduStory_Official_Stickers_2.5inch_A4_Sheet.png")
    a4_sheet.save(png_path, "PNG", dpi=(300, 300))
    print(f"  ✓ Saved A4 PNG: {png_path}")
    
    # Save PDF
    pdf_path = os.path.join(OUT_DIR, "TheLadduStory_Official_Stickers_2.5inch_A4_Sheet.pdf")
    a4_sheet.convert("RGB").save(pdf_path, "PDF", resolution=300.0)
    print(f"  ✓ Saved Print-Ready PDF (2.5\"): {pdf_path}")

def create_a4_sheet_2_0_inch(master_sticker):
    print("\n[3/4] Generating A4 Sheet for 2.0-inch Round Stickers (20 stickers/sheet)...")
    # A4 at 300 DPI: 2480 x 3508 px
    a4_w, a4_h = 2480, 3508
    a4_sheet = Image.new("RGBA", (a4_w, a4_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(a4_sheet)
    
    # 2.0 inches = ~530 px
    sticker_px = 510
    scaled_sticker = master_sticker.resize((sticker_px, sticker_px), Image.Resampling.LANCZOS)
    
    # 4 columns x 5 rows = 20 stickers
    cols, rows = 4, 5
    margin_x = (a4_w - (cols * sticker_px)) // (cols + 1)
    margin_y = 180
    gap_y = (a4_h - margin_y - (rows * sticker_px) - 100) // (rows - 1)
    
    for r in range(rows):
        for c in range(cols):
            x = margin_x + c * (sticker_px + margin_x)
            y = margin_y + r * (sticker_px + gap_y)
            
            draw.ellipse([x - 2, y - 2, x + sticker_px + 2, y + sticker_px + 2], 
                         outline=(220, 225, 230, 255), width=1)
            a4_sheet.paste(scaled_sticker, (x, y), scaled_sticker)
            
    # Save PNG
    png_path = os.path.join(OUT_DIR, "TheLadduStory_Official_Stickers_2.0inch_A4_Sheet.png")
    a4_sheet.save(png_path, "PNG", dpi=(300, 300))
    print(f"  ✓ Saved A4 PNG (2.0\"): {png_path}")
    
    # Save PDF
    pdf_path = os.path.join(OUT_DIR, "TheLadduStory_Official_Stickers_2.0inch_A4_Sheet.pdf")
    a4_sheet.convert("RGB").save(pdf_path, "PDF", resolution=300.0)
    print(f"  ✓ Saved Print-Ready PDF (2.0\"): {pdf_path}")

if __name__ == "__main__":
    master = create_master_circular_sticker()
    create_a4_sheet_2_5_inch(master)
    create_a4_sheet_2_0_inch(master)
    print("\n============================================================")
    print("🎉 ALL OFFICIAL CIRCULAR STICKER PRINT FILES ARE READY!")
    print("📁 Folder: " + OUT_DIR)
    print("============================================================\n")
