import re, struct

VB_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\databases\Kasane_Teto_(Lite)\voice.100.nofs"

with open(VB_PATH, "rb") as f:
    data = f.read()

# Extract readable strings around phoneme areas
print("=== PHONEME TABLE AREA (0x1000-0x3000) ===")
strings = re.findall(rb'[\x20-\x7e]{2,}', data[0x1000:0x3000])
for s in strings:
    d = s.decode('ascii', errors='ignore')
    pos = data.find(s, 0x1000)
    print(f"  @{pos:#06x}: {d}")

print("\n=== FULL PHONEME TABLE SCAN ===")
# Find all null-terminated ASCII strings in the first 0x5000 bytes
strings = re.findall(rb'[\x21-\x7e]{2,}', data[0:0x8000])
for s in strings:
    d = s.decode('ascii', errors='ignore')
    pos = data.find(s)
    if len(d) < 50:
        print(f"  @{pos:#06x}: {d}")

# Look for the structure: each phoneme entry seems to be a fixed-width string
# Let's check the pattern around 0x1bb2
print("\n=== RAW PHONEME TABLE (0x1ba0-0x1ce0) ===")
chunk = data[0x1ba0:0x1ce0]
for i in range(0, len(chunk), 16):
    hexline = ' '.join(f'{b:02x}' for b in chunk[i:i+16])
    ascii_line = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk[i:i+16])
    print(f"  {0x1ba0+i:#06x}: {hexline}  {ascii_line}")

# Check the Japanese phoneme area
print("\n=== RAW JAPANESE PHONEME AREA (0x10a0-0x1300) ===")
chunk = data[0x10a0:0x1300]
for i in range(0, len(chunk), 16):
    hexline = ' '.join(f'{b:02x}' for b in chunk[i:i+16])
    ascii_line = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk[i:i+16])
    print(f"  {0x10a0+i:#06x}: {hexline}  {ascii_line}")

# Look for the header format - what comes before the phoneme names
print("\n=== HEADER AREA (0x0000-0x0200) ===")
chunk = data[0x0000:0x0200]
for i in range(0, len(chunk), 16):
    hexline = ' '.join(f'{b:02x}' for b in chunk[i:i+16])
    ascii_line = ''.join(chr(b) if 32 <= b < 127 else '.' for b in chunk[i:i+16])
    print(f"  {i:#06x}: {hexline}  {ascii_line}")
