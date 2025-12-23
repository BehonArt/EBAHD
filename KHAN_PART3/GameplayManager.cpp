#define NOMINMAX 1
#include <windows.h>
#include "GameplayManager.h"
#include "ChartLoader.h"
#include "SliderState.h"
#include "SpinnerState.h"
#include "SliderPath.h"
#include "../audio/AudioSystem.h"
#include "../graphics/GraphicsAssets.h"
#include "../utils/DifficultyCalculations.h"
#include <iostream>
#include <algorithm>
#include <cmath>

// Static member definitions
Chart GameplayManager::s_currentChart;
bool GameplayManager::s_chartLoaded = false;
int GameplayManager::s_currentChartTime = 0;
bool GameplayManager::s_chartPlaying = false;
std::vector<bool> GameplayManager::s_noteJudged;
std::vector<FeedbackSprite> GameplayManager::s_feedbacks;
int GameplayManager::s_combo = 0;
float GameplayManager::s_health = 1.0f;
std::chrono::high_resolution_clock::time_point GameplayManager::s_chartStartTime;

// Slider tracking
std::vector<SliderTrackingData> GameplayManager::s_activeSliders;

// Spinner tracking
std::vector<SpinnerTrackingData> GameplayManager::s_activeSpinners;

SongID GameplayManager::s_currentSong = SongID::WALKIE_TALKIE_MAN;
std::vector<std::string> GameplayManager::s_songNames = {
    "Walkie Talkie Man",
    "I Was Born to Love You", 
    "Sk8er Boi",
    "Makes No Difference"
};

std::vector<float> GameplayManager::s_songBPMs = {
    141.0f,  // Walkie Talkie Man (reference: 141 BPM from songbpm.com)
    139.0f,  // I Was Born to Love You (reference: 139 BPM from songbpm.com)
    150.0f,  // Sk8er Boi (reference: 150 BPM from songbpm.com)
    108.0f   // Makes No Difference (reference: 108 BPM from songbpm.com)
};

void GameplayManager::Initialize() {
    s_combo = 0;
    s_health = 1.0f;
    s_chartLoaded = false;
    s_chartPlaying = false;
    s_currentChartTime = 0;
    s_activeSliders.clear();
    s_activeSpinners.clear();
}

void GameplayManager::Shutdown() {
    s_feedbacks.clear();
    s_noteJudged.clear();
    s_activeSliders.clear();
    s_activeSpinners.clear();
}

bool GameplayManager::LoadChart(SongID songID) {
    // Reset playback state when loading a chart so it doesn't auto-start
    s_chartPlaying = false;
    s_currentChartTime = 0;
    s_chartStartTime = std::chrono::high_resolution_clock::time_point{};
    AudioSystem::StopMusic();
    
    // Try to load from JSON file first
    std::string chartPath;
    switch (songID) {
        case SongID::WALKIE_TALKIE_MAN:
            chartPath = "assets/charts/eba_walkie_talkie_man_remastered.json";
            break;
        case SongID::I_WAS_BORN_TO_LOVE_YOU:
            chartPath = "assets/charts/i_was_born_to_love_you.json";
            break;
        case SongID::SK8ER_BOI:
            chartPath = "assets/charts/sk8er_boi.json";
            break;
        case SongID::MAKES_NO_DIFFERENCE:
            chartPath = "assets/charts/makes_no_difference.json";
            break;
        default:
            chartPath = "assets/charts/eba_walkie_talkie_man_remastered.json";
            break;
    }
    
    // Try loading from JSON file
    if (ChartLoader::LoadFromFile(chartPath, s_currentChart)) {
        // Successfully loaded from JSON
        s_chartLoaded = true;
        s_noteJudged.assign(s_currentChart.notes.size(), false);
        std::cout << "Loaded chart from JSON: " << s_currentChart.metadata.title << std::endl;
        std::cout << "Total notes: " << s_currentChart.notes.size() << std::endl;
        return true;
    }
    
    // Fallback to hardcoded data if JSON file doesn't exist
    std::cout << "JSON chart not found, using fallback data for: " << s_songNames[static_cast<int>(songID)] << std::endl;
    
    // Load chart data based on song ID (fallback)
    s_currentChart.metadata.title = s_songNames[static_cast<int>(songID)];
    s_currentChart.metadata.artist = "Various Artists";
    s_currentChart.metadata.creator = "Elite Beat Agents: Music LIVES!";
    s_currentChart.metadata.version = "Normal";
    s_currentChart.metadata.bpm = s_songBPMs[static_cast<int>(songID)];
    
    // Set audio and background files
    switch (songID) {
        case SongID::WALKIE_TALKIE_MAN:
            s_currentChart.metadata.audioFile = "assets/music/walkie_talkie_man.wav";
            s_currentChart.metadata.backgroundFile = "assets/textures/backgrounds/bg0_m.png";
            break;
        case SongID::I_WAS_BORN_TO_LOVE_YOU:
            s_currentChart.metadata.audioFile = "assets/music/i_was_born_to_love_you.wav";
            s_currentChart.metadata.backgroundFile = "assets/textures/backgrounds/bg1_m.png";
            break;
        case SongID::SK8ER_BOI:
            s_currentChart.metadata.audioFile = "assets/music/sk8er_boi.wav";
            s_currentChart.metadata.backgroundFile = "assets/textures/backgrounds/bg2_m.png";
            break;
        case SongID::MAKES_NO_DIFFERENCE:
            s_currentChart.metadata.audioFile = "assets/music/makes_no_difference.wav";
            s_currentChart.metadata.backgroundFile = "assets/textures/backgrounds/bg3_m.png";
            break;
        default:
            s_currentChart.metadata.audioFile = "assets/music/walkie_talkie_man.wav";
            s_currentChart.metadata.backgroundFile = "assets/textures/backgrounds/bg0_m.png";
            break;
    }
    
    // Add difficulty
    ChartDifficulty diff;
    diff.name = "Normal";
    diff.starRating = 2.5f;
    diff.circleSize = 4.0f;
    diff.approachRate = 5.0f;
    diff.overallDifficulty = 5.0f;
    diff.hpDrainRate = 4.0f;
    diff.sliderMultiplier = 1.4f;
    diff.sliderTickRate = 1.0f;
    s_currentChart.difficulties.clear();
    s_currentChart.difficulties.push_back(diff);
    
    // Add notes (simplified pattern for now)
    // This will be replaced with proper JSON parsing
    std::vector<int> noteTimes = {
        13000, 15000, 17000, 19000, 21000, 23000, 25000, 27000, 29000, 31000,
        33000, 35000, 37000, 39000, 41000, 43000, 45000, 47000, 49000, 51000,
        53000, 55000, 57000, 59000, 61000, 63000, 65000, 67000, 69000, 71000,
        73000, 75000, 77000, 79000, 81000, 83000, 85000, 87000, 89000, 91000,
        93000, 95000, 97000, 99000, 101000, 103000, 105000, 107000, 109000, 111000,
        113000, 115000
    };
    
    std::vector<std::pair<int, int>> notePositions = {
        {256, 192}, {384, 192}, {256, 192}, {128, 192}, {256, 192},
        {384, 192}, {256, 192}, {128, 192}, {256, 192}, {384, 192},
        {256, 192}, {128, 192}, {256, 192}, {384, 192}, {256, 192},
        {128, 192}, {256, 192}, {384, 192}, {256, 192}, {128, 192},
        {256, 192}, {384, 192}, {256, 192}, {128, 192}, {256, 192},
        {384, 192}, {256, 192}, {128, 192}, {256, 192}, {384, 192},
        {256, 192}, {128, 192}, {256, 192}, {384, 192}, {256, 192},
        {128, 192}, {256, 192}, {384, 192}, {256, 192}, {128, 192},
        {256, 192}, {384, 192}, {256, 192}, {128, 192}, {256, 192},
        {384, 192}, {256, 192}, {128, 192}, {256, 192}, {384, 192},
        {256, 192}, {128, 192}, {256, 192}, {384, 192}, {256, 192},
        {128, 192}, {256, 192}
    };
    
    s_currentChart.notes.clear();
    for (size_t i = 0; i < noteTimes.size(); i++) {
        Note note;
        note.type = NoteType::CIRCLE;
        note.time = noteTimes[i];
        note.x = notePositions[i].first;
        note.y = notePositions[i].second;
        note.hitSound = HitSound::NORMAL;
        s_currentChart.notes.push_back(note);
    }
    
    // Add spinner at the end
    Note spinner;
    spinner.type = NoteType::SPINNER;
    spinner.time = 291000;
    spinner.x = 256;
    spinner.y = 192;
    spinner.hitSound = HitSound::SPINNER;
    spinner.spinnerDuration = 5000;
    spinner.spinnerRequiredRotation = 6.28f;
    s_currentChart.notes.push_back(spinner);
    
    s_chartLoaded = true;
    s_noteJudged.assign(s_currentChart.notes.size(), false);
    std::cout << "Loaded chart (fallback): " << s_currentChart.metadata.title << " by " << s_currentChart.metadata.artist << std::endl;
    std::cout << "Total notes: " << s_currentChart.notes.size() << std::endl;
    return true;
}

void GameplayManager::StartChart() {
    if (s_chartLoaded) {
        s_chartPlaying = true;
        s_currentChartTime = 0;
        std::cout << "Started chart playback!" << std::endl;
        // Start music and anchor time
        std::wstring audioPath(s_currentChart.metadata.audioFile.begin(), s_currentChart.metadata.audioFile.end());
        AudioSystem::StartMusic(audioPath);
        s_chartStartTime = std::chrono::high_resolution_clock::now();
    }
}

void GameplayManager::StopChart() {
    s_chartPlaying = false;
    s_currentChartTime = 0;
    s_chartStartTime = std::chrono::high_resolution_clock::time_point{};
    std::cout << "Stopped chart playback!" << std::endl;
    AudioSystem::StopMusic();
}

void GameplayManager::UpdateChart(float deltaTime) {
    if (!s_chartPlaying || !s_chartLoaded) return;

    // Update chart time (convert deltaTime from seconds to milliseconds)
    s_currentChartTime += static_cast<int>(deltaTime * 1000.0f);

    // Check for notes that should be visible (approach circle timing)
    // For now, just log when we pass note times
    for (const auto& note : s_currentChart.notes) {
        if (note.time == s_currentChartTime) {
            std::cout << "Note at time " << note.time << "ms: (" << note.x << ", " << note.y << ")" << std::endl;
            // Play hit sound for every note
            AudioSystem::PlayHitSound();
        }
    }
}

void GameplayManager::Update(float deltaTime) {
    if (s_chartPlaying) {
        // Anchor chart time to audio start
        auto now = std::chrono::high_resolution_clock::now();
        auto elapsed = std::chrono::duration_cast<std::chrono::milliseconds>(now - s_chartStartTime).count();
        s_currentChartTime = (int)elapsed;

        // Update slider tracking and completion
        UpdateSliders(s_currentChartTime);
        
        // Update spinner tracking and completion
        UpdateSpinners(s_currentChartTime);

        // Auto-miss notes that have passed beyond last window
        AutoMissNotes();
    }
    
    // Update feedback lifetimes
    UpdateFeedbackLifetimes();
}

void GameplayManager::AutoMissNotes() {
    if (s_noteJudged.size() == s_currentChart.notes.size()) {
        // Get timing windows from difficulty (configurable!)
        double overallDifficulty = 5.0;
        if (!s_currentChart.difficulties.empty()) {
            overallDifficulty = s_currentChart.difficulties[0].overallDifficulty;
        }
        Difficulty::TimingWindows windows = Difficulty::CalculateTimingWindows(overallDifficulty);
        
        // Use miss window (X) for auto-miss
        int missWindow = (int)windows.missX;
        
        for (size_t i = 0; i < s_currentChart.notes.size(); ++i) {
            if (s_noteJudged[i]) continue;
            
            const Note& note = s_currentChart.notes[i];
            
            // For sliders, check if start time has passed beyond miss window
            if (note.type == NoteType::SLIDER) {
                // Check if slider start was missed
                bool isTracking = false;
                for (const auto& tracking : s_activeSliders) {
                    if (tracking.noteIndex == i) {
                        isTracking = true;
                        break;
                    }
                }
                
                if (!isTracking && note.time + missWindow < s_currentChartTime) {
                    // Slider start was missed
                    s_noteJudged[i] = true;
                    ApplyJudgement(Judgement::MISS, note);
                }
                // If tracking, UpdateSliders will handle completion
                continue;
            }
            
            // For spinners, check if start time has passed beyond miss window
            if (note.type == NoteType::SPINNER) {
                // Check if spinner was missed (not started in time)
                bool isTracking = false;
                for (const auto& tracking : s_activeSpinners) {
                    if (tracking.noteIndex == i) {
                        isTracking = true;
                        break;
                    }
                }
                
                if (!isTracking && note.time + missWindow < s_currentChartTime) {
                    // Spinner was missed
                    s_noteJudged[i] = true;
                    ApplyJudgement(Judgement::MISS, note);
                }
                // If tracking, UpdateSpinners will handle completion
                continue;
            }
            
            // For other note types, auto-miss if beyond window
            if (note.time + missWindow < s_currentChartTime) {
                s_noteJudged[i] = true;
                ApplyJudgement(Judgement::MISS, note);
            }
        }
    }
}

void GameplayManager::UpdateFeedbackLifetimes() {
    int ct = s_currentChartTime;
    std::vector<FeedbackSprite> keep;
    keep.reserve(s_feedbacks.size());
    for (const auto& fb : s_feedbacks) {
        if (fb.expiryTimeMs > ct) keep.push_back(fb);
    }
    s_feedbacks.swap(keep);
}

void GameplayManager::JudgeTapAtChart(int chartX, int chartY) {
    if (!s_chartLoaded || !s_chartPlaying) return;
    
    // Check for slider starts first (they need special handling)
    JudgeSliderStart(chartX, chartY);
    
    // Get timing windows from difficulty (configurable!)
    double overallDifficulty = 5.0;
    if (!s_currentChart.difficulties.empty()) {
        overallDifficulty = s_currentChart.difficulties[0].overallDifficulty;
    }
    Difficulty::TimingWindows windows = Difficulty::CalculateTimingWindows(overallDifficulty);
    
    // Convert to integer milliseconds for comparison
    int judge300 = (int)windows.perfect300;
    int judge100 = (int)windows.good100;
    int judge50 = (int)windows.okay50;
    
    int bestIndex = -1;
    int bestAbsDt = 999999;
    for (size_t i = 0; i < s_currentChart.notes.size(); ++i) {
        if (s_noteJudged.size() != s_currentChart.notes.size()) break;
        if (s_noteJudged[i]) continue;
        const Note& n = s_currentChart.notes[i];
        
        // Skip sliders and spinners (handled separately)
        if (n.type == NoteType::SLIDER || n.type == NoteType::SPINNER) continue;
        
        int dt = n.time - s_currentChartTime; // positive if in future
        int absdt = dt >= 0 ? dt : -dt;
        if (absdt > judge50) continue; // outside window
        int dx = n.x - chartX;
        int dy = n.y - chartY;
        if ((dx*dx + dy*dy) > (NOTE_RADIUS_CHART * NOTE_RADIUS_CHART)) continue;
        if (absdt < bestAbsDt) {
            bestAbsDt = absdt;
            bestIndex = (int)i;
        }
    }
    if (bestIndex >= 0) {
        const Note& n = s_currentChart.notes[bestIndex];
        Judgement j = Judgement::HIT50;
        if (bestAbsDt <= judge300) j = Judgement::HIT300;
        else if (bestAbsDt <= judge100) j = Judgement::HIT100;
        s_noteJudged[bestIndex] = true;
        ApplyJudgement(j, n);
    }
    
    // Update slider tracking (for active sliders)
    UpdateSliderTracking(chartX, chartY);
    
    // Update spinner rotation (for active spinners)
    UpdateSpinnerRotation(chartX, chartY);
}

void GameplayManager::ApplyJudgement(Judgement j, const Note& note) {
    switch (j) {
        case Judgement::HIT300:
            s_combo++;
            s_health = std::min(1.0f, s_health + 0.04f);
            SpawnFeedback(note.x, note.y, GraphicsAssets::GetHit300());
            if (s_combo % 10 == 0) {
                SpawnComboBurst();
            }
            AudioSystem::PlayHitSound();
            break;
        case Judgement::HIT100:
            s_combo++;
            s_health = std::min(1.0f, s_health + 0.02f);
            SpawnFeedback(note.x, note.y, GraphicsAssets::GetHit100());
            if (s_combo % 10 == 0) {
                SpawnComboBurst();
            }
            AudioSystem::PlayHitSound();
            break;
        case Judgement::HIT50:
            s_combo++;
            s_health = std::min(1.0f, s_health + 0.01f);
            SpawnFeedback(note.x, note.y, GraphicsAssets::GetHit50());
            if (s_combo % 10 == 0) {
                SpawnComboBurst();
            }
            AudioSystem::PlayHitSound();
            break;
        case Judgement::MISS:
            s_combo = 0;
            s_health = std::max(0.0f, s_health - 0.08f);
            SpawnFeedback(note.x, note.y, GraphicsAssets::GetHitMiss());
            break;
        default: break;
    }
}

void GameplayManager::SpawnFeedback(int chartX, int chartY, const TextureLoader::Texture& texture) {
    if (!texture.isValid) return;
    FeedbackSprite fb;
    fb.chartX = chartX;
    fb.chartY = chartY;
    fb.expiryTimeMs = s_currentChartTime + FEEDBACK_LIFETIME_MS;
    fb.texture = texture;
    s_feedbacks.push_back(fb);
}

void GameplayManager::SpawnComboBurst() {
    const auto& comboBurst = GraphicsAssets::GetComboBurst();
    if (!comboBurst.isValid) return;
    FeedbackSprite fb;
    // Position combo burst on the left side of the screen
    fb.chartX = 64; // Left side of chart area (640/10)
    fb.chartY = 192; // Middle of chart area (480/2)
    fb.expiryTimeMs = s_currentChartTime + FEEDBACK_LIFETIME_MS * 2; // Longer display time for combo burst
    fb.texture = comboBurst;
    s_feedbacks.push_back(fb);
}

void GameplayManager::JudgeSliderStart(int chartX, int chartY) {
    if (!s_chartLoaded || !s_chartPlaying) return;
    
    // Get timing windows
    double overallDifficulty = 5.0;
    if (!s_currentChart.difficulties.empty()) {
        overallDifficulty = s_currentChart.difficulties[0].overallDifficulty;
    }
    Difficulty::TimingWindows windows = Difficulty::CalculateTimingWindows(overallDifficulty);
    int judge300 = (int)windows.perfect300;
    int judge100 = (int)windows.good100;
    int judge50 = (int)windows.okay50;
    
    // Find closest unjudged slider start
    int bestIndex = -1;
    int bestAbsDt = 999999;
    
    for (size_t i = 0; i < s_currentChart.notes.size(); ++i) {
        if (s_currentChart.notes[i].type != NoteType::SLIDER) continue;
        if (s_noteJudged.size() != s_currentChart.notes.size()) break;
        
        // Check if already tracking this slider
        bool alreadyTracking = false;
        for (const auto& tracking : s_activeSliders) {
            if (tracking.noteIndex == i && tracking.state != SliderState::UNJUDGED) {
                alreadyTracking = true;
                break;
            }
        }
        if (alreadyTracking) continue;
        
        const Note& note = s_currentChart.notes[i];
        int dt = note.time - s_currentChartTime;
        int absdt = dt >= 0 ? dt : -dt;
        if (absdt > judge50) continue; // outside window
        
        // Check position (start of slider)
        int dx = note.x - chartX;
        int dy = note.y - chartY;
        int distSq = dx * dx + dy * dy;
        if (distSq > (NOTE_RADIUS_CHART * NOTE_RADIUS_CHART)) continue;
        
        if (absdt < bestAbsDt) {
            bestAbsDt = absdt;
            bestIndex = (int)i;
        }
    }
    
    if (bestIndex >= 0) {
        const Note& note = s_currentChart.notes[bestIndex];
        
        // Judge slider start
        Judgement startJ = Judgement::HIT50;
        if (bestAbsDt <= judge300) startJ = Judgement::HIT300;
        else if (bestAbsDt <= judge100) startJ = Judgement::HIT100;
        
        // Create slider tracking data
        SliderTrackingData tracking;
        tracking.noteIndex = bestIndex;
        tracking.state = SliderState::START_JUDGED;
        tracking.startJudgementTime = s_currentChartTime;
        tracking.startHit = true;
        tracking.lastTrackedTime = s_currentChartTime;
        tracking.currentProgress = 0.0f;
        tracking.trackingActive = true;
        
        s_activeSliders.push_back(tracking);
        
        // Apply start judgement (but don't mark note as fully judged yet)
        ApplyJudgement(startJ, note);
        
        std::cout << "[Slider] Start judged: " << bestIndex << " at " << s_currentChartTime << "ms" << std::endl;
    }
}

void GameplayManager::UpdateSliderTracking(int chartX, int chartY) {
    if (!s_chartLoaded || !s_chartPlaying) return;
    
    // Update tracking for all active sliders
    for (auto& tracking : s_activeSliders) {
        if (tracking.state != SliderState::START_JUDGED && tracking.state != SliderState::ACTIVE) {
            continue;
        }
        
        const Note& note = s_currentChart.notes[tracking.noteIndex];
        if (!note.sliderPath.IsValid()) continue;
        
        // Calculate expected sliderball position
        float elapsedTime = (float)(s_currentChartTime - note.time);
        float totalDuration = (float)note.sliderDuration;
        
        if (totalDuration > 0.0f && elapsedTime >= 0.0f) {
            float progress = (elapsedTime / totalDuration) * (float)note.sliderRepeatCount;
            
            // Get expected sliderball position
            Vec2 expectedPos = note.sliderPath.GetPositionWithRepeats(progress, note.sliderRepeatCount);
            
            // Check if player is near the sliderball
            int dx = chartX - (int)expectedPos.x;
            int dy = chartY - (int)expectedPos.y;
            int distSq = dx * dx + dy * dy;
            
            // Tracking threshold (larger than note radius for easier tracking)
            int trackingThreshold = SLIDER_BALL_RADIUS_CHART * 2;  // 2x ball radius
            int thresholdSq = trackingThreshold * trackingThreshold;
            
            if (distSq <= thresholdSq) {
                tracking.trackingActive = true;
                tracking.lastTrackedTime = s_currentChartTime;
                tracking.currentProgress = progress;
                tracking.state = SliderState::ACTIVE;
            } else {
                // Player not following - check if they're too far off
                // Allow some leniency before marking as failed
                int failThreshold = SLIDER_BALL_RADIUS_CHART * 4;  // 4x ball radius
                int failThresholdSq = failThreshold * failThreshold;
                
                if (distSq > failThresholdSq) {
                    // Too far off - might fail, but give some grace period
                    // (tracking will be checked in UpdateSliders)
                }
            }
        }
    }
}

void GameplayManager::UpdateSliders(int currentTime) {
    if (!s_chartLoaded) return;
    
    // Update all active sliders
    std::vector<SliderTrackingData> keepTracking;
    
    for (auto& tracking : s_activeSliders) {
        const Note& note = s_currentChart.notes[tracking.noteIndex];
        if (!note.sliderPath.IsValid()) continue;
        
        int sliderStartTime = note.time;
        int sliderEndTime = note.time + note.sliderDuration;
        
        // Check if slider has started
        if (currentTime < sliderStartTime) {
            keepTracking.push_back(tracking);
            continue;
        }
        
        // Update slider progress
        if (tracking.state == SliderState::START_JUDGED || tracking.state == SliderState::ACTIVE) {
            float elapsedTime = (float)(currentTime - sliderStartTime);
            float totalDuration = (float)note.sliderDuration;
            
            if (totalDuration > 0.0f) {
                tracking.currentProgress = (elapsedTime / totalDuration) * (float)note.sliderRepeatCount;
            }
            
            // Check if slider has completed
            if (currentTime >= sliderEndTime) {
                // Slider completed - judge end
                if (tracking.trackingActive) {
                    // Successfully completed
                    tracking.state = SliderState::COMPLETED;
                    s_noteJudged[tracking.noteIndex] = true;
                    
                    // Apply end judgement (same as start, or could be different)
                    // For now, use the same judgement as start
                    Judgement endJ = Judgement::HIT300;  // Default to perfect if tracked well
                    if (!tracking.trackingActive) {
                        endJ = Judgement::MISS;
                    }
                    
                    // Apply end judgement (additional score for completing slider)
                    ApplyJudgement(endJ, note);
                    
                    std::cout << "[Slider] Completed: " << tracking.noteIndex << " at " << currentTime << "ms" << std::endl;
                } else {
                    // Failed to track
                    tracking.state = SliderState::MISSED;
                    s_noteJudged[tracking.noteIndex] = true;
                    ApplyJudgement(Judgement::MISS, note);
                    
                    std::cout << "[Slider] Failed: " << tracking.noteIndex << " - tracking lost" << std::endl;
                }
                // Remove from active tracking
                continue;
            }
            
            // Check if tracking is lost for too long
            int timeSinceLastTracked = currentTime - tracking.lastTrackedTime;
            if (tracking.trackingActive && timeSinceLastTracked > 200) {  // 200ms grace period
                // Lost tracking - might fail
                tracking.trackingActive = false;
            }
            
            keepTracking.push_back(tracking);
        } else if (tracking.state == SliderState::COMPLETED || tracking.state == SliderState::MISSED) {
            // Already completed/failed - remove
            continue;
        } else {
            keepTracking.push_back(tracking);
        }
    }
    
    s_activeSliders.swap(keepTracking);
}

void GameplayManager::HandleMouseMove(int chartX, int chartY) {
    if (!s_chartLoaded || !s_chartPlaying) return;
    
    // Update slider tracking for continuous mouse movement
    UpdateSliderTracking(chartX, chartY);
    
    // Update spinner rotation for continuous mouse movement
    UpdateSpinnerRotation(chartX, chartY);
}

void GameplayManager::UpdateSpinnerRotation(int chartX, int chartY) {
    if (!s_chartLoaded || !s_chartPlaying) return;
    
    constexpr float PI = 3.1415926535f;
    
    // Update all active spinners
    for (auto& tracking : s_activeSpinners) {
        if (tracking.state != SpinnerState::ACTIVE) continue;
        
        const Note& note = s_currentChart.notes[tracking.noteIndex];
        
        // Calculate angle from spinner center to mouse position
        float dx = (float)chartX - note.x;
        float dy = (float)chartY - note.y;
        float currentAngle = std::atan2(dy, dx);  // Returns [-PI, PI]
        
        if (!tracking.hasPreviousAngle) {
            // First frame - just store the angle
            tracking.previousAngle = currentAngle;
            tracking.hasPreviousAngle = true;
            tracking.lastUpdateTime = s_currentChartTime;
            continue;
        }
        
        // Calculate delta angle
        float delta = currentAngle - tracking.previousAngle;
        
        // Handle wrap-around (e.g., +PI to -PI transition)
        if (delta > PI) {
            delta -= 2.0f * PI;  // Clockwise wrap
        } else if (delta < -PI) {
            delta += 2.0f * PI;  // Counter-clockwise wrap
        }
        
        // Accumulate rotation (use absolute value to count both directions)
        tracking.cumulativeRotation += std::abs(delta);
        
        // Check for full rotations (2π = 6.28 radians)
        float rotations = tracking.cumulativeRotation / (2.0f * PI);
        int newRotations = (int)rotations;
        if (newRotations > tracking.rotationsCompleted) {
            tracking.rotationsCompleted = newRotations;
            // Could play a sound or visual effect here for each rotation
        }
        
        // Calculate RPM (rotations per minute)
        int timeDelta = s_currentChartTime - tracking.lastUpdateTime;
        if (timeDelta > 0) {
            float rotationDelta = std::abs(delta);
            float rotationsPerSecond = rotationDelta / (2.0f * PI) * (1000.0f / (float)timeDelta);
            tracking.rpm = rotationsPerSecond * 60.0f;  // Convert to RPM
        }
        
        tracking.previousAngle = currentAngle;
        tracking.lastUpdateTime = s_currentChartTime;
    }
}

void GameplayManager::UpdateSpinners(int currentTime) {
    if (!s_chartLoaded) return;
    
    // Check for spinners that should start
    for (size_t i = 0; i < s_currentChart.notes.size(); ++i) {
        if (s_noteJudged[i]) continue;
        
        const Note& note = s_currentChart.notes[i];
        if (note.type != NoteType::SPINNER) continue;
        
        // Check if spinner should start (within timing window)
        int timeUntilStart = note.time - currentTime;
        int spinnerEndTime = note.time + note.spinnerDuration;
        
        // Start spinner when time is reached (with small window)
        if (timeUntilStart <= 50 && timeUntilStart >= -100) {
            // Check if already tracking
            bool isTracking = false;
            for (const auto& tracking : s_activeSpinners) {
                if (tracking.noteIndex == i) {
                    isTracking = true;
                    break;
                }
            }
            
            if (!isTracking) {
                // Start tracking this spinner
                SpinnerTrackingData tracking;
                tracking.noteIndex = i;
                tracking.state = SpinnerState::ACTIVE;
                tracking.startTime = currentTime;
                tracking.cumulativeRotation = 0.0f;
                tracking.previousAngle = 0.0f;
                tracking.hasPreviousAngle = false;
                tracking.rotationsCompleted = 0;
                tracking.rpm = 0.0f;
                tracking.lastUpdateTime = currentTime;
                
                s_activeSpinners.push_back(tracking);
                std::cout << "[Spinner] Started: " << i << " at " << currentTime << "ms" << std::endl;
            }
        }
    }
    
    // Update active spinners
    std::vector<SpinnerTrackingData> keepTracking;
    
    for (auto& tracking : s_activeSpinners) {
        const Note& note = s_currentChart.notes[tracking.noteIndex];
        int spinnerEndTime = note.time + note.spinnerDuration;
        
        if (tracking.state == SpinnerState::ACTIVE) {
            // Check if spinner has completed (required rotation achieved)
            float requiredRotation = note.spinnerRequiredRotation;
            if (requiredRotation <= 0.0f) requiredRotation = 6.28f;  // Default: 2π
            
            if (tracking.cumulativeRotation >= requiredRotation) {
                // Spinner completed successfully
                tracking.state = SpinnerState::COMPLETED;
                s_noteJudged[tracking.noteIndex] = true;
                
                // Apply judgement (bonus based on rotations completed)
                Judgement j = Judgement::HIT300;  // Default to perfect
                if (tracking.rotationsCompleted < 1) {
                    j = Judgement::HIT100;
                } else if (tracking.rotationsCompleted < 2) {
                    j = Judgement::HIT50;
                }
                
                ApplyJudgement(j, note);
                
                std::cout << "[Spinner] Completed: " << tracking.noteIndex 
                          << " rotations: " << tracking.rotationsCompleted 
                          << " RPM: " << tracking.rpm << std::endl;
                continue;  // Remove from active tracking
            }
            
            // Check if spinner time has expired
            if (currentTime >= spinnerEndTime) {
                // Time expired without completion
                tracking.state = SpinnerState::MISSED;
                s_noteJudged[tracking.noteIndex] = true;
                ApplyJudgement(Judgement::MISS, note);
                
                std::cout << "[Spinner] Missed: " << tracking.noteIndex << " - time expired" << std::endl;
                continue;  // Remove from active tracking
            }
            
            keepTracking.push_back(tracking);
        } else if (tracking.state == SpinnerState::COMPLETED || tracking.state == SpinnerState::MISSED) {
            // Already completed/failed - remove
            continue;
        } else {
            keepTracking.push_back(tracking);
        }
    }
    
    s_activeSpinners.swap(keepTracking);
}

