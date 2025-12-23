#pragma once

#include <windows.h>
#include <string>

class AudioSystem {
public:
    static void PlayHitSound();
    static void StartMusic(const std::wstring& path);
    static void StopMusic();
    static void SeekMusic(int positionMs);  // Seek to position in milliseconds
    static void PauseMusic();  // Pause playback
    static void ResumeMusic();  // Resume playback
    static bool IsMusicPlaying();  // Check if music is playing
    static bool IsMusicLoaded();  // Check if music is loaded (even if paused)
    
private:
    static std::string GetHitSoundPath();
    static std::wstring ResolveWidePath(const std::wstring& relative);
    static std::string ResolvePath(const std::string& relative);
};


