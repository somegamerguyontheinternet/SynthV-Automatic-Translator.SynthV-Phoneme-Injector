import struct

VB_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\databases\Kasane_Teto_(Lite)\voice.100.nofs"

with open(VB_PATH, "rb") as f:
    data = f.read()

# The phoneme table format is: [name_bytes] [type_byte] [00 00 00] = name_len + 4 bytes per entry
# ARPAbet entries are always 2-char names (padded with null), so 6 bytes each
# Japanese entries are 1-3 char names, so 5-7 bytes each

# Let's parse the ARPAbet table properly
arp_header = data.find(b"bet-phones")
print(f"ARPAbet header at: {arp_header:#x}")

# Header: "bet-phones0" + 00 00 00 + 02 00 00 00
# Then phoneme entries start
arp_data_start = arp_header + len(b"bet-phones0") + 4 + 4  # skip header, padding, and count
print(f"ARPAbet data starts at: {arp_data_start:#x}")

# Parse ARPAbet entries
print("\n=== ARPABET PHONEME TABLE ===")
arp_phonemes = []
i = arp_data_start
while i < len(data) and data[i:i+1] != b'\x00':
    # Read phoneme name (up to 4 bytes)
    name = b""
    j = i
    while j < len(data) and data[j] != 0x00 and j - i < 4:
        name += bytes([data[j]])
        j += 1
    
    if not name:
        break
    
    name_str = name.decode('ascii', errors='ignore')
    
    # Read type byte (after null terminator or right after name)
    # Looking at the pattern, the name is followed by a type byte then 3 null bytes
    # For 2-char ARPAbet names: [char0] [char1] [type] [00] [00] [00]
    entry_size = len(name) + 4  # name + type + 3 nulls
    type_byte = data[i + len(name)]
    
    # Check if this looks like a valid phoneme
    if name_str.isalpha() and len(name_str) <= 4:
        arp_phonemes.append({
            'offset': i,
            'name': name_str,
            'raw': data[i:i+entry_size].hex(' '),
            'type': type_byte,
            'size': entry_size
        })
        print(f"  @{i:#06x}: '{name_str}' (type={type_byte:#04x}, size={entry_size}) raw={data[i:i+entry_size].hex(' ')}")
    
    i += entry_size

# Parse Japanese table
jp_header = data.find(b"japanese-romaji-phones")
jp_data_start = jp_header + len(b"japanese-romaji-phones") + 4 + 4  # skip header, padding, and count

print(f"\n=== JAPANESE PHONEME TABLE ===")
jp_phonemes = []
i = jp_data_start
while i < len(data) and i < arp_header:  # Stop before ARPAbet table
    name = b""
    j = i
    while j < len(data) and data[j] != 0x00 and j - i < 4:
        name += bytes([data[j]])
        j += 1
    
    if not name:
        break
    
    name_str = name.decode('ascii', errors='ignore')
    entry_size = len(name) + 4
    type_byte = data[i + len(name)]
    
    if name_str.isalpha() and len(name_str) <= 4:
        jp_phonemes.append({
            'offset': i,
            'name': name_str,
            'raw': data[i:i+entry_size].hex(' '),
            'type': type_byte,
            'size': entry_size
        })
        print(f"  @{i:#06x}: '{name_str}' (type={type_byte:#04x}, size={entry_size}) raw={data[i:i+entry_size].hex(' ')}")
    
    i += entry_size

# Build ARPAbet -> Japanese mapping
print("\n=== ARPABET -> JAPANESE MAPPING ===")
arp_to_jp = {
    'aa': 'a', 'ae': 'e', 'ah': 'a', 'ao': 'o', 'aw': 'au',
    'ay': 'ai', 'eh': 'e', 'er': 'a', 'ey': 'e', 'ih': 'i',
    'iy': 'i', 'ow': 'o', 'oy': 'oi', 'uh': 'u', 'uw': 'u',
    'dx': 'cl', 'dr': 'd', 'dh': 'z', 'hh': 'h', 'jh': 'j',
    'ng': 'n', 'tr': 't', 'th': 's', 'zh': 'sh', 'q': 'cl',
    'l': 'r'
}

for arp, jp in arp_to_jp.items():
    print(f"  {arp} -> {jp}")
