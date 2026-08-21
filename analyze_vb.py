import struct

VB_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\databases\Kasane_Teto_(Lite)\voice.100.nofs"

with open(VB_PATH, "rb") as f:
    data = f.read()

print(f"Voicebank size: {len(data)} bytes")

# Find the phoneme tables
jp_header = data.find(b"japanese-romaji-phones")
arp_header = data.find(b"bet-phones")

print(f"\nJapanese phoneme table header at: {jp_header:#x}")
print(f"ARPAbet phoneme table header at: {arp_header:#x}")

# Analyze Japanese table
print("\n=== JAPANESE TABLE ===")
jp_start = jp_header
# Header structure: "japanese-romaji-phones" + padding + count
# Let's examine the bytes around the header
print("Raw header bytes:")
for i in range(32):
    print(f"  {jp_header+i:#06x}: {data[jp_header+i]:02x} ({chr(data[jp_header+i]) if 32 <= data[jp_header+i] < 127 else '.'})")

# Find the end of the Japanese table (look for next section marker)
jp_end = data.find(b"multi", jp_header + 10)
if jp_end == -1:
    jp_end = jp_header + 200  # fallback
print(f"\nJapanese table section ends at: {jp_end:#x}")

# Parse Japanese phonemes
print("\nJapanese phonemes:")
jp_phonemes = []
i = jp_header
while i < jp_end:
    # Look for ASCII characters that could be phoneme names
    if 0x20 <= data[i] < 0x7f:
        # Found readable character
        name = b""
        j = i
        while j < jp_end and 0x20 <= data[j] < 0x7f:
            name += bytes([data[j]])
            j += 1
        
        # Check if this looks like a phoneme (1-4 chars, lowercase)
        name_str = name.decode('ascii', errors='ignore')
        if 1 <= len(name_str) <= 4 and name_str.isalpha() and name_str.islower():
            # Look for sample offset after the name
            # Usually there's a null terminator and then some offset
            print(f"  @{i:#06x}: '{name_str}' ({name.hex(' ')})")
            # Store for later analysis
            jp_phonemes.append((i, name_str, name))
    i += 1

# Analyze ARPAbet table
print("\n=== ARPABET TABLE ===")
print("Raw header bytes:")
for i in range(32):
    print(f"  {arp_header+i:#06x}: {data[arp_header+i]:02x} ({chr(data[arp_header+i]) if 32 <= data[arp_header+i] < 127 else '.'})")

# Find the end of the ARPAbet table
arp_end = data.find(b"multi", arp_header + 10)
if arp_end == -1:
    arp_end = arp_header + 200
print(f"\nARPAbet table section ends at: {arp_end:#x}")

# Parse ARPAbet phonemes
print("\nARPAbet phonemes:")
arp_phonemes = []
i = arp_header
while i < arp_end:
    if 0x20 <= data[i] < 0x7f:
        name = b""
        j = i
        while j < arp_end and 0x20 <= data[j] < 0x7f:
            name += bytes([data[j]])
            j += 1
        
        name_str = name.decode('ascii', errors='ignore')
        if 1 <= len(name_str) <= 4 and name_str.isalpha() and name_str.islower():
            print(f"  @{i:#06x}: '{name_str}' ({name.hex(' ')})")
            arp_phonemes.append((i, name_str, name))
    i += 1

# Now look for patterns that might be sample offsets
# ARPAbet phonemes are usually longer (2 chars like "aa", "ae") while Japanese are shorter ("a", "i", "u")
print("\n=== LOOKING FOR SAMPLE OFFSET PATTERNS ===")

# Let's examine bytes around ARPAbet phonemes more carefully
print("\nARPAbet phoneme context (16 bytes around each):")
for pos, name, raw in arp_phonemes[:10]:  # First 10 for brevity
    context = data[pos-4:pos+len(raw)+12]
    print(f"  @{pos:#06x} '{name}': {context.hex(' ')}")

print("\nJapanese phoneme context (16 bytes around each):")
for pos, name, raw in jp_phonemes[:10]:
    context = data[pos-4:pos+len(raw)+12]
    print(f"  @{pos:#06x} '{name}': {context.hex(' ')}")
