#!/usr/bin/env python3
"""
SynthV multi-language phoneme mapping system.

For English source: uses direct ARPAbet -> target phoneme mappings.
For other sources: uses espeak-ng -> IPA -> target phoneme mappings.
"""

import re

SYNTHV_LANGUAGES = {
    "english": {
        "name": "English (ARPAbet)",
        "phones_file": "english-arpabet-phones.txt",
        "dict_file": "cmudict-07b.txt",
        "phonemes": {
            "aa": "\u0251", "ae": "\u00e6", "ah": "\u028c", "ao": "\u0254",
            "aw": "a\u028a", "ax": "\u0259", "ay": "a\u026a",
            "b": "b", "ch": "t\u0283", "d": "d",
            "dx": "\u027e", "dr": "d\u0292", "dh": "\u00f0",
            "eh": "\u025b", "er": "\u025d", "ey": "e\u026a",
            "f": "f", "g": "g", "hh": "h",
            "ih": "\u026a", "iy": "i", "jh": "d\u0292",
            "k": "k", "l": "l", "m": "m",
            "n": "n", "ng": "\u014b", "ow": "o\u028a",
            "oy": "o\u026a", "p": "p", "q": "\u0294",
            "r": "\u0279", "s": "s", "sh": "\u0283",
            "t": "t", "tr": "t\u027c", "th": "\u03b8",
            "uh": "\u028c", "uw": "u", "v": "v",
            "w": "w", "y": "j", "z": "z", "zh": "\u0292",
            "pau": "_", "sil": "_", "cl": "_", "br": "_",
        },
    },
    "japanese": {
        "name": "Japanese (Romaji)",
        "phones_file": "japanese-romaji-phones.txt",
        "dict_file": "japanese-romaji-dict.txt",
        "phonemes": {
            "a": "a", "i": "i", "u": "u", "e": "e", "o": "o",
            "N": "\u014b",
            "cl": "_", "t": "t", "d": "d",
            "s": "s", "sh": "\u0283", "j": "d\u0256",
            "z": "z", "ts": "t\u0361s",
            "k": "k", "kw": "k\u02b7", "g": "g", "gw": "g\u02b7",
            "h": "h", "b": "b", "p": "p", "f": "\u03c6",
            "ch": "t\u0283",
            "ry": "\u0279\u02b0", "ky": "k\u02b0", "py": "p\u02b0",
            "dy": "d\u02b0", "ty": "t\u02b0",
            "ny": "\u0272", "hy": "h\u02b0", "my": "m\u02b0",
            "gy": "g\u02b0", "by": "b\u02b0",
            "n": "n", "m": "m", "r": "\u027e",
            "w": "w", "v": "v", "y": "j",
            "pau": "_", "sil": "_", "br": "_",
        },
    },
    "spanish": {
        "name": "Spanish (X-SAMPA)",
        "phones_file": "spanish-xsampa-phones.txt",
        "dict_file": "spanish-xsampa-dict.txt",
        "phonemes": {
            "a": "a", "e": "e", "i": "i", "o": "o", "u": "u",
            "U": "\u028a", "I": "\u026a", "y": "j",
            "ll": "\u028e",
            "b": "b", "B": "\u03b2", "d": "d", "D": "\u00f0",
            "g": "g", "k": "k", "p": "p", "t": "t",
            "l": "l", "rr": "r", "r": "\u027e",
            "m": "m", "n": "n", "N": "\u014b", "J": "\u0272",
            "f": "f", "s": "s", "C": "\u03b8", "sh": "\u0283",
            "ch": "t\u0283", "x": "x",
        },
    },
    "mandarin": {
        "name": "Mandarin (X-SAMPA)",
        "phones_file": "mandarin-xsampa-phones.txt",
        "dict_file": "mandarin-xsampa-dict.txt",
        "phonemes": {
            "a": "a", "A": "\u0251", "o": "o", "@": "\u0259",
            "e": "\u025b", "7": "\u025c", "U": "\u028a", "u": "u",
            "i": "i", "i\\": "\u0268", "i`": "\u0250", "y": "y",
            "AU": "a\u028a", "@U": "\u0259\u028a",
            "ia": "ia", "iA": "i\u0251", "iAU": "i\u0251\u028a",
            "ie": "i\u025b", "iE": "i\u025b", "iU": "i\u028a",
            "i@U": "i\u0259\u028a", "y{": "y\u025b", "yE": "y\u025b",
            "ua": "u\u0251", "uA": "u\u0251", "u@": "u\u0259",
            "ue": "ue", "uo": "uo",
            ":\\i": "\u0250", "r\\`": "\u0280", ":n": "n", "N": "\u014b",
            "p": "p", "ph": "p\u02b0", "t": "t", "th": "t\u02b0",
            "k": "k", "kh": "k\u02b0",
            "ts\\": "t\u0361s\u0325", "ts": "t\u0361s",
            "tsh": "t\u0361s\u02b0", "ts`": "\u0282", "ts`h": "\u0282\u02b0",
            "x": "x", "f": "f", "s": "s", "s`": "\u0255",
            "ts\\h": "t\u0361s\u0325\u02b0", "s\\": "\u0285",
            "m": "m", "n": "n", "l": "l",
            "z`": "\u0290", "w": "w", "j": "j",
            "pau": "_", "sil": "_", "cl": "_", "br": "_",
        },
    },
    "cantonese": {
        "name": "Cantonese (X-SAMPA)",
        "phones_file": "cantonese-xsampa-phones.txt",
        "dict_file": "cantonese-xsampa-dict.txt",
        "phonemes": {
            "ts": "t\u0361s", "tsh": "t\u0361s\u02b0",
            "f": "f", "h": "h", "s": "s",
            "l": "l", "m": "m", "n": "n", "N": "\u014b",
            "w": "w", "j": "j",
            "p": "p", "ph": "p\u02b0", "t": "t", "th": "t\u02b0",
            "k": "k", "kh": "k\u02b0", "kw": "k\u02b7", "kwh": "k\u02b7\u02b0",
            "a": "a", "6": "\u0252", "E": "\u025b", "e": "e",
            "i": "i", "I": "\u026a", "O": "\u0254", "o": "o",
            "u": "u", "U": "\u028a", "9": "\u025c", "8": "\u0275",
            "y": "y", "m=": "m\u0325", "N=": "\u014b\u0325",
            ":i": "i\u030a", ":u": "u\u030a", ":m": "m\u030a",
            ":n": "n\u030a", ":N": "\u014b\u030a",
            ":p_}": "p\u0325", ":t_}": "t\u0325", ":k_}": "k\u0325",
            "pau": "_", "sil": "_", "cl": "_", "br": "_",
        },
    },
    "korean": {
        "name": "Korean (X-SAMPA, SV2)",
        "phones_file": "korean-xsampa-phones.txt",
        "dict_file": "korean-xsampa-dict.txt",
        "phonemes": {
            "a": "a", "e": "e", "i": "i", "o": "o", "u": "u",
            "w": "w", "y": "j",
            "p": "p", "t": "t", "k": "k",
            "ph": "p\u02b0", "th": "t\u02b0", "kh": "k\u02b0",
            "b": "b", "d": "d", "g": "g",
            "m": "m", "n": "n", "N": "\u014b",
            "l": "l", "r": "\u027e",
            "s": "s", "sh": "\u0283",
            "j": "d\u0256", "ch": "t\u0283",
            "pau": "_", "sil": "_", "cl": "_", "br": "_",
        },
    },
}

_ARPABET_TO_IPA = SYNTHV_LANGUAGES["english"]["phonemes"]

# ── ARPAbet -> target language phoneme mappings ──────────────────────
# Used when source is English (CMUdict ARPAbet). These bypass IPA entirely.

_ARPABET_JAPANESE = {
    "aa": ["a"], "ae": ["a"], "ah": ["a"], "ao": ["o"],
    "aw": ["a", "u"], "ax": ["a"], "ay": ["a", "i"],
    "b": ["b"], "ch": ["ch"], "d": ["d"],
    "dx": ["r"], "dr": ["d", "r"], "dh": ["z"],
    "eh": ["e"], "er": ["a", "r"], "ey": ["e", "i"],
    "f": ["f"], "g": ["g"], "hh": ["h"],
    "ih": ["i"], "iy": ["i"], "jh": ["j"],
    "k": ["k"], "l": ["r"], "m": ["m"],
    "n": ["n"], "ng": ["N", "g"], "ow": ["o", "u"],
    "oy": ["o", "i"], "p": ["p"],
    "r": ["r"], "s": ["s"], "sh": ["sh"],
    "t": ["t"], "tr": ["t", "r"], "th": ["s"],
    "uh": ["a"], "uw": ["u"], "v": ["v"],
    "w": ["w"], "y": ["y"], "z": ["z"], "zh": ["j"],
}

_ARPABET_SPANISH = {
    "aa": ["a"], "ae": ["a"], "ah": ["a"], "ao": ["o"],
    "aw": ["a", "u"], "ax": ["a"], "ay": ["a", "i"],
    "b": ["b"], "ch": ["ch"], "d": ["d"],
    "dx": ["r"], "dr": ["d", "r"], "dh": ["D"],
    "eh": ["e"], "er": ["e"], "ey": ["e", "i"],
    "f": ["f"], "g": ["g"], "hh": ["x"],
    "ih": ["i"], "iy": ["i"], "jh": ["y"],
    "k": ["k"], "l": ["l"], "m": ["m"],
    "n": ["n"], "ng": ["N"], "ow": ["o", "u"],
    "oy": ["o", "i"], "p": ["p"],
    "r": ["rr"], "s": ["s"], "sh": ["sh"],
    "t": ["t"], "tr": ["t", "r"], "th": ["s"],
    "uh": ["u"], "uw": ["u"], "v": ["b"],
    "w": ["u", "i"], "y": ["i"], "z": ["s"], "zh": ["y"],
}

_ARPABET_MANDARIN = {
    "aa": ["a"], "ae": ["a"], "ah": ["a"], "ao": ["AU"],
    "aw": ["AU"], "ax": ["@U"], "ay": ["a", "i"],
    "b": ["p"], "ch": ["ts`"], "d": ["t"],
    "dx": ["l"], "dr": ["t"], "dh": ["s"],
    "eh": ["e"], "er": ["@U"], "ey": ["iE"],
    "f": ["f"], "g": ["k"], "hh": ["x"],
    "ih": ["i"], "iy": ["i"], "jh": ["ts`"],
    "k": ["kh"], "l": ["l"], "m": ["m"],
    "n": ["n"], "ng": ["N"], "ow": ["@U"],
    "oy": ["o", "i"], "p": ["ph"],
    "r": ["l"], "s": ["s"], "sh": ["s`"],
    "t": ["t"], "tr": ["tsh"], "th": ["s"],
    "uh": ["U"], "uw": ["u"], "v": ["w"],
    "w": ["w"], "y": ["j"], "z": ["ts"], "zh": ["ts`"],
}

_ARPABET_CANTONESE = {
    "aa": ["a"], "ae": ["E"], "ah": ["a"], "ao": ["a", "u"],
    "aw": ["a", "u"], "ax": ["E"], "ay": ["a", "i"],
    "b": ["p"], "ch": ["ts"], "d": ["t"],
    "dx": ["l"], "dr": ["t", "l"], "dh": ["t"],
    "eh": ["E"], "er": ["E"], "ey": ["e", "i"],
    "f": ["f"], "g": ["k"], "hh": ["h"],
    "ih": ["i"], "iy": ["i"], "jh": ["ts"],
    "k": ["kh"], "l": ["l"], "m": ["m"],
    "n": ["n"], "ng": ["N"], "ow": ["O", "u"],
    "oy": ["O", "i"], "p": ["ph"],
    "r": ["l"], "s": ["s"], "sh": ["s"],
    "t": ["t"], "tr": ["t", "l"], "th": ["s"],
    "uh": ["U"], "uw": ["u"], "v": ["p"],
    "w": ["w"], "y": ["j"], "z": ["ts"], "zh": ["ts"],
}

ARPABET_TARGET = {
    "japanese": _ARPABET_JAPANESE,
    "spanish": _ARPABET_SPANISH,
    "mandarin": _ARPABET_MANDARIN,
    "cantonese": _ARPABET_CANTONESE,
}

# ── Source language -> target language phoneme mappings ───────────────
# Used when source is NOT English (e.g., Japanese romaji -> English ARPAbet)

# Values MUST be lowercase: SynthV's cmudict stores ARPAbet in lowercase.
# "r" is hard R; the Japanese flapped R uses "dx".
_JAPANESE_TO_ENGLISH = {
    "a": "aa", "i": "iy", "u": "uw", "e": "eh", "o": "ow",
    "N": "n",
    "cl": "", "t": "t", "d": "d",
    "s": "s", "sh": "sh", "j": "jh", "z": "z",
    "ts": "t s", "k": "k", "kw": "k w", "g": "g", "gw": "g w",
    "h": "hh", "b": "b", "p": "p", "f": "f",
    "ch": "ch", "r": "l", "n": "n", "m": "m",
    "w": "w", "v": "v", "y": "y",
    "ry": "l y", "ky": "k y", "py": "p y",
    "dy": "d y", "ty": "t y", "ny": "n y",
    "hy": "hh y", "my": "m y", "gy": "g y", "by": "b y",
    "pau": "", "sil": "", "br": "",
}

_JAPANESE_TO_MANDARIN = {
    "a": "a", "i": "i", "u": "U", "e": "e", "o": "o",
    "N": "N",
    "t": "t", "d": "t", "s": "s", "sh": "s`",
    "j": "ts`", "z": "ts", "ts": "ts",
    "k": "kh", "g": "k", "h": "x",
    "b": "p", "p": "ph", "f": "f",
    "ch": "ts`", "r": "l", "n": "n", "m": "m",
    "w": "w", "v": "w", "y": "j",
    "ky": "kh j", "gy": "k j", "ty": "th j", "dy": "t j",
    "ny": "n j", "hy": "x j", "my": "m j", "by": "p j",
    "py": "ph j", "ry": "l j",
    "kw": "kh w", "gw": "k w",
    "cl": "",
    "pau": "pau", "sil": "sil", "br": "br",
}

_JAPANESE_TO_SPANISH = {
    "a": "a", "i": "i", "u": "u", "e": "e", "o": "o",
    "N": "n",
    "t": "t", "d": "d", "s": "s", "sh": "sh",
    "j": "y", "z": "s", "ts": "s",
    "k": "k", "g": "g", "h": "x",
    "b": "b", "p": "p", "f": "f",
    "ch": "ch", "r": "rr", "n": "n", "m": "m",
    "w": "u", "v": "b", "y": "y",
    "ky": "k j", "gy": "g j", "ty": "t j", "dy": "d j",
    "ny": "J", "hy": "x j", "my": "m j", "by": "b j",
    "py": "p j", "ry": "rr y",
    "kw": "k u", "gw": "g u",
    "cl": "",
    "pau": "pau", "sil": "sil", "br": "br",
}

_JAPANESE_TO_CANTONESE = {
    "a": "a", "i": "i", "u": "u", "e": "e", "o": "o",
    "N": "N",
    "t": "t", "d": "t", "s": "s", "sh": "s",
    "j": "ts", "z": "ts", "ts": "ts",
    "k": "k", "g": "k", "h": "h",
    "b": "p", "p": "p", "f": "f",
    "ch": "ts", "r": "l", "n": "n", "m": "m",
    "w": "w", "v": "f", "y": "j",
    "ky": "k j", "gy": "k j", "ty": "t j", "dy": "t j",
    "ny": "n j", "hy": "h j", "my": "m j", "by": "p j",
    "py": "p j", "ry": "l j",
    "kw": "kw", "gw": "k w",
    "cl": "",
    "pau": "pau", "sil": "sil", "br": "br",
}

SOURCE_TO_TARGET = {
    ("japanese", "english"): _JAPANESE_TO_ENGLISH,
    ("japanese", "mandarin"): _JAPANESE_TO_MANDARIN,
    ("japanese", "spanish"): _JAPANESE_TO_SPANISH,
    ("japanese", "cantonese"): _JAPANESE_TO_CANTONESE,
}

# ── IPA normalization ───────────────────────────────────────────────

def _clean_espeak_ipa(raw):
    """Strip espeak stress/length/language tags, return clean IPA."""
    s = raw
    s = re.sub(r'\(.*?\)', '', s)
    s = s.replace('\u02c8', '')
    s = s.replace('\u02cc', '')
    s = s.replace('\u02d0', '')
    s = s.replace('\u02d1', '')
    s = s.replace('ː', '')
    s = re.sub(r'[0-9]', '', s)
    s = s.replace('_', ' ')
    s = re.sub(r'\s+', ' ', s).strip()
    return s


# ── IPA → target language phoneme (greedy longest-match) ────────────

def _build_ipa_table(target_lang):
    """Build sorted IPA lookup table for a target language."""
    if target_lang not in SYNTHV_LANGUAGES:
        return []
    phonemes = SYNTHV_LANGUAGES[target_lang]["phonemes"]
    entries = []
    for phoneme, ipa in phonemes.items():
        if ipa == "_":
            continue
        entries.append((ipa, phoneme))
    entries.sort(key=lambda x: len(x[0]), reverse=True)
    return entries


def _decompose_ipa(ipa_string, target_lang):
    """Decompose multi-phoneme IPA characters before greedy matching."""
    if target_lang != "japanese":
        return ipa_string

    phonemes = SYNTHV_LANGUAGES[target_lang]["phonemes"]
    target_ipas = set(phonemes.values())

    DECOMPOSE = {
        "\u025d": "\u0259\u0279",
    }

    out = []
    for ch in ipa_string:
        if ch in DECOMPOSE and ch not in target_ipas:
            out.extend(DECOMPOSE[ch])
        else:
            out.append(ch)
    return "".join(out)


MULTI_PHONEME = {
    "japanese": {
        "\u014b": ["N", "g"],
    },
}


def ipa_to_target_phoneme(ipa_string, target_lang):
    """Convert an IPA string to target-language phonemes (greedy matching)."""
    ipa_string = _decompose_ipa(ipa_string, target_lang)
    table = _build_ipa_table(target_lang)
    multi = MULTI_PHONEME.get(target_lang, {})
    result = []
    i = 0
    while i < len(ipa_string):
        matched = False
        for ipa_code, phoneme in table:
            if ipa_string[i:i+len(ipa_code)] == ipa_code:
                if ipa_code in multi:
                    result.extend(multi[ipa_code])
                else:
                    result.append(phoneme)
                i += len(ipa_code)
                matched = True
                break
        if not matched:
            ch = ipa_string[i]
            approx = _approximate_ipa(ch, target_lang)
            if approx:
                result.append(approx)
            i += 1
    return result


def _approximate_ipa(ch, target_lang):
    """Fall back to closest phoneme when exact IPA match fails."""
    if target_lang == "english":
        # English targets lowercase ARPAbet (matches SynthV's cmudict);
        # taps/flaps use "dx", hard R keeps "r".
        ENGLISH = {
            "a": "aa", "\u0250": "aa", "\u0251": "aa", "\u00e6": "ae",
            "\u028c": "ah", "\u0259": "ah", "\u025c": "er", "\u025d": "er",
            "o": "ow", "\u0254": "ao", "\u00f8": "er", "\u0153": "er",
            "e": "eh", "\u025b": "eh", "i": "iy", "\u026a": "ih",
            "y": "iy", "\u028f": "iy", "\u0268": "iy", "u": "uw",
            "\u028a": "uh", "\u00fc": "uw",
            "x": "hh", "\u00e7": "hh", "\u03c7": "hh", "\u0295": "",
            "\u03b2": "v", "\u0263": "g", "\u0272": "n",
            "\u0255": "sh", "\u0291": "zh", "\u028e": "y",
            "\u0279": "r", "\u027b": "r", "\u027e": "dx", "\u027d": "dx",
            "\u028d": "w", "\u0275": "ow",
            "l": "l", "r": "r", "j": "y", "w": "w",
            "t": "t", "d": "d", "k": "k", "g": "g", "p": "p", "b": "b",
            "m": "m", "n": "n", "\u014b": "ng", "s": "s", "z": "z",
            "f": "f", "v": "v", "h": "hh",
            "\u0283": "sh", "\u0292": "zh", "\u03b8": "th", "\u00f0": "dh",
            "\u0288": "t", "\u0256": "d", "\u0273": "n", "\u0282": "sh",
            "\u0290": "zh", "\u026d": "l", "\u0279": "r",
            "\u02b0": "", "\u02b7": "", "\u02b8": "",
        }
        return ENGLISH.get(ch, "")

    FAMILIAR = {
        "\u00e6": "a", "\u0251": "a", "\u025b": "e", "\u0254": "o",
        "\u028c": "a", "\u0259": "a", "\u025c": "a", "\u0275": "o",
        "\u026a": "i", "\u028a": "u", "\u0252": "o", "\u0276": "a",
        "\u0250": "a", "\u0268": "i", "\u00f8": "o", "\u0153": "e",
        "\u00fc": "u", "\u00fd": "i", "\u028f": "i",
        "\u0283": "sh", "\u0292": "z",
        "t\u0361s": "ts", "d\u0256": "j", "d\u0292": "j",
        "t\u0283": "ch", "d\u0292": "j",
        "\u014b": "n", "\u0272": "n", "\u027e": "r", "\u0281": "r",
        "\u03b8": "s", "\u00f0": "z", "\u03c6": "f", "\u03b2": "b",
        "\u027c": "r", "\u0280": "r", "\u0255": "s", "\u0285": "s",
        "\u0282": "s", "\u0290": "z", "\u027a": "r", "\u028e": "j",
        "\u0294": "a", "\u02b0": "", "\u02b7": "",
        "\u025d": "a", "\u025c": "a",
        "\u0279": "r", "\u028e": "j",
        "l": "r", "r": "r", "j": "y", "w": "w",
        "t": "t", "d": "d", "k": "k", "g": "g",
        "p": "p", "b": "b", "m": "m", "n": "n", "s": "s", "z": "z",
        "f": "f", "v": "v", "h": "h",
        "x": "h", "q": "k", "\u0295": "a",
    }
    return FAMILIAR.get(ch, "")


# ── Main conversion ──────────────────────────────────────────────────

def arpabet_to_target(phoneme_list, target_lang):
    """Convert ARPAbet phoneme list to target language phoneme list."""
    if target_lang in ARPABET_TARGET:
        table = ARPABET_TARGET[target_lang]
        result = []
        for ph in phoneme_list:
            key = ph.lower().rstrip("012")
            result.extend(table.get(key, []))
        return result

    stripped = [p.lower().rstrip("012") for p in phoneme_list]
    ipa = "".join(_ARPABET_TO_IPA.get(p, "") for p in stripped if p in _ARPABET_TO_IPA)
    return ipa_to_target_phoneme(ipa, target_lang)


def get_phoneme_inventory(lang_key):
    """Return list of (phoneme, ipa) tuples for a language."""
    if lang_key not in SYNTHV_LANGUAGES:
        return []
    return [(p, ipa) for p, ipa in SYNTHV_LANGUAGES[lang_key]["phonemes"].items()
            if ipa != "_"]


def list_languages():
    """Print all supported languages."""
    for key, info in SYNTHV_LANGUAGES.items():
        count = len([p for p, ipa in info["phonemes"].items() if ipa != "_"])
        print(f"  {key:12s} - {info['name']} ({count} phonemes)")
