#pragma once

#include "Chart.h"
#include "Judgement.h"
#include "FeedbackSprite.h"
#include "SliderState.h"
#include "SpinnerState.h"
#include "../core/Constants.h"
#include "../graphics/ChartArea.h"
#include <vector>
#include <chrono>

class GameplayManager {
public:
    static void Initialize();
    static void Shutdown();
    
    // Chart management
    static bool LoadChart(SongID songID);
    static void StartChart();
    static void StopChart();
    static void UpdateChart(float deltaTime);
    
    // Judging
    static void JudgeTapAtChart(int chartX, int chartY);
    static void ApplyJudgement(Judgement j, const Note& note);
    
    // Feedback
    static void SpawnFeedback(int chartX, int chartY, const TextureLoader::Texture& texture);
    static void SpawnComboBurst();
    
    // Getters
    static const Chart& GetCurrentChart() { return s_currentChart; }
    static bool IsChartLoaded() { return s_chartLoaded; }
    static bool IsChartPlaying() { return s_chartPlaying; }
    static int GetCurrentChartTime() { return s_currentChartTime; }
    static int GetCombo() { return s_combo; }
    static float GetHealth() { return s_health; }
    static const std::vector<FeedbackSprite>& GetFeedbacks() { return s_feedbacks; }
    static const std::vector<bool>& GetNoteJudged() { return s_noteJudged; }
    static const std::vector<SpinnerTrackingData>& GetActiveSpinners() { return s_activeSpinners; }
    
    // Slider tracking
    static void JudgeSliderStart(int chartX, int chartY);
    static void UpdateSliderTracking(int chartX, int chartY);
    static void UpdateSliders(int currentTime);
    static void HandleMouseMove(int chartX, int chartY);  // For continuous slider tracking
    
    // Spinner tracking
    static void UpdateSpinnerRotation(int chartX, int chartY);
    static void UpdateSpinners(int currentTime);
    
    // Song data
    static const std::vector<std::string>& GetSongNames() { return s_songNames; }
    static const std::vector<float>& GetSongBPMs() { return s_songBPMs; }
    static SongID GetCurrentSong() { return s_currentSong; }
    static void SetCurrentSong(SongID songID) { s_currentSong = songID; }
    
    // Update (called from main game loop)
    static void Update(float deltaTime);
    
private:
    static Chart s_currentChart;
    static bool s_chartLoaded;
    static int s_currentChartTime;
    static bool s_chartPlaying;
    static std::vector<bool> s_noteJudged;
    static std::vector<FeedbackSprite> s_feedbacks;
    static int s_combo;
    static float s_health;
    static std::chrono::high_resolution_clock::time_point s_chartStartTime;
    
    // Slider tracking
    static std::vector<SliderTrackingData> s_activeSliders;
    
    // Spinner tracking
    static std::vector<SpinnerTrackingData> s_activeSpinners;
    
    static SongID s_currentSong;
    static std::vector<std::string> s_songNames;
    static std::vector<float> s_songBPMs;
    
    static void UpdateFeedbackLifetimes();
    static void AutoMissNotes();
};


