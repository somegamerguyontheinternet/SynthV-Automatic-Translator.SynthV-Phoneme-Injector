#include <windows.h>
#include "phoneme_hook.h"

static volatile LONG g_initialized = FALSE;

BOOL APIENTRY DllMain(HMODULE hDll, DWORD reason, LPVOID reserved) {
    (void)reserved;

    switch (reason) {
    case DLL_PROCESS_ATTACH:
        if (InterlockedCompareExchange(&g_initialized, TRUE, FALSE) == FALSE) {
            DisableThreadLibraryCalls(hDll);
            PhonemeHook_Initialize(hDll);
        }
        break;

    case DLL_PROCESS_DETACH:
        if (g_initialized) {
            PhonemeHook_Shutdown();
            InterlockedExchange(&g_initialized, FALSE);
        }
        break;
    }
    return TRUE;
}
