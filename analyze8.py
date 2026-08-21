import struct, re

SVP_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\recovery\29_Jul_2026_db988771.svp"

with open(SVP_PATH, "rb") as f:
    data = f.read()

print(f"SVP size: {len(data)} bytes")
print(f"First 16 bytes: {data[:16].hex(' ')}")

# Check if it's a protobuf, msgpack, or custom format
# Look for length-prefixed strings
print("\n=== ALL READABLE STRINGS IN SVP ===")
strings = re.findall(rb'[\x20-\x7e]{3,}', data)
for s in strings:
    d = s.decode('ascii', errors='ignore')
    pos = data.find(s)
    print(f"  @{pos:#06x}: {d}")

# Look for phoneme-like strings
print("\n=== PHONEME-ISH STRINGS ===")
for s in strings:
    d = s.decode('ascii', errors='ignore').lower()
    if any(p in d for p in ['sil', 'pau', 'br', 'vowel', 'stop', 'fric', 'affr']):
        pos = data.find(s)
        print(f"  @{pos:#06x}: {d}")
