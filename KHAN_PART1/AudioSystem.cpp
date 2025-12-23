#include "AudioSystem.h"
#include <mmsystem.h>
#include <string>
#include <vector>
#include <iostream>
#include <windows.h>

#pragma comment(lib, "winmm.lib")

static std::wstring s_currentAlias;  // Dynamic alias to avoid conflicts
static bool s_isPlaybackRequested = false;  // Debounce flag to prevent audio restart loop

static void CloseMusicStream() {
    if (!s_currentAlias.empty()) {
        mciSendStringW((std::wstring(L"stop ") + s_currentAlias).c_str(), nullptr, 0, nullptr);
        mciSendStringW((std::wstring(L"close ") + s_currentAlias).c_str(), nullptr, 0, nullptr);
        s_currentAlias.clear();
    }
    s_isPlaybackRequested = false;  // Reset flag when closing
}

static std::wstring GetShortPath(const std::wstring& longPath) {
    long length = GetShortPathNameW(longPath.c_str(), nullptr, 0);
    if (length == 0) {
        return longPath;  // Fallback to original if conversion fails
    }
    std::vector<wchar_t> buffer(length);
    GetShortPathNameW(longPath.c_str(), buffer.data(), length);
    return std::wstring(buffer.data());
}

std::string AudioSystem::ResolvePath(const std::string& relative) {
    char modulePath[MAX_PATH] = {};
    GetModuleFileNameA(nullptr, modulePath, MAX_PATH);
    std::string base = modulePath;
    size_t slash = base.find_last_of("\\/");
    if (slash != std::string::npos) {
        base = base.substr(0, slash + 1);
    }
    return base + relative;
}

std::wstring AudioSystem::ResolveWidePath(const std::wstring& relative) {
    wchar_t modulePath[MAX_PATH] = {};
    GetModuleFileNameW(nullptr, modulePath, MAX_PATH);
    std::wstring base = modulePath;
    size_t slash = base.find_last_of(L"\\/");
    if (slash != std::wstring::npos) {
        base = base.substr(0, slash + 1);
    }
    return base + relative;
}

void AudioSystem::PlayHitSound() {
    std::string hitSoundPath = ResolvePath(GetHitSoundPath());
    if (!PlaySoundA(hitSoundPath.c_str(), nullptr, SND_FILENAME | SND_ASYNC | SND_NODEFAULT)) {
        std::cerr << "AudioSystem: Failed to play hit sound at " << hitSoundPath << std::endl;
    }
}

void AudioSystem::StartMusic(const std::wstring& path) {
    // Prevent spamming - if we already requested playback, don't restart
    if (s_isPlaybackRequested) {
        // Check if actually playing now (MCI might have caught up)
        if (IsMusicPlaying()) {
            return;  // Already playing, don't restart
        }
        // If still not playing after a moment, allow restart (maybe it failed)
    }
    
    StopMusic();
    s_isPlaybackRequested = false;  // Reset flag when stopping

    if (path.empty()) {
        std::wcerr << L"AudioSystem: Empty path provided" << std::endl;
        return;
    }
    
    std::wstring absolute = ResolveWidePath(path);
    std::wcout << L"AudioSystem: Resolved path: " << absolute << std::endl;
    
    // Check if file exists
    DWORD fileAttributes = GetFileAttributesW(absolute.c_str());
    if (fileAttributes == INVALID_FILE_ATTRIBUTES) {
        DWORD error = GetLastError();
        std::wcerr << L"AudioSystem: File does not exist: " << absolute << L" (error: " << error << L")" << std::endl;
        return;
    }

    // Convert to short path (8.3 format) - MCI has issues with long paths and spaces
    std::wstring shortPath = GetShortPath(absolute);
    std::wcout << L"AudioSystem: Short path: " << shortPath << std::endl;
    
    // Generate unique alias to avoid conflicts from previous sessions
    s_currentAlias = L"EBA_BGM_" + std::to_wstring(GetTickCount());

    std::wstring openCmd = L"open \"" + shortPath + L"\" type waveaudio alias " + s_currentAlias;
    MCIERROR mciError = mciSendStringW(openCmd.c_str(), nullptr, 0, nullptr);
    if (mciError != 0) {
        wchar_t errorBuffer[256] = {};
        mciGetErrorStringW(mciError, errorBuffer, 256);
        std::wcerr << L"AudioSystem: Failed to open music file: " << shortPath << std::endl;
        std::wcerr << L"AudioSystem: MCI Error: " << errorBuffer << L" (code: " << mciError << L")" << std::endl;
        s_currentAlias.clear();
        return;
    }

    // Set volume to maximum (MCI uses 0-1000 range)
    std::wstring volumeCmd = L"setaudio " + s_currentAlias + L" volume to 1000";
    mciSendStringW(volumeCmd.c_str(), nullptr, 0, nullptr);
    
    // Use "seek to start" then "play" for better reliability
    std::wstring seekCmd = L"seek " + s_currentAlias + L" to start";
    mciSendStringW(seekCmd.c_str(), nullptr, 0, nullptr);
    
    // Check status before playing
    wchar_t statusBuffer[256] = {};
    std::wstring statusCmd = L"status " + s_currentAlias + L" ready";
    MCIERROR statusError = mciSendStringW(statusCmd.c_str(), statusBuffer, 256, nullptr);
    if (statusError == 0) {
        std::wcout << L"AudioSystem: Device ready: " << statusBuffer << std::endl;
    }
    
    std::wstring playCmd = L"play " + s_currentAlias;
    mciError = mciSendStringW(playCmd.c_str(), nullptr, 0, nullptr);
    if (mciError != 0) {
        wchar_t errorBuffer[256] = {};
        mciGetErrorStringW(mciError, errorBuffer, 256);
        std::wcerr << L"AudioSystem: Failed to play music: " << shortPath << std::endl;
        std::wcerr << L"AudioSystem: MCI Error: " << errorBuffer << L" (code: " << mciError << L")" << std::endl;
        CloseMusicStream();
    } else {
        std::wcout << L"AudioSystem: Successfully started playing: " << shortPath << std::endl;
        
        // Verify it's actually playing
        Sleep(100);  // Give it a moment
        bool isPlaying = IsMusicPlaying();
        std::wcout << L"AudioSystem: After play command, IsPlaying() = " << (isPlaying ? L"YES" : L"NO") << std::endl;
        
        // Check actual playback status
        wchar_t modeBuffer[256] = {};
        std::wstring modeCmd = L"status " + s_currentAlias + L" mode";
        if (mciSendStringW(modeCmd.c_str(), modeBuffer, 256, nullptr) == 0) {
            std::wcout << L"AudioSystem: Actual playback mode: " << modeBuffer << std::endl;
        }
        
        // Mark that we've requested playback - prevent restart loop
        s_isPlaybackRequested = true;
    }
}

void AudioSystem::StopMusic() {
    CloseMusicStream();
}

void AudioSystem::SeekMusic(int positionMs) {
    if (positionMs < 0) positionMs = 0;
    if (s_currentAlias.empty()) return;
    
    // Convert milliseconds to MCI time format (milliseconds)
    std::wstring seekCmd = L"seek " + s_currentAlias + L" to " + std::to_wstring(positionMs);
    MCIERROR mciError = mciSendStringW(seekCmd.c_str(), nullptr, 0, nullptr);
    if (mciError != 0) {
        wchar_t errorBuffer[256] = {};
        mciGetErrorStringW(mciError, errorBuffer, 256);
        std::wcerr << L"AudioSystem: Seek failed - " << errorBuffer << L" (code: " << mciError << L")" << std::endl;
    }
}

void AudioSystem::PauseMusic() {
    if (s_currentAlias.empty()) return;
    std::wstring pauseCmd = L"pause " + s_currentAlias;
    mciSendStringW(pauseCmd.c_str(), nullptr, 0, nullptr);
}

void AudioSystem::ResumeMusic() {
    if (s_currentAlias.empty()) return;
    std::wstring resumeCmd = L"resume " + s_currentAlias;
    mciSendStringW(resumeCmd.c_str(), nullptr, 0, nullptr);
}

bool AudioSystem::IsMusicPlaying() {
    if (s_currentAlias.empty()) return false;
    
    wchar_t status[256] = {};
    std::wstring statusCmd = L"status " + s_currentAlias + L" mode";
    if (mciSendStringW(statusCmd.c_str(), status, 256, nullptr) == 0) {
        std::wstring mode(status);
        return mode.find(L"playing") != std::wstring::npos;
    }
    return false;
}

bool AudioSystem::IsMusicLoaded() {
    return !s_currentAlias.empty();
}

std::string AudioSystem::GetHitSoundPath() {
    return "assets/sounds/hit.wav";
}

