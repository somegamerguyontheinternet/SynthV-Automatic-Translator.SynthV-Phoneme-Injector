#!/usr/bin/env python3
"""
Generate modified CLF files for SynthV Basic.

Replaces the English phonemizer's phone definitions and dictionary
so it outputs Japanese phoneme names instead of ARPAbet.

ARPAbet indices (0-47) are preserved so the JSM binary transition
data still works. Only the display/lookup names change.
"""

import os
import re
import shutil

# ── ARPAbet → Japanese phoneme mapping ──────────────────────────────
# Same order as english-arpabet-phones.txt (48 entries, 0-indexed).
# Name at each index becomes the Japanese equivalent.
# Type (vowel/stop/etc.) is kept from the original English file.

ARPABET_TO_JAPANESE = [
    # Index 0-7
    ("a",   "vowel"),       # aa → a
    ("a",   "vowel"),       # ae → a
    ("a",   "vowel"),       # ah → a
    ("o",   "vowel"),       # ao → o
    ("a",   "diphthong"),   # aw → a (best single-vowel approximation)
    ("a",   "vowel"),       # ax (schwa) → a
    ("a",   "diphthong"),   # ay → a
    ("b",   "stop"),        # b → b
    # Index 8-15
    ("ch",  "affricate"),   # ch → ch
    ("d",   "stop"),        # d → d
    ("r",   "liquid"),      # dx (flap) → r
    ("ch",  "affricate"),   # dr → ch (no dr cluster in Japanese)
    ("z",   "fricative"),   # dh (voiced th) → z
    ("e",   "vowel"),       # eh → e
    ("a",   "vowel"),       # er (r-colored) → a
    ("e",   "diphthong"),   # ey → e
    # Index 16-23
    ("f",   "fricative"),   # f → f
    ("g",   "stop"),        # g → g
    ("h",   "aspirate"),    # hh → h
    ("i",   "vowel"),       # ih → i
    ("i",   "vowel"),       # iy → i
    ("j",   "affricate"),   # jh → j
    ("k",   "stop"),        # k → k
    ("r",   "liquid"),      # l → r
    # Index 24-31
    ("m",   "nasal"),       # m → m
    ("n",   "nasal"),       # n → n
    ("n",   "nasal"),       # ng → n (no ng in Japanese)
    ("o",   "diphthong"),   # ow → o
    ("o",   "diphthong"),   # oy → o
    ("p",   "stop"),        # p → p
    ("cl",  "stop"),        # q (glottal stop) → cl
    ("r",   "semivowel"),   # r → r
    # Index 32-39
    ("s",   "fricative"),   # s → s
    ("sh",  "fricative"),   # sh → sh
    ("t",   "stop"),        # t → t
    ("ch",  "affricate"),   # tr → ch (no tr cluster in Japanese)
    ("s",   "fricative"),   # th (voiceless) → s
    ("u",   "vowel"),       # uh → u
    ("u",   "vowel"),       # uw → u
    ("v",   "fricative"),   # v → v
    # Index 40-47
    ("w",   "semivowel"),   # w → w
    ("y",   "semivowel"),   # y → y
    ("z",   "fricative"),   # z → z
    ("sh",  "fricative"),   # zh → sh
    ("pau", "silence"),     # pau → pau
    ("sil", "silence"),     # sil → sil
    ("cl",  "stop"),        # cl → cl
    ("br",  "silence"),     # br → br
]

assert len(ARPABET_TO_JAPANESE) == 48, f"Expected 48 entries, got {len(ARPABET_TO_JAPANESE)}"

# ── Read original ARPAbet phoneme list to extract raw names ─────────
def read_arpabet_names(phones_path):
    names = []
    with open(phones_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            name = line.split()[0]  # first token is the phoneme name
            names.append(name)
    return names

# ── Generate modified english-arpabet-phones.txt ────────────────────
def generate_modified_phones(output_path):
    arpabet_names = read_arpabet_names(
        r"C:\Program Files\Synthesizer V Studio Basic\clf-data\english-arpabet-phones.txt"
    )
    assert len(arpabet_names) == 48

    with open(output_path, "w", encoding="utf-8") as f:
        for i, (jp_name, jp_type) in enumerate(ARPABET_TO_JAPANESE):
            f.write(f"{jp_name} {jp_type}\n")

    print(f"Generated {output_path} ({len(ARPABET_TO_JAPANESE)} entries)")

# ── Build ARPAbet→Japanese replacement dict (with stress digits) ────
def build_replacement_dict():
    arpabet_names = read_arpabet_names(
        r"C:\Program Files\Synthesizer V Studio Basic\clf-data\english-arpabet-phones.txt"
    )
    repl = {}
    for i, name in enumerate(arpabet_names):
        jp_name = ARPABET_TO_JAPANESE[i][0]
        # With stress digits: aa0→a, aa1→a, aa2→a
        repl[name + "0"] = jp_name
        repl[name + "1"] = jp_name
        repl[name + "2"] = jp_name
        # Without stress digit: aa→a
        repl[name] = jp_name
    return repl

# ── Generate modified cmudict-07b.txt ───────────────────────────────
def generate_modified_cmudict(output_path):
    src_path = r"C:\Program Files\Synthesizer V Studio Basic\clf-data\cmudict-07b.txt"
    repl = build_replacement_dict()

    # Build a regex that matches any ARPAbet token (with optional stress digit)
    arpabet_names = read_arpabet_names(
        r"C:\Program Files\Synthesizer V Studio Basic\clf-data\english-arpabet-phones.txt"
    )
    # Sort by length descending so "aa" matches before "a"
    sorted_names = sorted(arpabet_names, key=len, reverse=True)
    pattern = re.compile(r'\b(' + '|'.join(re.escape(n) + r'[012]?' for n in sorted_names) + r')\b')

    lines_written = 0
    with open(src_path, "r", encoding="utf-8") as fin, \
         open(output_path, "w", encoding="utf-8") as fout:
        for line in fin:
            stripped = line.rstrip("\n")
            # Comment lines and blank lines: copy as-is
            if stripped.startswith(";;;") or stripped.startswith(";") or not stripped.strip():
                fout.write(line)
                continue

            # Data lines: WORD  PHONEME1 PHONEME2 ...
            # Some words have variant tags like WORD(1)
            # Split on two+ spaces to separate word from phonemes
            parts = re.split(r'  +', stripped, maxsplit=1)
            if len(parts) != 2:
                # Weird line, copy as-is
                fout.write(line)
                continue

            word_part = parts[0]
            phoneme_str = parts[1]

            # Replace each ARPAbet token with Japanese equivalent
            new_phonemes = pattern.sub(lambda m: repl.get(m.group(0), m.group(0)), phoneme_str)

            fout.write(f"{word_part}  {new_phonemes}\n")
            lines_written += 1

    print(f"Generated {output_path} ({lines_written} dictionary entries processed)")

# ── Generate mapping reference file ─────────────────────────────────
def generate_mapping_reference(output_path):
    arpabet_names = read_arpabet_names(
        r"C:\Program Files\Synthesizer V Studio Basic\clf-data\english-arpabet-phones.txt"
    )
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("Index  ARPAbet  →  Japanese\n")
        f.write("─" * 40 + "\n")
        for i, (jp_name, jp_type) in enumerate(ARPABET_TO_JAPANESE):
            f.write(f"{i:3d}    {arpabet_names[i]:6s} →  {jp_name} ({jp_type})\n")
    print(f"Generated mapping reference: {output_path}")

# ── Main ────────────────────────────────────────────────────────────
if __name__ == "__main__":
    out_dir = r"C:\Users\jamie\OneDrive\Documents\Default Project\synthv_phoneme_injector\modified_clf"
    os.makedirs(out_dir, exist_ok=True)

    generate_modified_phones(os.path.join(out_dir, "english-arpabet-phones.txt"))
    generate_modified_cmudict(os.path.join(out_dir, "cmudict-07b.txt"))
    generate_mapping_reference(os.path.join(out_dir, "mapping_reference.txt"))

    print("\nDone! Modified CLF files are in:", out_dir)
    print("Files to deploy:")
    print("  english-arpabet-phones.txt  →  clf-data/")
    print("  cmudict-07b.txt             →  clf-data/")
