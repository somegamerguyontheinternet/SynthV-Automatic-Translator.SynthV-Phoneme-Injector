import struct

VB_PATH = r"C:\Users\jamie\OneDrive\Documents\Dreamtonics\Synthesizer V Studio\databases\Kasane_Teto_(Lite)\voice.100.nofs"

with open(VB_PATH, "rb") as f:
    data = f.read()

# Look at the raw bytes around the ARPAbet table start
# ARPAbet header "bet-phones" starts at 0x1ba0
# Let me dump the exact bytes from 0x1ba0 to 0x1bd0 to see the structure

print("=== RAW ARPABET TABLE HEADER + FIRST ENTRIES ===")
for off in range(0x1ba0, 0x1c20, 1):
    b = data[off]
    ch = chr(b) if 32 <= b < 127 else '.'
    if off % 16 == 0:
        print(f"\n{off:#06x}: ", end="")
    print(f"{b:02x}({ch}) ", end="")
print()

# Similarly for Japanese table
print("\n=== RAW JAPANESE TABLE HEADER + FIRST ENTRIES ===")
for off in range(0x1144, 0x1200, 1):
    b = data[off]
    ch = chr(b) if 32 <= b < 127 else '.'
    if off % 16 == 0:
        print(f"\n{off:#06x}: ", end="")
    print(f"{b:02x}({ch}) ", end="")
print()

# Look at the header "multi" section
print("\n=== 'multi' SECTION ===")
multi_off = data.find(b"multi", 0x1000)
print(f"Found 'multi' at: {multi_off:#x}")
for off in range(multi_off, multi_off + 64):
    b = data[off]
    ch = chr(b) if 32 <= b < 127 else '.'
    if (off - multi_off) % 16 == 0:
        print(f"\n{off:#06x}: ", end="")
    print(f"{b:02x}({ch}) ", end="")
print()
