"""
The Laddu Story - Print-Ready Sticker Master Generator
Generates high-resolution 300 DPI circular packaging stickers and an A4 printable sheet.
"""

import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

PACKAGING_DIR = r"C:\Users\navin\TheLadduStory\packaging_print"
LOGO_PATH = r"C:\Users\navin\TheLadduStory\images\TheLadduStory_Logo.jpg"
os.makedirs(PACKAGING_DIR, exist_ok=True)

# 300 DPI specifications:
# 2.5 inch circular sticker = 2.5 * 300 = 750 px (we use 900x900 for ultra-sharp master)
DPI = 300
STICKER_SIZE = 900  # 3.0 inches at 300 DPI, scalable down to 2.5 or 2.0 inches

def get_font(size, bold=False):
    font_names = ["segoeuib.ttf", "arialbd.ttf", "georgiab.ttf"] if bold else ["segoeui.ttf", "arial.ttf", "georgia.ttf"]
    for fn in font_names:
        try:
            return ImageFont.truetype(fn, size)
        except Exception:
            pass
    return ImageFont.load_default()

def create_circular_sticker_master():
    # 1. Base Transparent Master
    img = Image.new("RGBA", (STICKER_SIZE, STICKER_SIZE), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    
    center = (STICKER_SIZE // 2, STICKER_SIZE // 2)
    radius = STICKER_SIZE // 2 - 20
    
    # 2. Outer Cut-line & Bleed area
    # Royal Maroon background: #4A121E (74, 18, 30)
    draw.ellipse([center[0] - radius, center[1] - radius, center[0] + radius, center[1] + radius], 
                 fill=(74, 18, 30, 255), outline=(217, 119, 6, 255), width=6)
    
    # Inner Decorative Gold Ring: #F59E0B (245, 158, 11)
    inner_radius = radius - 16
    draw.ellipse([center[0] - inner_radius, center[1] - inner_radius, center[0] + inner_radius, center[1] + inner_radius], 
                 outline=(245, 158, 11, 240), width=3)
                 
    inner_radius_2 = inner_radius - 8
    draw.ellipse([center[0] - inner_radius_2, center[1] - inner_radius_2, center[0] + inner_radius_2, center[1] + inner_radius_2], 
                 outline=(251, 191, 36, 180), width=1)
                 
    # 3. Embed Logo / Emblem in Center
    if os.path.exists(LOGO_PATH):
        raw_logo = Image.open(LOGO_PATH).convert("RGBA")
        
        # Remove white background from logo to make it blend cleanly into royal maroon
        datas = raw_logo.getdata()
        new_data = []
        for item in datas:
            # If near white, make transparent
            if item[0] > 230 and item[1] > 230 and item[2] > 230:
                new_data.append((255, 255, 255, 0))
            else:
                new_data.append(item)
        raw_logo.putdata(new_data)
        
        # Resize logo
        target_logo_w = 420
        target_logo_h = int(raw_logo.height * (target_logo_w / raw_logo.width))
        logo_resized = raw_logo.resize((target_logo_w, target_logo_h), Image.Resampling.LANCZOS)
        
        # Paste centered
        logo_x = center[0] - target_logo_w // 2
        logo_y = center[1] - target_logo_h // 2 - 20
        img.paste(logo_resized, (logo_x, logo_y), logo_resized)
        
    # 4. Top Brand Title: "THE LADDU STORY"
    font_brand = get_font(52, bold=True)
    title_text = "THE LADDU STORY"
    # Measure text
    bbox = draw.textbbox((0, 0), title_text, font=font_brand)
    tw = bbox[2] - bbox[0]
    draw.text((center[0] - tw // 2, 70), title_text, font=font_brand, fill=(255, 253, 240, 255))
    
    # 5. Top Subtitle Tag: "HOMEMADE SUPERFOOD LADDUS"
    font_sub_top = get_font(24, bold=True)
    sub_top_text = "• ARTISANAL SWEETS •"
    bbox_sub = draw.textbbox((0, 0), sub_top_text, font=font_sub_top)
    tw_sub = bbox_sub[2] - bbox_sub[0]
    draw.text((center[0] - tw_sub // 2, 135), sub_top_text, font=font_sub_top, fill=(251, 191, 36, 255))
    
    # 6. Bottom Banner / Tagline: "100% PURE COW GHEE & ORGANIC JAGGERY"
    font_bottom_bold = get_font(26, bold=True)
    bottom_line1 = "100% PURE COW GHEE"
    bbox_b1 = draw.textbbox((0, 0), bottom_line1, font=font_bottom_bold)
    tw_b1 = bbox_b1[2] - bbox_b1[0]
    
    # Rounded badge behind bottom text
    badge_w = tw_b1 + 60
    badge_h = 44
    draw.rounded_rectangle([center[0] - badge_w // 2, 690, center[0] + badge_w // 2, 690 + badge_h], 
                           radius=14, fill=(254, 243, 199, 250), outline=(245, 158, 11, 240), width=2)
    draw.text((center[0] - tw_b1 // 2, 696), bottom_line1, font=font_bottom_bold, fill=(146, 64, 14, 255))
    
    # Line 2: "ZERO WHITE SUGAR • ZERO PRESERVATIVES"
    font_bottom_sub = get_font(21, bold=True)
    bottom_line2 = "ZERO WHITE SUGAR • ZERO PRESERVATIVES"
    bbox_b2 = draw.textbbox((0, 0), bottom_line2, font=font_bottom_sub)
    tw_b2 = bbox_b2[2] - bbox_b2[0]
    draw.text((center[0] - tw_b2 // 2, 755), bottom_line2, font=font_bottom_sub, fill=(254, 243, 199, 255))
    
    # Line 3: "HANDCRAFTED IN BANGALORE"
    font_city = get_font(18, bold=True)
    city_text = "BANGALORE • theladdustory.github.io"
    bbox_city = draw.textbbox((0, 0), city_text, font=font_city)
    tw_city = bbox_city[2] - bbox_city[0]
    draw.text((center[0] - tw_city // 2, 795), city_text, font=font_city, fill=(251, 191, 36, 220))
    
    out_master = os.path.join(PACKAGING_DIR, "TheLadduStory_Sticker_Master_300DPI.png")
    img.save(out_master, "PNG", dpi=(300, 300))
    print(f"✓ Saved 300 DPI Master Sticker: {out_master}")
    return img

def create_printable_a4_sheet(sticker_img):
    # Standard A4 at 300 DPI: 2480 x 3508 pixels
    # 2.5 inch stickers (750x750) -> 3 columns x 4 rows = 12 stickers per A4 sheet!
    a4_w, a4_h = 2480, 3508
    a4_sheet = Image.new("RGBA", (a4_w, a4_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(a4_sheet)
    
    # Scale sticker to 2.5 inch print size (700x700 px)
    print_sticker_size = 680
    sticker_scaled = sticker_img.resize((print_sticker_size, print_sticker_size), Image.Resampling.LANCZOS)
    
    # Top Header on A4 sheet for printer instructions
    header_font = get_font(36, bold=True)
    sub_font = get_font(24, bold=False)
    draw.text((100, 60), "THE LADDU STORY — PACKAGING STICKER PRINT SHEET (A4)", font=header_font, fill=(74, 18, 30, 255))
    draw.text((100, 110), "Specifications: 12 x 2.5-inch Round Die-Cut Stickers | Recommended Paper: 120-150 GSM Matte Vinyl or Gold Foil", font=sub_font, fill=(100, 116, 139, 255))
    draw.line([(100, 150), (a4_w - 100, 150)], fill=(203, 213, 225, 255), width=2)
    
    # Grid: 3 columns x 4 rows = 12 stickers
    cols = 3
    rows = 4
    margin_x = (a4_w - (cols * print_sticker_size)) // (cols + 1)
    margin_y = 200
    gap_y = (a4_h - margin_y - (rows * print_sticker_size) - 100) // (rows - 1)
    
    for r in range(rows):
        for c in range(cols):
            x = margin_x + c * (print_sticker_size + margin_x)
            y = margin_y + r * (print_sticker_size + gap_y)
            
            # Subtle crop circle guide for printer die-cutting
            draw.ellipse([x - 2, y - 2, x + print_sticker_size + 2, y + print_sticker_size + 2], 
                         outline=(226, 232, 240, 255), width=1)
            # Paste sticker
            a4_sheet.paste(sticker_scaled, (x, y), sticker_scaled)
            
    # Save A4 PNG
    a4_png_path = os.path.join(PACKAGING_DIR, "TheLadduStory_Stickers_A4_PrintSheet_300DPI.png")
    a4_sheet.save(a4_png_path, "PNG", dpi=(300, 300))
    print(f"✓ Saved A4 Print Sheet (PNG): {a4_png_path}")
    
    # Convert and Save as Print-Ready PDF
    a4_pdf_path = os.path.join(PACKAGING_DIR, "TheLadduStory_Stickers_A4_PrintSheet_300DPI.pdf")
    a4_rgb = a4_sheet.convert("RGB")
    a4_rgb.save(a4_pdf_path, "PDF", resolution=300.0)
    print(f"✓ Saved A4 Print Sheet (PDF): {a4_pdf_path}")

if __name__ == "__main__":
    sticker = create_circular_sticker_master()
    create_printable_a4_sheet(sticker)
