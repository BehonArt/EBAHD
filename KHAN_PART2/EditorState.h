#pragma once

#include "../gameplay/Chart.h"
#include <vector>
#include <memory>

// Forward declarations
class Command;
class CommandManager;

enum class EditorTool {
    SELECT,
    CIRCLE,
    SLIDER,
    SPINNER,
    HOLD
};

enum class EditorMode {
    COMPOSE,  // Note placement and editing
    DESIGN,   // Visual design (backgrounds, storyboard)
    TIMING,   // Timing points, BPM changes
    SONG_SETUP  // Metadata, audio file
};

struct EditorNote {
    int time;           // Time in milliseconds
    int x, y;          // Position in chart coordinates
    NoteType type;      // Circle, slider, spinner, hold
    HitSound hitSound;  // Hit sound type
    
    // Slider properties
    std::string sliderType;
    int sliderDuration;
    int sliderRepeatCount;
    float sliderVelocity;
    std::vector<std::pair<int, int>> sliderPoints;
    
    // Spinner properties
    int spinnerDuration;
    float spinnerRequiredRotation;
    
    // Hold properties
    int holdDuration;
    
    // Editor-specific
    int comboNumber;   // Combo number (1, 2, 3...)
    int comboColor;    // Combo color index
    
    EditorNote() : time(0), x(320), y(240), type(NoteType::CIRCLE),
                   hitSound(HitSound::NORMAL), sliderDuration(0),
                   sliderRepeatCount(1), sliderVelocity(1.0f),
                   spinnerDuration(0), spinnerRequiredRotation(6.28f),
                   holdDuration(0), comboNumber(1), comboColor(0) {}
};

class EditorState {
public:
    static EditorState& GetInstance();
    
    // Editor state
    EditorMode currentMode = EditorMode::COMPOSE;
    EditorTool currentTool = EditorTool::SELECT;
    
    // Grid and snapping
    bool showGrid = true;
    int gridSize = 32;  // Grid cell size in chart pixels
    bool snapToGrid = true;
    bool snapToBeat = true;
    int beatSnapDivisor = 4;  // 1/1, 1/2, 1/3, 1/4, 1/6, 1/8, etc.
    
    // Playback
    bool isPlaying = false;
    int currentTime = 0;  // Current playback time in ms
    float playbackRate = 1.0f;  // 0.25x, 0.5x, 0.75x, 1.0x
    
    // Chart data
    Chart chart;
    std::vector<EditorNote> notes;  // Editor notes (may be unsaved)
    
    // Selection
    std::vector<size_t> selectedNoteIndices;
    
    // Combo tracking
    int nextComboNumber = 1;
    int currentComboColor = 0;
    
    // View settings
    float zoom = 1.0f;
    int panX = 0;
    int panY = 0;
    
    // Timeline
    int timelineStartTime = 0;
    int timelineEndTime = 60000;  // 1 minute default
    
    // Methods
    void NewChart();
    void LoadChart(const Chart& chart);
    Chart GetChart() const;
    
    void AddNote(const EditorNote& note);  // Direct method (for internal use)
    void DeleteNote(size_t index);  // Direct method (for internal use)
    void DeleteSelectedNotes();  // Direct method (for internal use)
    
    // Command-based methods (use these from UI)
    void AddNoteCommand(const EditorNote& note);
    void DeleteNoteCommand(size_t index);
    void DeleteSelectedNotesCommand();
    void MoveNoteCommand(size_t index, int newX, int newY);
    void ModifyNoteCommand(size_t index, const EditorNote& newNote);
    void SelectNote(size_t index, bool addToSelection = false);
    void ClearSelection();
    
    int SnapToBeat(int timeMs) const;
    int SnapToGrid(int coord) const;
    
    void SetCurrentTime(int timeMs);
    void TogglePlayback();
    void StopPlayback();
    
    EditorNote* GetNoteAt(int chartX, int chartY, int timeWindowMs = 100);
    EditorNote* GetNoteAtPosition(int chartX, int chartY);  // For editor selection - ignores time
    
private:
    EditorState() = default;
    ~EditorState() = default;
    EditorState(const EditorState&) = delete;
    EditorState& operator=(const EditorState&) = delete;
};



