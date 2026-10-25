/* Adapted from StardewTranslationInstaller Windows UI at f6dae4f494b4e2ef384af2ee82aad002c863ba78. */
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <commctrl.h>
#include <shellapi.h>
#include <shlobj.h>
#include <stdio.h>
#include <wchar.h>
#include "Locales.generated.h"

#define APP_TITLE L"Helltaker Languages"
#define WM_INSTALL_FINISHED (WM_APP + 1)
#define ID_RETRY 1001
#define ID_CHOOSE 1002
#define ID_LAUNCH 1003
#define ID_INSTALL 1004
#define ID_LOCALE 1005
#define ID_CHANGE 1006

static HWND statusLabel, progressBar, retryButton, chooseButton, launchButton, installButton, languageCombo, changeButton;
static HFONT uiFont, titleFont;
static volatile LONG installationRunning;
static BOOL discovering;
static WCHAR applicationDirectory[MAX_PATH * 4], selectedGamePath[MAX_PATH * 4], installedGamePath[MAX_PATH * 4];
static WCHAR statusFile[MAX_PATH * 4], gamePathFile[MAX_PATH * 4], localeFile[MAX_PATH * 4], selectedLocale[32];

static void setControlFont(HWND control) { SendMessageW(control, WM_SETFONT, (WPARAM)uiFont, TRUE); }

static void showControls(BOOL choosing, BOOL failed, BOOL ready, BOOL busy) {
    ShowWindow(progressBar, busy ? SW_SHOW : SW_HIDE);
    SendMessageW(progressBar, PBM_SETMARQUEE, busy, 35);
    ShowWindow(retryButton, failed ? SW_SHOW : SW_HIDE);
    ShowWindow(chooseButton, (choosing || failed) ? SW_SHOW : SW_HIDE);
    ShowWindow(installButton, choosing ? SW_SHOW : SW_HIDE);
    ShowWindow(launchButton, ready ? SW_SHOW : SW_HIDE);
    ShowWindow(changeButton, ready ? SW_SHOW : SW_HIDE);
    ShowWindow(languageCombo, choosing ? SW_SHOW : SW_HIDE);
}

static void showChoosingState(void) {
    SetWindowTextW(statusLabel, L"Install all 30 languages and choose the active language.\nYour originals are backed up; changes apply at the next game start.");
    showControls(TRUE, FALSE, FALSE, FALSE);
}

static void showFailureState(const WCHAR *message) {
    SetWindowTextW(statusLabel, message && message[0] ? message : L"Installation did not finish. Retry the installation.");
    showControls(FALSE, TRUE, FALSE, FALSE);
}

static BOOL readUtf8File(const WCHAR *path, WCHAR *destination, DWORD capacity) {
    HANDLE file = CreateFileW(path, GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE, NULL, OPEN_EXISTING, FILE_ATTRIBUTE_NORMAL, NULL);
    if (file == INVALID_HANDLE_VALUE) return FALSE;
    char buffer[4096]; DWORD bytesRead = 0;
    BOOL read = ReadFile(file, buffer, sizeof(buffer) - 1, &bytesRead, NULL);
    CloseHandle(file);
    if (!read || bytesRead == 0) return FALSE;
    buffer[bytesRead] = '\0';
    return MultiByteToWideChar(CP_UTF8, 0, buffer, -1, destination, (int)capacity) > 0;
}

static DWORD WINAPI installWorker(LPVOID parameter) {
    HWND window = (HWND)parameter;
    WCHAR scriptPath[MAX_PATH * 4], commandLine[MAX_PATH * 18], systemDirectory[MAX_PATH], powershellPath[MAX_PATH * 2];
    swprintf(scriptPath, _countof(scriptPath), L"%ls\\Resources\\install.ps1", applicationDirectory);
    GetSystemDirectoryW(systemDirectory, _countof(systemDirectory));
    swprintf(powershellPath, _countof(powershellPath), L"%ls\\WindowsPowerShell\\v1.0\\powershell.exe", systemDirectory);
    swprintf(commandLine, _countof(commandLine),
        L"\"%ls\" -NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File \"%ls\" -BaseDirectory \"%ls\" -StatusFile \"%ls\" -GamePathFile \"%ls\" -LocaleFile \"%ls\" -Mode %ls -Locale %ls",
        powershellPath, scriptPath, applicationDirectory, statusFile, gamePathFile, localeFile,
        discovering ? L"Discover" : L"Install", selectedLocale);
    if (selectedGamePath[0]) {
        size_t used = wcslen(commandLine);
        swprintf(commandLine + used, _countof(commandLine) - used, L" -GamePath \"%ls\"", selectedGamePath);
    }
    DeleteFileW(statusFile); DeleteFileW(gamePathFile); DeleteFileW(localeFile);
    installedGamePath[0] = L'\0';
    STARTUPINFOW startup = {0}; PROCESS_INFORMATION process = {0}; startup.cb = sizeof(startup);
    BOOL started = CreateProcessW(powershellPath, commandLine, NULL, NULL, FALSE, CREATE_NO_WINDOW,
        NULL, applicationDirectory, &startup, &process);
    DWORD exitCode = 1;
    if (started) {
        WaitForSingleObject(process.hProcess, INFINITE);
        GetExitCodeProcess(process.hProcess, &exitCode);
        CloseHandle(process.hThread); CloseHandle(process.hProcess);
    } else {
        FILE *status = _wfopen(statusFile, L"wb");
        if (status) { fputs("Windows PowerShell could not be started.", status); fclose(status); }
    }
    InterlockedExchange(&installationRunning, 0);
    PostMessageW(window, WM_INSTALL_FINISHED, (WPARAM)exitCode, 0);
    return 0;
}

static void startWorker(HWND window, BOOL discovery) {
    if (InterlockedCompareExchange(&installationRunning, 1, 0) != 0) return;
    discovering = discovery;
    LRESULT index = SendMessageW(languageCombo, CB_GETCURSEL, 0, 0);
    if (index < 0 || index >= (LRESULT)_countof(kLanguages)) index = 0;
    wcscpy(selectedLocale, kLanguages[index].code);
    SetWindowTextW(statusLabel, discovery ? L"Finding Helltaker…" : L"Verifying and installing all language packs…");
    showControls(FALSE, FALSE, FALSE, TRUE);
    HANDLE thread = CreateThread(NULL, 0, installWorker, window, 0, NULL);
    if (!thread) { InterlockedExchange(&installationRunning, 0); showFailureState(L"The installer worker could not be started."); return; }
    CloseHandle(thread);
}

static BOOL chooseGameFolder(HWND owner) {
    BROWSEINFOW browse = {0}; browse.hwndOwner = owner;
    browse.lpszTitle = L"Choose the Helltaker Steam folder";
    browse.ulFlags = BIF_RETURNONLYFSDIRS | BIF_NEWDIALOGSTYLE;
    PIDLIST_ABSOLUTE item = SHBrowseForFolderW(&browse);
    if (!item) return FALSE;
    BOOL resolved = SHGetPathFromIDListW(item, selectedGamePath);
    CoTaskMemFree(item); return resolved;
}

static LRESULT CALLBACK windowProcedure(HWND window, UINT message, WPARAM wParam, LPARAM lParam) {
    switch (message) {
        case WM_CREATE: {
            uiFont = CreateFontW(-18, 0, 0, 0, FW_NORMAL, FALSE, FALSE, FALSE, DEFAULT_CHARSET,
                OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY, DEFAULT_PITCH, L"Segoe UI");
            HWND title = CreateWindowW(L"STATIC", APP_TITLE, WS_CHILD | WS_VISIBLE, 36, 30, 520, 36, window, NULL, NULL, NULL);
            titleFont = CreateFontW(-25, 0, 0, 0, FW_SEMIBOLD, FALSE, FALSE, FALSE, DEFAULT_CHARSET,
                OUT_DEFAULT_PRECIS, CLIP_DEFAULT_PRECIS, CLEARTYPE_QUALITY, DEFAULT_PITCH, L"Segoe UI");
            SendMessageW(title, WM_SETFONT, (WPARAM)titleFont, TRUE);
            statusLabel = CreateWindowW(L"STATIC", L"Preparing installation…", WS_CHILD | WS_VISIBLE,
                38, 84, 500, 100, window, NULL, NULL, NULL);
            languageCombo = CreateWindowW(L"COMBOBOX", NULL, WS_CHILD | CBS_DROPDOWNLIST | WS_VSCROLL | WS_TABSTOP,
                38, 206, 500, 320, window, (HMENU)ID_LOCALE, NULL, NULL);
            WCHAR locale[LOCALE_NAME_MAX_LENGTH] = {0}; GetUserDefaultLocaleName(locale, _countof(locale));
            size_t preferred = 0;
            for (size_t i = 0; i < _countof(kLanguages); ++i) {
                SendMessageW(languageCombo, CB_ADDSTRING, 0, (LPARAM)kLanguages[i].name);
                if (_wcsicmp(locale, kLanguages[i].code) == 0) preferred = i;
            }
            if (!preferred) {
                WCHAR *dash = wcschr(locale, L'-'); if (dash) *dash = L'\0';
                for (size_t i = 0; i < _countof(kLanguages); ++i) if (_wcsicmp(locale, kLanguages[i].code) == 0) preferred = i;
            }
            SendMessageW(languageCombo, CB_SETCURSEL, preferred, 0);
            progressBar = CreateWindowW(PROGRESS_CLASSW, NULL, WS_CHILD | PBS_MARQUEE,
                38, 215, 500, 12, window, NULL, NULL, NULL);
            retryButton = CreateWindowW(L"BUTTON", L"Retry", WS_CHILD | BS_DEFPUSHBUTTON | WS_TABSTOP,
                350, 265, 188, 38, window, (HMENU)ID_RETRY, NULL, NULL);
            chooseButton = CreateWindowW(L"BUTTON", L"Choose game…", WS_CHILD | BS_PUSHBUTTON | WS_TABSTOP,
                38, 265, 180, 38, window, (HMENU)ID_CHOOSE, NULL, NULL);
            installButton = CreateWindowW(L"BUTTON", L"Install languages", WS_CHILD | BS_DEFPUSHBUTTON | WS_TABSTOP,
                350, 265, 188, 38, window, (HMENU)ID_INSTALL, NULL, NULL);
            launchButton = CreateWindowW(L"BUTTON", L"Launch game", WS_CHILD | BS_DEFPUSHBUTTON | WS_TABSTOP,
                350, 265, 188, 38, window, (HMENU)ID_LAUNCH, NULL, NULL);
            changeButton = CreateWindowW(L"BUTTON", L"Change language", WS_CHILD | BS_PUSHBUTTON | WS_TABSTOP,
                38, 265, 180, 38, window, (HMENU)ID_CHANGE, NULL, NULL);
            HWND controls[] = {statusLabel, languageCombo, retryButton, chooseButton, installButton, launchButton, changeButton};
            for (size_t i = 0; i < _countof(controls); ++i) setControlFont(controls[i]);
            PostMessageW(window, WM_APP, 0, 0);
            return 0;
        }
        case WM_APP: startWorker(window, TRUE); return 0;
        case WM_INSTALL_FINISHED: {
            if ((DWORD)wParam == 0 && readUtf8File(gamePathFile, installedGamePath, _countof(installedGamePath))) {
                wcscpy(selectedGamePath, installedGamePath);
                WCHAR active[32] = {0};
                if (readUtf8File(localeFile, active, _countof(active))) {
                    for (size_t i = 0; i < _countof(kLanguages); ++i) if (wcscmp(active, kLanguages[i].code) == 0) SendMessageW(languageCombo, CB_SETCURSEL, i, 0);
                }
                if (discovering) showChoosingState();
                else {
                    SetWindowTextW(statusLabel, L"All 30 language packs installed.\nThe selected language will be used at the next game start.");
                    showControls(FALSE, FALSE, TRUE, FALSE);
                }
            } else {
                WCHAR details[2048] = {0}; readUtf8File(statusFile, details, _countof(details)); showFailureState(details);
            }
            return 0;
        }
        case WM_COMMAND:
            switch (LOWORD(wParam)) {
                case ID_RETRY: startWorker(window, TRUE); return 0;
                case ID_INSTALL: startWorker(window, FALSE); return 0;
                case ID_CHOOSE: if (chooseGameFolder(window)) startWorker(window, TRUE); return 0;
                case ID_CHANGE: showChoosingState(); return 0;
                case ID_LAUNCH:
                    if ((INT_PTR)ShellExecuteW(window, L"open", L"steam://rungameid/1289310", NULL, NULL, SW_SHOWNORMAL) <= 32) showFailureState(L"Steam could not be opened. Launch Helltaker from your Steam library.");
                    else DestroyWindow(window);
                    return 0;
            }
            break;
        case WM_CLOSE:
            if (InterlockedCompareExchange(&installationRunning, 0, 0) != 0) { MessageBoxW(window, L"Installation is still in progress.", APP_TITLE, MB_OK | MB_ICONINFORMATION); return 0; }
            DestroyWindow(window); return 0;
        case WM_DESTROY:
            if (uiFont) DeleteObject(uiFont);
            if (titleFont) DeleteObject(titleFont);
            DeleteFileW(statusFile); DeleteFileW(gamePathFile); DeleteFileW(localeFile);
            PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(window, message, wParam, lParam);
}

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, PWSTR commandLine, int showCommand) {
    (void)previous; (void)commandLine;
    INITCOMMONCONTROLSEX controls = {sizeof(controls), ICC_PROGRESS_CLASS}; InitCommonControlsEx(&controls);
    CoInitializeEx(NULL, COINIT_APARTMENTTHREADED);
    WCHAR executable[MAX_PATH * 4]; DWORD length = GetModuleFileNameW(NULL, executable, _countof(executable));
    if (length == 0 || length >= _countof(executable)) return 1;
    WCHAR *separator = wcsrchr(executable, L'\\'); if (!separator) return 1; *separator = L'\0'; wcscpy(applicationDirectory, executable);
    WCHAR temp[MAX_PATH * 2]; GetTempPathW(_countof(temp), temp);
    swprintf(statusFile, _countof(statusFile), L"%lsVNRevival-Helltaker-Status-%lu.txt", temp, GetCurrentProcessId());
    swprintf(gamePathFile, _countof(gamePathFile), L"%lsVNRevival-Helltaker-Path-%lu.txt", temp, GetCurrentProcessId());
    swprintf(localeFile, _countof(localeFile), L"%lsVNRevival-Helltaker-Locale-%lu.txt", temp, GetCurrentProcessId());
    WNDCLASSEXW cls = {0}; cls.cbSize=sizeof(cls); cls.lpfnWndProc=windowProcedure; cls.hInstance=instance;
    cls.hIcon=LoadIconW(instance,MAKEINTRESOURCEW(1)); cls.hIconSm=cls.hIcon; cls.hCursor=LoadCursorW(NULL,IDC_ARROW);
    cls.hbrBackground=(HBRUSH)(COLOR_WINDOW+1); cls.lpszClassName=L"VNRevivalHelltakerInstallerWindow";
    if (!RegisterClassExW(&cls)) return 1;
    RECT desktop; SystemParametersInfoW(SPI_GETWORKAREA,0,&desktop,0);
    HWND window=CreateWindowExW(0,cls.lpszClassName,APP_TITLE,WS_OVERLAPPED|WS_CAPTION|WS_SYSMENU|WS_MINIMIZEBOX,
        desktop.left+(desktop.right-desktop.left-590)/2,desktop.top+(desktop.bottom-desktop.top-430)/2,
        590,430,NULL,NULL,instance,NULL);
    if (!window) return 1;
    ShowWindow(window,showCommand); UpdateWindow(window);
    MSG message;
    while (GetMessageW(&message,NULL,0,0)>0) { if (!IsDialogMessageW(window,&message)) { TranslateMessage(&message); DispatchMessageW(&message); } }
    CoUninitialize(); return (int)message.wParam;
}
