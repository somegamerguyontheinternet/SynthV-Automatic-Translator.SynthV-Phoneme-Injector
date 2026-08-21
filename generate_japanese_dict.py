#!/usr/bin/env python3
"""
Generate expanded japanese-romaji-dict.txt that includes English words
mapped to Japanese phonemes.

This allows the Japanese phonemizer in SynthV to handle English text input
by looking up English words directly in the Japanese dictionary.
"""

import re
import os

# ── ARPAbet → Japanese phoneme mapping ──────────────────────────────
# Strip stress digits (0,1,2) then map to Japanese phoneme name.

ARPABET_TO_JAPANESE = {
    "aa": "a", "ae": "a", "ah": "a", "ao": "o",
    "aw": "a", "ax": "a", "ay": "a",
    "b": "b",
    "ch": "ch",
    "d": "d",
    "dx": "r", "dr": "ch",
    "dh": "z",
    "eh": "e", "er": "a", "ey": "e",
    "f": "f",
    "g": "g",
    "hh": "h",
    "ih": "i", "iy": "i",
    "jh": "j",
    "k": "k",
    "l": "r",
    "m": "m", "n": "n", "ng": "n",
    "ow": "o", "oy": "o",
    "p": "p",
    "q": "cl",
    "r": "r",
    "s": "s", "sh": "sh",
    "t": "t", "tr": "ch",
    "th": "s",
    "uh": "u", "uw": "u",
    "v": "v",
    "w": "w",
    "y": "y",
    "z": "z", "zh": "sh",
}

def parse_phonemes(phoneme_str):
    """Convert ARPAbet phoneme string to Japanese phoneme list."""
    tokens = phoneme_str.strip().split()
    result = []
    for tok in tokens:
        # Strip trailing stress digit
        base = tok.rstrip("012")
        jp = ARPABET_TO_JAPANESE.get(base)
        if jp:
            result.append(jp)
        else:
            return None  # Unknown phoneme, skip this entry
    return result

def read_cmudict(path):
    """Read CMUdict, return dict of word → ARPAbet phoneme list."""
    entries = {}
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith(";;;"):
                continue

            # Split on 2+ spaces to separate word from phonemes
            parts = re.split(r'  +', line, maxsplit=1)
            if len(parts) != 2:
                continue

            word_part = parts[0]
            phoneme_str = parts[1]

            # Skip variant entries like WORD(1) - keep only primary
            if "(" in word_part:
                continue

            # Lowercase the word, strip non-alpha except apostrophe/hyphen
            word = word_part.lower().strip()

            # Skip entries starting with non-alpha (symbols etc.)
            if not word or not word[0].isalpha():
                continue

            phonemes = parse_phonemes(phoneme_str)
            if phonemes:
                entries[word] = phonemes

    return entries

def generate_expanded_dict(output_path):
    cmudict_path = r"C:\Program Files\Synthesizer V Studio Basic\clf-data\cmudict-07b.txt"
    orig_dict_path = r"C:\Program Files\Synthesizer V Studio Basic\clf-data\japanese-romaji-dict.txt"

    # Read original Japanese dictionary
    orig_entries = []
    with open(orig_dict_path, "r", encoding="utf-8") as f:
        for line in f:
            orig_entries.append(line.rstrip("\n"))

    # Read CMUdict
    cmudict = read_cmudict(cmudict_path)
    print(f"Read {len(cmudict)} entries from CMUdict")

    # Build expanded dictionary
    with open(output_path, "w", encoding="utf-8") as f:
        # Write original Japanese entries first
        for entry in orig_entries:
            f.write(entry + "\n")

        # Add single Latin letter entries as fallback
        letter_map = {
            "a": "a", "b": "b", "c": "k", "d": "d", "e": "e",
            "f": "f", "g": "g", "h": "h", "i": "i", "j": "j",
            "k": "k", "l": "r", "m": "m", "n": "n", "o": "o",
            "p": "p", "q": "k", "r": "r", "s": "s", "t": "t",
            "u": "u", "v": "v", "w": "w", "x": "k s", "y": "y",
            "z": "z",
        }
        for letter, jp_phonemes in sorted(letter_map.items()):
            f.write(f"{letter} {jp_phonemes}\n")

        # Add common single-letter variants with consonant cluster handling
        f.write("ck k\n")
        f.write("ph f\n")
        f.write("sh sh\n")
        f.write("th s\n")
        f.write("ch ch\n")
        f.write("ng n\n")
        f.write("qu k w\n")

        # Write all CMUdict entries mapped to Japanese phonemes
        added = 0
        for word in sorted(cmudict.keys()):
            phonemes = cmudict[word]
            phoneme_str = " ".join(phonemes)
            f.write(f"{word} {phoneme_str}\n")
            added += 1

    print(f"Generated {output_path}")
    print(f"  - {len(orig_entries)} original Japanese entries")
    print(f"  - 32 single-letter/cluster entries")
    print(f"  - {added} English word entries from CMUdict")
    print(f"  - Total: {len(orig_entries) + 32 + added} entries")

if __name__ == "__main__":
    out_dir = r"C:\Users\jamie\OneDrive\Documents\Default Project\synthv_phoneme_injector\modified_clf"
    os.makedirs(out_dir, exist_ok=True)
    generate_expanded_dict(os.path.join(out_dir, "japanese-romaji-dict.txt"))
