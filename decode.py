#!/usr/bin/env python3
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw

# ── Shared constants (MUST match Encoder exactly) ───────────────────────────
CHARS_IN_A_ROW = 16   
MAX_CHARS = 30   

def run_decoding():
    try:
        im = Image.open("output.png")
        rgb_im = im.convert("RGB")
    except FileNotFoundError:
        messagebox.showerror("Error", "output.png not found!")
        return

    # ── 1. Locate Red Anchor & Measure Block Size ───────────────────────────
    block_size = 0
    start_x, start_y = -1, -1
    detected = False

    # Scan to find the top-left of the red anchor
    for i in range(rgb_im.height):
        for j in range(rgb_im.width):
            r, g, b = rgb_im.getpixel((j, i))
            # Find the Red Anchor
            if r > 200 and g < 100 and b < 100:  
                if not detected:
                    start_y, start_x = i, j
                    detected = True
                if i == start_y:
                    block_size += 1
        if detected: break

    if not detected or block_size == 0:
        message_label.config(text="Error: Could not find Red Anchor!")
        return

    # ── 2. Sample the Grid ──────────────────────────────────────────────────
    raw_bits = []
    
    # Optional: Create a debug image to see where we are scanning
    debug_im = rgb_im.copy()
    debug_draw = ImageDraw.Draw(debug_im)

    # Calculate how many rows we need to check (matches MAX_CHARS * 8 bits / 16)
    num_rows = (MAX_CHARS + 1) * 8 // CHARS_IN_A_ROW 

    for row_idx in range(num_rows + 2): # Scan slightly extra
        for col_idx in range(CHARS_IN_A_ROW):
            # ALIGNMENT FIX:
            # Encoder x = (col + 2) * BLOCK_SIZE
            # Encoder y = (row + 1) * BLOCK_SIZE
            # Since start_x/y IS the first BLOCK_SIZE, we offset accordingly
            
            check_x = start_x + (col_idx + 1) * block_size + (block_size // 2)
            check_y = start_y + (row_idx * block_size) + (block_size // 2)
            
            if check_x < rgb_im.width and check_y < rgb_im.height:
                is_bit_one = False
                
                # Multi-pixel check: check the center and slightly around it
                # This ensures we hit a part of the pawn even if it's thin
                for dy in [-2, 0, 2]:
                    for dx in [-2, 0, 2]:
                        r, g, b = rgb_im.getpixel((check_x + dx, check_y + dy))
                        if r < 200 or g < 200 or b < 200: # Not white
                            is_bit_one = True
                            break
                    if is_bit_one: break
                
                raw_bits.append(1 if is_bit_one else 0)
                
                # Draw a tiny dot on debug image to see scan points
                dot_color = (0, 255, 0) if is_bit_one else (255, 0, 255)
                debug_draw.point((check_x, check_y), fill=dot_color)

    # Save debug image so you can inspect the alignment
    debug_im.save("debug_scan.png")

    # ── 3. Convert Bits to Text ─────────────────────────────────────────────
    decoded = ""
    for idx in range(0, len(raw_bits), 8):
        byte_bits = raw_bits[idx:idx+8]
        if len(byte_bits) < 8: break
        
        # Convert list of bits to an integer
        byte_val = 0
        for bit in byte_bits:
            byte_val = (byte_val << 1) | bit
            
        if byte_val == 0: break # Stop at null terminator
        if 32 <= byte_val <= 126:
            decoded += chr(byte_val)
        else:
            # If we get weird characters, the alignment might be off
            pass

    message_label.config(text=f"Decoded: {decoded}" if decoded else "Failed to decode correctly.")

# ── GUI Setup ───────────────────────────────────────────────────────────────
root = tk.Tk()
root.title("Chess Decoder - Fixed")
root.geometry("800x450")
root.configure(bg="#FFFFFF")

container = tk.Frame(root, bg="#CCCCCC", bd=2, highlightbackground="#888888", highlightthickness=2)
container.place(relx=0.5, rely=0.5, anchor="center", width=750, height=400)

inner_box = tk.Frame(container, bg="#EEEEEE", bd=1, relief="solid")
inner_box.place(relx=0.5, rely=0.5, anchor="center", width=680, height=330)

message_label = tk.Label(inner_box, text="Click 'X' to decode", 
                         font=("Arial", 18), bg="#EEEEEE", wraplength=600)
message_label.pack(expand=True)

close_btn = tk.Button(root, text="X", font=("Times", 24, "bold"), 
                      bg="#CC0000", fg="white", bd=0, width=2, height=1,
                      command=run_decoding)
close_btn.place(x=700, y=10)

root.mainloop()