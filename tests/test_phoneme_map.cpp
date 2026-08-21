// Test harness for dll/phoneme_map.cpp (multi-language any-to-any API).
// Build (MinGW):
//   gcc -O0 -g tests\test_phoneme_map.cpp dll\phoneme_map.cpp ^
//       -o build\test_phoneme_map.exe
#include <cstdio>
#include <cstring>
#include <cstdlib>
#include "../dll/phoneme_map.h"
#include "../dll/phoneme_tables.h"

static int g_failures = 0;

#define CHECK(cond, msg) do { \
    if (!(cond)) { printf("FAIL: %s\n", (msg)); g_failures++; } \
    else { printf("ok:   %s\n", (msg)); } \
} while (0)

static bool IsKnownTargetToken(const char* tok, int lang) {
    for (int i = 0; i < GENERATED_LANGUAGES[lang].count; i++) {
        if (strcmp(GENERATED_LANGUAGES[lang].entries[i].name, tok) == 0)
            return true;
    }
    return false;
}

static int CmpEq(const char* a, const char* b) {
    return strcmp(a, b) == 0 ? 0 : 1;
}

// Core invariant: for every (source, target) pair, converting any known
// source phoneme yields either NULL or an existing target-language token.
// This is the regression class that broke Mandarin before the rebuild
// (invented tokens like "Tc"/"TcH" that exist in no dictionary).
static void TestAllConversionsValid() {
    printf("\n== all-pairs conversion validity ==\n");
    int total = 0, converted = 0, bad = 0;
    for (int src = 0; src < PHLANG_COUNT; src++) {
        for (int tgt = 0; tgt < PHLANG_COUNT; tgt++) {
            if (src == tgt) continue;
            const PhonemeLangDef& S = GENERATED_LANGUAGES[src];
            for (int i = 0; i < S.count; i++) {
                const char* r = PhonemeMap_Convert(S.entries[i].name, src, tgt);
                total++;
                if (!r) continue;
                converted++;
                if (!IsKnownTargetToken(r, tgt)) {
                    printf("  INVALID: %s '%s' -> %s '%s'\n",
                           S.name, S.entries[i].name,
                           GENERATED_LANGUAGES[tgt].name, r);
                    bad++;
                }
            }
        }
    }
    printf("  %d conversions tried, %d produced output\n", total, converted);
    CHECK(bad == 0, "every conversion output is a valid target token");
    CHECK(converted > 100, "pivot produces substantial cross-language coverage");
}

static void TestIdentityAndExactMatches() {
    printf("\n== identity / exact-match semantics ==\n");
    // sh exists in both English and Spanish with IPA ʃ -> identity -> NULL.
    CHECK(PhonemeMap_Convert("sh", PHLANG_ENGLISH, PHLANG_SPANISH) == NULL,
          "identity mapping (en sh -> es sh) returns NULL");
    // Japanese moraic N (ŋ) matches English ng exactly.
    const char* r = PhonemeMap_Convert("N", PHLANG_JAPANESE, PHLANG_ENGLISH);
    CHECK(r != NULL && strcmp(r, "ng") == 0, "ja N -> en ng (exact IPA match)");
    // Unknown input never converts.
    CHECK(PhonemeMap_Convert("notaphoneme", PHLANG_ENGLISH, PHLANG_JAPANESE) == NULL,
          "unknown phoneme returns NULL");
}

static void TestRegressionDistinctPivots() {
    printf("\n== regression: distinct source phonemes stay distinct ==\n");
    // Pre-rebuild bug: ch/q/zh all collapsed to one pivot code so English
    // "ch" could surface as Mandarin "q". With real IPA pivots the three
    // must not produce identical non-NULL outputs.
    const char* ch = PhonemeMap_Convert("ch", PHLANG_ENGLISH, PHLANG_MANDARIN);
    const char* q  = PhonemeMap_Convert("q",  PHLANG_ENGLISH, PHLANG_MANDARIN);
    const char* zh = PhonemeMap_Convert("zh", PHLANG_ENGLISH, PHLANG_MANDARIN);
    printf("  ch->%s q->%s zh->%s\n",
           ch ? ch : "(null)", q ? q : "(null)", zh ? zh : "(null)");
    bool collision = ch && q && strcmp(ch, q) == 0;
    bool collision2 = ch && zh && strcmp(ch, zh) == 0;
    CHECK(!collision, "en ch and en q do not collapse to the same token");
    CHECK(!collision2, "en ch and en zh do not collapse to the same token");
    if (ch) CHECK(IsKnownTargetToken(ch, PHLANG_MANDARIN), "en ch -> valid mandarin token");
}

static void TestSingleTargetConfig() {
    printf("\n== single-target config (english -> japanese) ==\n");
    _putenv("SVPHONEME_SOURCE_LANG=english");
    _putenv("SVPHONEME_TARGET_LANG=japanese");
    PhonemeMap_Initialize();
    CHECK(PhonemeMap_GetSourceCount() == 1, "one source parsed");
    CHECK(PhonemeMap_GetTargetCount() == 1, "one target parsed");
    CHECK(PhonemeMap_GetSourceAt(0) == PHLANG_ENGLISH, "source is english");
    CHECK(PhonemeMap_GetTargetAt(0) == PHLANG_JAPANESE, "target is japanese");
    CHECK(PhonemeMap_GetSourceLang() == PHLANG_ENGLISH, "legacy getter works");

    // Dental fricative has no Japanese equivalent; must approximate, not pass.
    const char* r = PhonemeMap_TryConvert("th");
    CHECK(r != NULL && strcmp(r, "th") != 0, "'th' approximates to a japanese token");
    if (r) CHECK(IsKnownTargetToken(r, PHLANG_JAPANESE), "'th' approximation is valid");
    CHECK(PhonemeMap_TryConvert("zzz") == NULL, "unknown phoneme returns NULL");
}

static void TestMultiTargetMatching() {
    printf("\n== multi-target equality matching ==\n");
    _putenv("SVPHONEME_SOURCE_LANG=english,japanese");
    _putenv("SVPHONEME_TARGET_LANG=mandarin,cantonese");
    PhonemeMap_Initialize();
    CHECK(PhonemeMap_GetSourceCount() == 2, "two sources parsed");
    CHECK(PhonemeMap_GetTargetCount() == 2, "two targets parsed");
    CHECK(PhonemeMap_GetTargetAt(1) == PHLANG_CANTONESE, "second target is cantonese");

    // Discover a differing pair, then confirm the matcher reconstructs it.
    const char* chosenSrc = NULL;
    const char* expect = NULL;
    for (int i = 0; i < GENERATED_LANGUAGES[PHLANG_ENGLISH].count && !expect; i++) {
        const char* p = GENERATED_LANGUAGES[PHLANG_ENGLISH].entries[i].name;
        const char* r = PhonemeMap_Convert(p, PHLANG_ENGLISH, PHLANG_MANDARIN);
        if (r && strcmp(r, p) != 0) {
            chosenSrc = p;
            expect = r;
        }
    }
    CHECK(expect != NULL, "found a differing english->mandarin pair");
    if (expect) {
        const char* m = PhonemeMap_FindMatchingConversion(chosenSrc, expect, CmpEq);
        CHECK(m != NULL && strcmp(m, expect) == 0,
              "FindMatchingConversion recovers the converted form");
        // A wrong comparison partner must not match anything.
        CHECK(PhonemeMap_FindMatchingConversion(chosenSrc, "##nomatch##", CmpEq) == NULL,
              "FindMatchingConversion rejects non-matching partner");
    }
}

static void TestAliasesAndLists() {
    printf("\n== aliases and list parsing ==\n");
    CHECK(PhonemeMap_LangNameToId("mandarin") == PHLANG_MANDARIN, "name 'mandarin'");
    CHECK(PhonemeMap_LangNameToId("chinese") == PHLANG_MANDARIN, "alias 'chinese'");
    CHECK(PhonemeMap_LangNameToId("yue") == PHLANG_CANTONESE, "alias 'yue'");
    CHECK(PhonemeMap_LangNameToId("cantonese") == PHLANG_CANTONESE, "name 'cantonese'");
    CHECK(PhonemeMap_LangNameToId("spanish") == PHLANG_SPANISH, "name 'spanish'");
    CHECK(PhonemeMap_LangNameToId("nope") == -1, "unknown name rejected");

    _putenv("SVPHONEME_SOURCE_LANG=english, japanese ,,spanish");
    _putenv("SVPHONEME_TARGET_LANG=cantonese");
    PhonemeMap_Initialize();
    CHECK(PhonemeMap_GetSourceCount() == 3, "messy comma list parses to 3 sources");
    CHECK(PhonemeMap_GetSourceAt(2) == PHLANG_SPANISH, "third source is spanish");
}

static void TestNoEnv() {
    printf("\n== unconfigured behavior ==\n");
    _putenv("SVPHONEME_SOURCE_LANG=");
    _putenv("SVPHONEME_TARGET_LANG=");
    PhonemeMap_Initialize();
    CHECK(PhonemeMap_GetSourceCount() == 0, "no sources when env unset");
    CHECK(PhonemeMap_GetTargetCount() == 0, "no targets when env unset");
    CHECK(PhonemeMap_TryConvert("th") == NULL, "TryConvert inert without config");
}

int main() {
    printf("phoneme_map test suite\n");
    TestAllConversionsValid();
    TestIdentityAndExactMatches();
    TestRegressionDistinctPivots();
    TestSingleTargetConfig();
    TestMultiTargetMatching();
    TestAliasesAndLists();
    TestNoEnv();
    if (g_failures)
        printf("\n%d FAILURE(S)\n", g_failures);
    else
        printf("\nALL TESTS PASSED\n");
    return g_failures ? 1 : 0;
}
