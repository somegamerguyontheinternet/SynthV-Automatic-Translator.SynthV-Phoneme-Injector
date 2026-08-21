#include <windows.h>
#include <commctrl.h>
#include <commdlg.h>
#include <shlwapi.h>
#include <wchar.h>
#include "resource.h"

#define WM_SWAP_DONE (WM_APP + 1)

// Order must match LANG_KEYS / DICT_FILES and generate_dict.py language keys.
static const wchar_t* LANGUAGES[] = {
    L"English", L"Japanese", L"Mandarin", L"Cantonese", L"Spanish"
};
static const int NUM_LANGUAGES = sizeof(LANGUAGES) / sizeof(LANGUAGES[0]);

static const wchar_t* LANG_KEYS[] = {
    L"english", L"japanese", L"mandarin", L"cantonese", L"spanish"
};

static const wchar_t* DICT_FILES[] = {
    L"cmudict-07b.txt",
    L"japanese-romaji-dict.txt",
    L"mandarin-xsampa-dict.txt",
    L"cantonese-xsampa-dict.txt",
    L"spanish-xsampa-dict.txt"
};

// Prepended to child PATH so espeak-ng resolves even when the user's
// PATH lacks it (MSYS2 install location).
static const wchar_t* ESPEAK_DIR = L"C:\\msys64\\mingw64\\bin";

static void AppendStatus(HWND hStatus, const wchar_t* text) {
    int len = GetWindowTextLengthW(hStatus);
    SendMessageW(hStatus, EM_SETSEL, len, len);
    SendMessageW(hStatus, EM_REPLACESEL, FALSE, (LPARAM)text);
    SendMessageW(hStatus, EM_SCROLLCARET, 0, 0);
}

static void SetStatus(HWND hStatus, const wchar_t* text) {
    SetWindowTextW(hStatus, text);
}

static bool BrowseForFile(HWND hParent, wchar_t* outPath,
                          const wchar_t* title, const wchar_t* filter) {
    OPENFILENAMEW ofn;
    ZeroMemory(&ofn, sizeof(ofn));
    outPath[0] = L'\0';
    ofn.lStructSize = sizeof(ofn);
    ofn.hwndOwner = hParent;
    ofn.lpstrFilter = filter;
    ofn.lpstrFile = outPath;
    ofn.nMaxFile = MAX_PATH;
    ofn.lpstrTitle = title;
    ofn.Flags = OFN_FILEMUSTEXIST | OFN_PATHMUSTEXIST | OFN_NOCHANGEDIR;
    return GetOpenFileNameW(&ofn) != 0;
}

static bool BrowseForExe(HWND hParent, wchar_t* outPath, const wchar_t* title) {
    return BrowseForFile(hParent, outPath, title,
        L"Executable Files (*.exe)\0*.exe\0All Files (*.*)\0*.*\0");
}

static bool FileCopy(const wchar_t* src, const wchar_t* dst) {
    return CopyFileW(src, dst, FALSE) != 0;
}

static bool EnsureDirectoryExists(const wchar_t* path) {
    DWORD attr = GetFileAttributesW(path);
    if (attr != INVALID_FILE_ATTRIBUTES && (attr & FILE_ATTRIBUTE_DIRECTORY))
        return true;
    return CreateDirectoryW(path, NULL) != 0;
}

static bool GetLauncherDir(wchar_t* outDir) {
    if (GetModuleFileNameW(NULL, outDir, MAX_PATH) == 0)
        return false;
    PathRemoveFileSpecW(outDir);
    return true;
}

static bool GetClfDataDir(const wchar_t* synthvPath, wchar_t* outDir) {
    wcscpy_s(outDir, MAX_PATH, synthvPath);
    PathRemoveFileSpecW(outDir);
    PathAppendW(outDir, L"clf-data");
    return GetFileAttributesW(outDir) != INVALID_FILE_ATTRIBUTES;
}

static bool GetModifiedClfDir(wchar_t* outDir) {
    if (!GetLauncherDir(outDir))
        return false;
    PathAppendW(outDir, L"modified_clf");
    return GetFileAttributesW(outDir) != INVALID_FILE_ATTRIBUTES;
}

// ── Child environment block ──────────────────────────────────────────
// Inherits the launcher's environment, overrides SVPHONEME_* and prepends
// ESPEAK_DIR to PATH so python/espeak-ng resolve inside child processes.

static wchar_t* BuildChildEnv(const wchar_t* sourceList, const wchar_t* targetList) {
    LPWCH old = GetEnvironmentStringsW();
    if (!old) return NULL;

    SIZE_T count = 0;
    for (LPWCH p = old; *p; p += wcslen(p) + 1) {
        if (_wcsnicmp(p, L"SVPHONEME_SOURCE_LANG=", 22) == 0 ||
            _wcsnicmp(p, L"SVPHONEME_TARGET_LANG=", 22) == 0) {
            continue;
        }
        if (_wcsnicmp(p, L"PATH=", 5) == 0 && !wcsstr(p, ESPEAK_DIR)) {
            count += 5 + wcslen(ESPEAK_DIR) + 1 + wcslen(p + 5) + 1;
            continue;
        }
        count += wcslen(p) + 1;
    }
    count += 23 + wcslen(sourceList);
    count += 23 + wcslen(targetList);
    count += 1;

    wchar_t* block = (wchar_t*)HeapAlloc(GetProcessHeap(), 0, count * sizeof(wchar_t));
    if (!block) {
        FreeEnvironmentStringsW(old);
        return NULL;
    }

    wchar_t* w = block;
    for (LPWCH p = old; *p; p += wcslen(p) + 1) {
        if (_wcsnicmp(p, L"SVPHONEME_SOURCE_LANG=", 22) == 0 ||
            _wcsnicmp(p, L"SVPHONEME_TARGET_LANG=", 22) == 0) {
            continue;
        }
        if (_wcsnicmp(p, L"PATH=", 5) == 0) {
            if (wcsstr(p, ESPEAK_DIR)) {
                size_t n = wcslen(p);
                memcpy(w, p, n * sizeof(wchar_t)); w += n; *w++ = L'\0';
            } else {
                size_t n = 5;
                memcpy(w, p, n * sizeof(wchar_t)); w += n;
                n = wcslen(ESPEAK_DIR);
                memcpy(w, ESPEAK_DIR, n * sizeof(wchar_t)); w += n; *w++ = L';';
                n = wcslen(p + 5);
                memcpy(w, p + 5, n * sizeof(wchar_t)); w += n; *w++ = L'\0';
            }
            continue;
        }
        size_t n = wcslen(p);
        memcpy(w, p, n * sizeof(wchar_t)); w += n; *w++ = L'\0';
    }

    swprintf_s(w, 23 + wcslen(sourceList), L"SVPHONEME_SOURCE_LANG=%s", sourceList);
    w += wcslen(w) + 1;
    swprintf_s(w, 23 + wcslen(targetList), L"SVPHONEME_TARGET_LANG=%s", targetList);
    w += wcslen(w) + 1;
    *w = L'\0';

    FreeEnvironmentStringsW(old);
    return block;
}

// ── Python resolution ────────────────────────────────────────────────

static bool FileExists(const wchar_t* path) {
    return GetFileAttributesW(path) != INVALID_FILE_ATTRIBUTES;
}

static bool ResolvePython(wchar_t* outPath, DWORD cch) {
    wchar_t found[MAX_PATH];
    if (SearchPathW(NULL, L"python.exe", NULL, MAX_PATH, found, NULL) > 0) {
        // Reject the Microsoft Store alias stub (tiny reparse-point file).
        HANDLE h = CreateFileW(found, GENERIC_READ, FILE_SHARE_READ, NULL,
                               OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
        if (h != INVALID_HANDLE_VALUE) {
            LARGE_INTEGER sz;
            sz.QuadPart = 0;
            GetFileSizeEx(h, &sz);
            CloseHandle(h);
            if (sz.QuadPart > 10000) {
                wcsncpy_s(outPath, cch, found, _TRUNCATE);
                return true;
            }
        }
    }
    static const wchar_t* CANDIDATES[] = {
        L"C:\\Python314\\python.exe",
        L"C:\\Python313\\python.exe",
        L"C:\\Python312\\python.exe",
        L"C:\\Python311\\python.exe",
    };
    for (int i = 0; i < (int)(sizeof(CANDIDATES) / sizeof(CANDIDATES[0])); i++) {
        if (FileExists(CANDIDATES[i])) {
            wcsncpy_s(outPath, cch, CANDIDATES[i], _TRUNCATE);
            return true;
        }
    }
    return false;
}

// ── DLL injection ────────────────────────────────────────────────────

static bool InjectDll(DWORD pid, const wchar_t* dllPath) {
    HANDLE hProc = OpenProcess(PROCESS_CREATE_THREAD | PROCESS_QUERY_INFORMATION |
                               PROCESS_VM_OPERATION | PROCESS_VM_WRITE | PROCESS_VM_READ,
                               FALSE, pid);
    if (!hProc) return false;

    SIZE_T size = (wcslen(dllPath) + 1) * sizeof(wchar_t);
    LPVOID remote = VirtualAllocEx(hProc, NULL, size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (!remote) {
        CloseHandle(hProc);
        return false;
    }

    BOOL ok = WriteProcessMemory(hProc, remote, dllPath, size, NULL);
    if (!ok) {
        VirtualFreeEx(hProc, remote, 0, MEM_RELEASE);
        CloseHandle(hProc);
        return false;
    }

    FARPROC loadLib = GetProcAddress(GetModuleHandleW(L"kernel32.dll"), "LoadLibraryW");
    HANDLE hThread = loadLib ? CreateRemoteThread(hProc, NULL, 0,
        (LPTHREAD_START_ROUTINE)loadLib, remote, 0, NULL) : NULL;
    if (hThread) {
        WaitForSingleObject(hThread, 5000);
        CloseHandle(hThread);
    }

    VirtualFreeEx(hProc, remote, 0, MEM_RELEASE);
    CloseHandle(hProc);
    return hThread != NULL;
}

// ── Swap thread ──────────────────────────────────────────────────────

// Show the last chunk of the generator log in the status box so failures
// are diagnosable without opening files.
static void DumpLogTail(HWND hStatus, const wchar_t* logPath) {
    HANDLE h = CreateFileW(logPath, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                           NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (h == INVALID_HANDLE_VALUE) return;
    LARGE_INTEGER sz;
    sz.QuadPart = 0;
    GetFileSizeEx(h, &sz);
    const DWORD kMaxTail = 1200;
    DWORD toRead = sz.QuadPart > (LONGLONG)kMaxTail ? kMaxTail : (DWORD)sz.QuadPart;
    LARGE_INTEGER pos;
    pos.QuadPart = sz.QuadPart - toRead;
    SetFilePointerEx(h, pos, NULL, FILE_BEGIN);
    char buf[kMaxTail + 1];
    DWORD got = 0;
    ReadFile(h, buf, toRead, &got, NULL);
    CloseHandle(h);
    if (got == 0) return;
    buf[got] = 0;
    wchar_t wbuf[kMaxTail + 2];
    int wlen = MultiByteToWideChar(CP_UTF8, 0, buf, (int)got, wbuf, kMaxTail + 1);
    if (wlen <= 0) return;
    wbuf[wlen] = 0;
    AppendStatus(hStatus, L"--- generator output (tail) ---\r\n");
    AppendStatus(hStatus, wbuf);
    AppendStatus(hStatus, L"\r\n--------------------------------\r\n");
}

struct SwapThreadData {
    HWND hDlg;
    HWND hStatus;
    wchar_t synthvPath[MAX_PATH];
    wchar_t svpPath[MAX_PATH];      // optional .svp project to open at startup
    int sourceLangs[16];
    int numSources;
    int targetLangs[16];
    int numTargets;
};

static DWORD WINAPI SwapThreadProc(LPVOID param) {
    SwapThreadData* d = (SwapThreadData*)param;
    HWND hDlg = d->hDlg;
    HWND hStatus = d->hStatus;

    wchar_t clfDataDir[MAX_PATH];
    wchar_t modifiedDir[MAX_PATH];
    wchar_t backupDir[MAX_PATH];
    wchar_t launcherDir[MAX_PATH];

    if (!GetClfDataDir(d->synthvPath, clfDataDir)) {
        PostMessageW(hDlg, WM_SWAP_DONE, 0, (LPARAM)1);
        return 1;
    }
    if (!GetModifiedClfDir(modifiedDir)) {
        PostMessageW(hDlg, WM_SWAP_DONE, 0, (LPARAM)2);
        return 1;
    }
    if (!GetLauncherDir(launcherDir)) {
        PostMessageW(hDlg, WM_SWAP_DONE, 0, (LPARAM)3);
        return 1;
    }
    wcscpy_s(backupDir, launcherDir);
    PathAppendW(backupDir, L"clf-backup");

    wchar_t pythonPath[MAX_PATH];
    if (!ResolvePython(pythonPath, MAX_PATH)) {
        AppendStatus(hStatus, L"Error: python.exe not found. Install Python 3.11+.\r\n");
        PostMessageW(hDlg, WM_SWAP_DONE, 0, (LPARAM)10);
        return 1;
    }

    EnsureDirectoryExists(backupDir);

    // Deploy one merged dictionary per selected voicebank language.
    int deployedCount = 0;
    wchar_t deployedFiles[16][MAX_PATH];

    for (int t = 0; t < d->numTargets; t++) {
        int tgt = d->targetLangs[t];
        const wchar_t* targetDict = DICT_FILES[tgt];
        const wchar_t* targetKey = LANG_KEYS[tgt];

        // Text languages for this voicebank: skip any equal to the target.
        wchar_t sourceKeys[16 * 16] = {0};
        wchar_t sourceNames[16 * 24] = {0};
        int usedSources = 0;
        for (int i = 0; i < d->numSources; i++) {
            int src = d->sourceLangs[i];
            if (src == tgt) continue;
            if (usedSources > 0) {
                wcscat_s(sourceKeys, L",");
                wcscat_s(sourceNames, L", ");
            }
            wcscat_s(sourceKeys, LANG_KEYS[src]);
            wcscat_s(sourceNames, LANGUAGES[src]);
            usedSources++;
        }

        if (usedSources == 0) {
            wchar_t msg[512];
            wsprintfW(msg, L"Skipping %s voicebank: no text languages differ from it.\r\n",
                      LANGUAGES[tgt]);
            AppendStatus(hStatus, msg);
            continue;
        }

        wchar_t msg[512];
        wsprintfW(msg, L"%s voicebank <- %s text...\r\n",
                  LANGUAGES[tgt], sourceNames);
        AppendStatus(hStatus, msg);

        // Build combined env for generator and SynthV.
        wchar_t* envBlock = BuildChildEnv(sourceKeys, targetKey ? targetKey : L"");

        // Run the dictionary generator (output captured to a log file).
        AppendStatus(hStatus, L"  Generating dictionary...\r\n");
        wchar_t genCmd[2048];
        swprintf_s(genCmd, 2048, L"\"%s\" generate_dict.py --source %s --target %s",
                   pythonPath, sourceKeys, targetKey);

        wchar_t logPath[MAX_PATH];
        wcscpy_s(logPath, launcherDir);
        PathAppendW(logPath, L"svphoneme-generator.log");

        SECURITY_ATTRIBUTES saLog = { sizeof(saLog), NULL, TRUE };
        HANDLE hLog = CreateFileW(logPath, GENERIC_WRITE, FILE_SHARE_READ,
                                  &saLog, CREATE_ALWAYS, FILE_ATTRIBUTE_NORMAL, NULL);

        STARTUPINFOW siGen;
        PROCESS_INFORMATION piGen;
        ZeroMemory(&siGen, sizeof(siGen));
        siGen.cb = sizeof(siGen);
        if (hLog != INVALID_HANDLE_VALUE) {
            siGen.dwFlags = STARTF_USESTDHANDLES;
            siGen.hStdOutput = hLog;
            siGen.hStdError = hLog;
        }
        ZeroMemory(&piGen, sizeof(piGen));

        wchar_t genCmdBuf[2048];
        wcscpy_s(genCmdBuf, genCmd);

        if (!CreateProcessW(NULL, genCmdBuf, NULL, NULL, TRUE,
                            CREATE_UNICODE_ENVIRONMENT,
                            (LPVOID)envBlock, launcherDir, &siGen, &piGen)) {
            wsprintfW(msg, L"  Error: failed to run generator. Code: %lu\r\n", GetLastError());
            AppendStatus(hStatus, msg);
            if (hLog != INVALID_HANDLE_VALUE) CloseHandle(hLog);
            if (envBlock) HeapFree(GetProcessHeap(), 0, envBlock);
            goto restore_and_fail;
        }

        WaitForSingleObject(piGen.hProcess, 300000);
        DWORD genExit = 1;
        GetExitCodeProcess(piGen.hProcess, &genExit);
        CloseHandle(piGen.hThread);
        CloseHandle(piGen.hProcess);
        if (hLog != INVALID_HANDLE_VALUE) CloseHandle(hLog);
        if (envBlock) { HeapFree(GetProcessHeap(), 0, envBlock); envBlock = NULL; }

        wchar_t modifiedDictPath[MAX_PATH];
        wcscpy_s(modifiedDictPath, modifiedDir);
        PathAppendW(modifiedDictPath, targetDict);

        if (genExit != 0 || GetFileAttributesW(modifiedDictPath) == INVALID_FILE_ATTRIBUTES) {
            wsprintfW(msg, L"  Error: dictionary generation failed (exit %lu).\r\n", genExit);
            AppendStatus(hStatus, msg);
            DumpLogTail(hStatus, logPath);
            goto restore_and_fail;
        }

        // Back up and deploy.
        wchar_t origPath[MAX_PATH], backupPath[MAX_PATH], deployPath[MAX_PATH];
        wcscpy_s(origPath, clfDataDir);
        PathAppendW(origPath, targetDict);
        wcscpy_s(backupPath, backupDir);
        PathAppendW(backupPath, targetDict);
        wcscpy_s(deployPath, clfDataDir);
        PathAppendW(deployPath, targetDict);

        if (FileExists(origPath)) {
            FileCopy(origPath, backupPath);
        }

        if (!FileCopy(modifiedDictPath, deployPath)) {
            AppendStatus(hStatus, L"  Error: deploy failed (permission denied?).\r\n");
            goto restore_and_fail;
        }

        wcscpy_s(deployedFiles[deployedCount++], deployPath);
        AppendStatus(hStatus, L"  Deployed.\r\n");
    }

    // When Japanese is a source language, deploy the kana dict
    // (japanese-romaji-dict.txt with hiragana entries) so SynthV's
    // Japanese phonemizer handles kana input directly (bypasses
    // American English allophonic rules that cause T-flapping).
    {
        bool hasJapanese = false;
        for (int i = 0; i < d->numSources; i++) {
            if (d->sourceLangs[i] == 1) { hasJapanese = true; break; }
        }
        if (hasJapanese) {
            wchar_t kanaDictSrc[MAX_PATH], kanaDictDst[MAX_PATH], kanaBak[MAX_PATH];
            wcscpy_s(kanaDictSrc, modifiedDir);
            PathAppendW(kanaDictSrc, L"japanese-romaji-dict.txt");
            wcscpy_s(kanaDictDst, clfDataDir);
            PathAppendW(kanaDictDst, L"japanese-romaji-dict.txt");
            wcscpy_s(kanaBak, backupDir);
            PathAppendW(kanaBak, L"japanese-romaji-dict.txt");

            if (FileExists(kanaDictSrc)) {
                if (FileExists(kanaDictDst)) {
                    FileCopy(kanaDictDst, kanaBak);
                }
                if (FileCopy(kanaDictSrc, kanaDictDst)) {
                    wcscpy_s(deployedFiles[deployedCount++], kanaDictDst);
                    AppendStatus(hStatus, L"  Kana dict deployed.\r\n");
                } else {
                    AppendStatus(hStatus, L"  Warning: kana dict deploy failed.\r\n");
                }
            }
        }
    }

    if (deployedCount == 0) {
        AppendStatus(hStatus, L"Error: nothing deployed. Check at least one voicebank\r\nlanguage that differs from a text language.\r\n");
        PostMessageW(hDlg, WM_SWAP_DONE, 0, (LPARAM)9);
        return 1;
    }

    // Launch SynthV with the configured environment.
    {
        if (d->svpPath[0]) {
            wchar_t msg2[MAX_PATH + 64];
            wsprintfW(msg2, L"Launching SynthV Basic with project: %s\r\n",
                      PathFindFileNameW(d->svpPath));
            AppendStatus(hStatus, msg2);
        } else {
            AppendStatus(hStatus, L"Launching SynthV Basic...\r\n");
        }

        {
            bool hasJapanese = false;
            for (int i = 0; i < d->numSources; i++) {
                if (d->sourceLangs[i] == 1) { hasJapanese = true; break; }
            }
            bool hasEnglishTarget = false;
            for (int i = 0; i < d->numTargets; i++) {
                if (d->targetLangs[i] == 0) { hasEnglishTarget = true; break; }
            }
            if (hasJapanese && hasEnglishTarget) {
                AppendStatus(hStatus,
                    L"NOTE: Kana not supported with English voicebanks.\r\n"
                    L"Use romaji (e.g. \"la\" not \"ら\"). Still buggy.\r\n");
            }
        }

        // One combined source/target list: the injected DLL matches
        // per-comparison, so every voicebank/text pair is covered.
        wchar_t allSourceKeys[16 * 16] = {0};
        wchar_t allTargetKeys[16 * 16] = {0};
        for (int i = 0; i < d->numSources; i++) {
            if (i > 0) wcscat_s(allSourceKeys, L",");
            wcscat_s(allSourceKeys, LANG_KEYS[d->sourceLangs[i]]);
        }
        for (int i = 0; i < d->numTargets; i++) {
            if (i > 0) wcscat_s(allTargetKeys, L",");
            wcscat_s(allTargetKeys, LANG_KEYS[d->targetLangs[i]]);
        }
        wchar_t* envBlock = BuildChildEnv(allSourceKeys, allTargetKeys);

        STARTUPINFOW si;
        PROCESS_INFORMATION pi;
        ZeroMemory(&si, sizeof(si));
        si.cb = sizeof(si);
        ZeroMemory(&pi, sizeof(pi));

        wchar_t cmdLine[MAX_PATH * 2 + 64];
        wcscpy_s(cmdLine, L"\"");
        wcscat_s(cmdLine, d->synthvPath);
        wcscat_s(cmdLine, L"\"");
        if (d->svpPath[0]) {
            wcscat_s(cmdLine, L" \"");
            wcscat_s(cmdLine, d->svpPath);
            wcscat_s(cmdLine, L"\"");
        }

        if (!CreateProcessW(d->synthvPath, cmdLine, NULL, NULL, FALSE,
                            CREATE_UNICODE_ENVIRONMENT,
                            (LPVOID)envBlock, NULL, &si, &pi)) {
            DWORD err = GetLastError();
            if (envBlock) HeapFree(GetProcessHeap(), 0, envBlock);
            wchar_t failMsg[512];
            wsprintfW(failMsg, L"Error: failed to start SynthV. Code: %lu\r\n", err);
            AppendStatus(hStatus, failMsg);
            goto restore_and_fail;
        }
        if (envBlock) HeapFree(GetProcessHeap(), 0, envBlock);

        // Inject svphoneme.dll if present next to the launcher.
        wchar_t dllPath[MAX_PATH];
        wcscpy_s(dllPath, launcherDir);
        PathAppendW(dllPath, L"svphoneme.dll");
        if (FileExists(dllPath)) {
            if (InjectDll(pi.dwProcessId, dllPath)) {
                AppendStatus(hStatus, L"svphoneme.dll injected.\r\n");
            } else {
                AppendStatus(hStatus, L"Note: DLL injection failed (dictionaries still active).\r\n");
            }
        }

        AppendStatus(hStatus, L"SynthV running. Waiting for exit...\r\n");
        WaitForSingleObject(pi.hProcess, INFINITE);
        CloseHandle(pi.hThread);
        CloseHandle(pi.hProcess);

        AppendStatus(hStatus, L"Restoring original dictionaries...\r\n");
        for (int i = 0; i < deployedCount; i++) {
            wchar_t backupPath[MAX_PATH];
            wcscpy_s(backupPath, backupDir);
            PathAppendW(backupPath, PathFindFileNameW(deployedFiles[i]));
            if (FileExists(backupPath)) {
                FileCopy(backupPath, deployedFiles[i]);
            }
        }
        AppendStatus(hStatus, L"Done! Originals restored.\r\n");
    }

    PostMessageW(hDlg, WM_SWAP_DONE, 0, 0);
    return 0;

restore_and_fail:
    AppendStatus(hStatus, L"Restoring original dictionaries...\r\n");
    for (int i = 0; i < deployedCount; i++) {
        wchar_t backupPath[MAX_PATH];
        wcscpy_s(backupPath, backupDir);
        PathAppendW(backupPath, PathFindFileNameW(deployedFiles[i]));
        if (FileExists(backupPath)) {
            FileCopy(backupPath, deployedFiles[i]);
        }
    }
    PostMessageW(hDlg, WM_SWAP_DONE, 0, (LPARAM)5);
    return 1;
}

// ── UI ───────────────────────────────────────────────────────────────

static void AddLangItems(HWND hList) {
    for (int i = 0; i < NUM_LANGUAGES; i++) {
        LVITEMW lvi = {0};
        lvi.mask = LVIF_TEXT;
        lvi.iItem = i;
        lvi.pszText = (LPWSTR)LANGUAGES[i];
        ListView_InsertItem(hList, &lvi);
    }
}

static INT_PTR CALLBACK DialogProc(HWND hDlg, UINT msg, WPARAM wParam, LPARAM lParam) {
    static HWND hSynthvPath, hSvpPath, hSourceList, hTargetList, hLaunch, hStatus;
    static HANDLE hThread = NULL;
    static SwapThreadData threadData;

    switch (msg) {
    case WM_CREATE: {
        HFONT hFont = (HFONT)GetStockObject(DEFAULT_GUI_FONT);

        CreateWindowExW(0, L"STATIC", L"SynthV Multi-Voicebank Language Swapper",
                        WS_CHILD | WS_VISIBLE | SS_LEFT,
                        10, 10, 380, 20, hDlg, (HMENU)IDC_STATIC_TITLE, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_STATIC_TITLE), WM_SETFONT, (WPARAM)hFont, TRUE);

        CreateWindowExW(0, L"STATIC", L"SynthV Basic path:",
                        WS_CHILD | WS_VISIBLE | SS_LEFT,
                        10, 38, 120, 16, hDlg, (HMENU)IDC_STATIC_PATH, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_STATIC_PATH), WM_SETFONT, (WPARAM)hFont, TRUE);

        hSynthvPath = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
                        10, 56, 310, 22, hDlg, (HMENU)IDC_EDIT_SYNTHV_PATH, NULL, NULL);
        SendMessageW(hSynthvPath, WM_SETFONT, (WPARAM)hFont, TRUE);

        CreateWindowExW(0, L"BUTTON", L"Browse...",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_PUSHBUTTON,
                        328, 55, 62, 24, hDlg, (HMENU)IDC_BTN_BROWSE, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_BTN_BROWSE), WM_SETFONT, (WPARAM)hFont, TRUE);

        CreateWindowExW(0, L"STATIC", L"Voicebank language(s):",
                        WS_CHILD | WS_VISIBLE | SS_LEFT,
                        10, 88, 180, 16, hDlg, (HMENU)IDC_STATIC_TARGET, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_STATIC_TARGET), WM_SETFONT, (WPARAM)hFont, TRUE);

        hTargetList = CreateWindowExW(WS_EX_CLIENTEDGE, WC_LISTVIEWW, L"",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP | WS_GROUP |
                        LVS_REPORT | LVS_NOCOLUMNHEADER | LVS_SINGLESEL,
                        10, 106, 185, 118, hDlg, (HMENU)IDC_LIST_TARGET_LANGS, NULL, NULL);
        ListView_SetExtendedListViewStyle(hTargetList, LVS_EX_CHECKBOXES | LVS_EX_FULLROWSELECT);
        LVCOLUMNW lvcT = {0};
        lvcT.mask = LVCF_WIDTH;
        lvcT.cx = 165;
        ListView_InsertColumn(hTargetList, 0, &lvcT);
        AddLangItems(hTargetList);
        ListView_SetCheckState(hTargetList, 1, TRUE); // Japanese default

        CreateWindowExW(0, L"STATIC", L"Text language(s):",
                        WS_CHILD | WS_VISIBLE | SS_LEFT,
                        210, 88, 180, 16, hDlg, (HMENU)IDC_STATIC_SOURCE, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_STATIC_SOURCE), WM_SETFONT, (WPARAM)hFont, TRUE);

        hSourceList = CreateWindowExW(WS_EX_CLIENTEDGE, WC_LISTVIEWW, L"",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP |
                        LVS_REPORT | LVS_NOCOLUMNHEADER | LVS_SINGLESEL,
                        210, 106, 185, 118, hDlg, (HMENU)IDC_LIST_SOURCE_LANGS, NULL, NULL);
        ListView_SetExtendedListViewStyle(hSourceList, LVS_EX_CHECKBOXES | LVS_EX_FULLROWSELECT);
        LVCOLUMNW lvcS = {0};
        lvcS.mask = LVCF_WIDTH;
        lvcS.cx = 165;
        ListView_InsertColumn(hSourceList, 0, &lvcS);
        AddLangItems(hSourceList);
        ListView_SetCheckState(hSourceList, 0, TRUE); // English default

        CreateWindowExW(0, L"STATIC", L"Optional project (.svp) to open:",
                        WS_CHILD | WS_VISIBLE | SS_LEFT,
                        10, 232, 220, 16, hDlg, (HMENU)IDC_STATIC_SVP, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_STATIC_SVP), WM_SETFONT, (WPARAM)hFont, TRUE);

        hSvpPath = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP | ES_AUTOHSCROLL,
                        10, 250, 310, 22, hDlg, (HMENU)IDC_EDIT_SVP_PATH, NULL, NULL);
        SendMessageW(hSvpPath, WM_SETFONT, (WPARAM)hFont, TRUE);

        CreateWindowExW(0, L"BUTTON", L"Browse...",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_PUSHBUTTON,
                        328, 249, 62, 24, hDlg, (HMENU)IDC_BTN_BROWSE_SVP, NULL, NULL);
        SendMessageW(GetDlgItem(hDlg, IDC_BTN_BROWSE_SVP), WM_SETFONT, (WPARAM)hFont, TRUE);

        hLaunch = CreateWindowExW(0, L"BUTTON", L"Convert + Launch",
                        WS_CHILD | WS_VISIBLE | WS_TABSTOP | BS_PUSHBUTTON,
                        10, 282, 150, 28, hDlg, (HMENU)IDC_BTN_LAUNCH, NULL, NULL);
        SendMessageW(hLaunch, WM_SETFONT, (WPARAM)hFont, TRUE);

        hStatus = CreateWindowExW(WS_EX_CLIENTEDGE, L"EDIT", L"",
                        WS_CHILD | WS_VISIBLE | WS_VSCROLL |
                        ES_MULTILINE | ES_READONLY | ES_AUTOVSCROLL,
                        10, 320, 385, 100, hDlg, (HMENU)IDC_STATUS_TEXT, NULL, NULL);
        SendMessageW(hStatus, WM_SETFONT, (WPARAM)hFont, TRUE);
        SetStatus(hStatus,
            L"Check every VOICEBANK language you will use (left) and every\r\n"
            L"TEXT language you will type (right), then Convert + Launch.\r\n"
            L"A merged dictionary is generated and deployed per voicebank.\r\n"
            L"The project field is optional - leave it blank to start fresh.\r\n"
            L"Originals are restored when SynthV exits.");
        return 0;
    }

    case WM_SWAP_DONE:
        SetWindowTextW(hLaunch, L"Convert + Launch");
        EnableWindow(hLaunch, TRUE);
        if (hThread) {
            CloseHandle(hThread);
            hThread = NULL;
        }
        if (lParam != 0) {
            const wchar_t* err = L"Unknown error.";
            switch (lParam) {
            case 1:  err = L"Error: clf-data not found next to SynthV exe."; break;
            case 2:  err = L"Error: modified_clf not found next to launcher."; break;
            case 3:  err = L"Error: cannot determine launcher directory."; break;
            case 5:  err = L"Deploy failed. Originals restored."; break;
            case 9:  err = L"No valid language combination selected."; break;
            case 10: err = L"python.exe not found."; break;
            }
            AppendStatus(hStatus, err);
            AppendStatus(hStatus, L"\r\n");
        }
        return 0;

    case WM_COMMAND:
        switch (LOWORD(wParam)) {
        case IDC_BTN_BROWSE: {
            wchar_t path[MAX_PATH] = {0};
            if (BrowseForExe(hDlg, path, L"Select SynthV Basic Executable")) {
                SetWindowTextW(hSynthvPath, path);
            }
            return 0;
        }

        case IDC_BTN_BROWSE_SVP: {
            wchar_t path[MAX_PATH] = {0};
            if (BrowseForFile(hDlg, path, L"Select SynthV Project",
                              L"SynthV Projects (*.svp)\0*.svp\0All Files (*.*)\0*.*\0")) {
                SetWindowTextW(hSvpPath, path);
            }
            return 0;
        }

        case IDC_BTN_LAUNCH: {
            wchar_t path[MAX_PATH];
            GetWindowTextW(hSynthvPath, path, MAX_PATH);

            if (wcslen(path) == 0) {
                SetStatus(hStatus, L"Error: select the SynthV Basic path first.");
                return 0;
            }
            if (GetFileAttributesW(path) == INVALID_FILE_ATTRIBUTES) {
                SetStatus(hStatus, L"Error: the specified path does not exist.");
                return 0;
            }

            int numTargets = 0;
            for (int i = 0; i < NUM_LANGUAGES && numTargets < 16; i++) {
                if (ListView_GetCheckState(hTargetList, i))
                    threadData.targetLangs[numTargets++] = i;
            }
            if (numTargets == 0) {
                SetStatus(hStatus, L"Error: check at least one voicebank language.");
                return 0;
            }

            int numSources = 0;
            for (int i = 0; i < NUM_LANGUAGES && numSources < 16; i++) {
                if (ListView_GetCheckState(hSourceList, i))
                    threadData.sourceLangs[numSources++] = i;
            }
            if (numSources == 0) {
                SetStatus(hStatus, L"Error: check at least one text language.");
                return 0;
            }

            wchar_t svpPath[MAX_PATH] = {0};
            GetWindowTextW(hSvpPath, svpPath, MAX_PATH);
            if (svpPath[0] &&
                GetFileAttributesW(svpPath) == INVALID_FILE_ATTRIBUTES) {
                SetStatus(hStatus, L"Error: the specified .svp project does not exist.");
                return 0;
            }

            EnableWindow(hLaunch, FALSE);
            SetWindowTextW(hLaunch, L"Running...");
            SetStatus(hStatus, L"Starting...\r\n");

            wcscpy_s(threadData.synthvPath, path);
            if (svpPath[0]) {
                wcscpy_s(threadData.svpPath, svpPath);
            } else {
                threadData.svpPath[0] = L'\0';
            }
            threadData.numSources = numSources;
            threadData.numTargets = numTargets;
            threadData.hDlg = hDlg;
            threadData.hStatus = hStatus;

            hThread = CreateThread(NULL, 0, SwapThreadProc, &threadData, 0, NULL);
            return 0;
        }
        }
        break;

    case WM_CLOSE:
        if (hThread) {
            AppendStatus(hStatus,
                L"SynthV is still running - close SynthV first so the\r\n"
                L"original dictionaries can be restored.\r\n");
            return 0;
        }
        DestroyWindow(hDlg);
        return 0;

    case WM_DESTROY:
        PostQuitMessage(0);
        return 0;
    }
    return DefWindowProcW(hDlg, msg, wParam, lParam);
}

int APIENTRY wWinMain(HINSTANCE hInstance, HINSTANCE, LPWSTR, int nCmdShow) {
    INITCOMMONCONTROLSEX icc = { sizeof(icc), ICC_STANDARD_CLASSES };
    InitCommonControlsEx(&icc);

    WNDCLASSEXW wc = {0};
    wc.cbSize = sizeof(wc);
    wc.lpfnWndProc = DialogProc;
    wc.hInstance = hInstance;
    wc.hCursor = LoadCursorW(NULL, IDC_ARROW);
    wc.hbrBackground = (HBRUSH)(COLOR_BTNFACE + 1);
    wc.lpszClassName = L"SVPhonemeLauncher";
    RegisterClassExW(&wc);

    int dlgW = 420, dlgH = 462;
    int posX = (GetSystemMetrics(SM_CXSCREEN) - dlgW) / 2;
    int posY = (GetSystemMetrics(SM_CYSCREEN) - dlgH) / 2;

    HWND hDlg = CreateWindowExW(0, L"SVPhonemeLauncher", L"SynthV Language Swapper",
        WS_OVERLAPPED | WS_CAPTION | WS_SYSMENU | WS_MINIMIZEBOX,
        posX, posY, dlgW, dlgH, NULL, NULL, hInstance, NULL);

    ShowWindow(hDlg, nCmdShow);
    UpdateWindow(hDlg);

    MSG msg;
    while (GetMessageW(&msg, NULL, 0, 0)) {
        TranslateMessage(&msg);
        DispatchMessageW(&msg);
    }
    return (int)msg.wParam;
}
