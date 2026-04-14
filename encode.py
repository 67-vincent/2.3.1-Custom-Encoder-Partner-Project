import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageDraw, ImageTk

# --- Configuration (Must match Decoder) ---
BLOCK_SIZE = 20  
GRID_WIDTH = 16 
ANCHOR_COLOR = (255, 0, 0) # Solid Red

def create_encoded_image():
    msg = entry.get()
    if not msg:
        messagebox.showwarning("Empty", "Please enter a message!")
        return

    # Load the pawn image
    try:
        # Use .convert("RGBA") to handle transparency, then "RGB" for saving
        pawn_img = Image.open("pawn1.gif").convert("RGBA")
        pawn_img = pawn_img.resize((BLOCK_SIZE, BLOCK_SIZE))
    except FileNotFoundError:
        messagebox.showerror("Error", "pawn1.gif not found! Put it in this folder.")
        return

    # Convert message to bits
    bits = "".join(format(ord(c), '08b') for c in msg)
    bits += "00000000" 

    # Calculate image dimensions
    rows = (len(bits) // GRID_WIDTH) + 1
    img_w = (GRID_WIDTH + 4) * BLOCK_SIZE
    img_h = (rows + 4) * BLOCK_SIZE

    # Create background (White)
    img = Image.new('RGB', (img_w, img_h), color=(255, 255, 255))
    draw = ImageDraw.Draw(img)

    # 1. DRAW THE RED ANCHOR (Crucial for the decoder)
    # This draws a solid red square in the top-left area
    draw.rectangle([BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE*2-1, BLOCK_SIZE*2-1], fill=ANCHOR_COLOR)

    # 2. Draw the Chess Grid
    for i, bit in enumerate(bits):
        col = i % GRID_WIDTH
        row = i // GRID_WIDTH
        
        # Start data 1 block to the right of the anchor
        x = (col + 2) * BLOCK_SIZE
        y = (row + 1) * BLOCK_SIZE
        
        if bit == '1':
            # Create a white background for the pawn to handle transparency
            temp_bg = Image.new("RGBA", (BLOCK_SIZE, BLOCK_SIZE), (255, 255, 255, 255))
            temp_bg.paste(pawn_img, (0, 0), pawn_img)
            img.paste(temp_bg.convert("RGB"), (x, y))
        else:
            # Explicitly draw white for '0' bits
            draw.rectangle([x, y, x + BLOCK_SIZE - 1, y + BLOCK_SIZE - 1], fill=(255, 255, 255))

    img.save("output.png")
    render_preview(img)
    messagebox.showinfo("Success", "Your Message Was Encoded!")

def render_preview(img):
    photo = ImageTk.PhotoImage(img)
    img_display.config(image=photo)
    img_display.image = photo

# --- GUI Setup ---
root = tk.Tk()
root.title("Chess Piece Encoder")
root.geometry("500x600")

tk.Label(root, text="MESSAGE TO ENCODE:", font=("Arial", 10, "bold")).pack(pady=10)
entry = tk.Entry(root, width=40)
entry.pack(pady=5)

tk.Button(root, text="GENERATE CHESS GRID", command=create_encoded_image, 
          bg="#34495e", fg="white", font=("Arial", 10, "bold")).pack(pady=10)

img_display = tk.Label(root)
img_display.pack(pady=10)

root.mainloop()