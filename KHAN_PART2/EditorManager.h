#pragma once

#include "EditorState.h"
#include "../core/GameState.h"
#include "../graphics/ChartArea.h"
#include <functional>

class EditorManager {
public:
    static void Initialize();
    static void Shutdown();
    
    // Editor lifecycle
    static void EnterEditor();
    static void ExitEditor();
    static bool IsEditorActive();
    
    // Update and render
    static void Update(float deltaTime);
    static void Render(int width, int height);
    
    // Input handling
    static void OnMouseClick(int screenX, int screenY, bool leftButton);
    static void OnMouseMove(int screenX, int screenY);
    static void OnMouseRelease(int screenX, int screenY, bool leftButton);
    static void OnKeyPress(int keyCode);
    static void OnKeyPressWithModifiers(int keyCode, bool ctrl, bool shift);
    
    // Chart operations
    static void NewChart();
    static void LoadChart(const std::string& filePath);
    static void SaveChart(const std::string& filePath);
    
    // Undo/Redo
    static void Undo();
    static void Redo();
    
    // Tool selection
    static void SetTool(EditorTool tool);
    static EditorTool GetCurrentTool();
    
    // Mode selection
    static void SetMode(EditorMode mode);
    static EditorMode GetCurrentMode();
    
    // Playback
    static void PlayPause();
    static void Stop();
    static void SeekTo(int timeMs);
    
    // Grid and snapping
    static void ToggleGrid();
    static void ToggleSnapToGrid();
    static void ToggleSnapToBeat();
    static void SetBeatSnapDivisor(int divisor);
    
    // Getters
    static EditorState& GetState() { return EditorState::GetInstance(); }
    
private:
    static bool s_editorActive;
    static void RenderUI(int width, int height);
    static void RenderPlayfield(int width, int height);
    static void RenderTimeline(int width, int height);
    static void RenderToolbar(int width, int height);
    static void RenderGrid(const ChartArea& chartArea, int gridSize);
    static void RenderNotes(const ChartArea& chartArea, EditorState& state);
    
    // Note placement
    static void PlaceNoteAt(int chartX, int chartY);
    static void HandleNotePlacement(int screenX, int screenY);
    
    // Selection and dragging
    static void HandleNoteSelection(int screenX, int screenY, bool addToSelection);
    static size_t s_draggingNoteIndex;
    static bool s_isDragging;
    static int s_dragStartX, s_dragStartY;
    
    // Slider placement
    static bool s_isPlacingSlider;
    static int s_sliderStartX, s_sliderStartY;
    static int s_sliderStartTime;
    static std::vector<std::pair<int, int>> s_sliderPoints;
    static void PlaceSliderAt(int chartX, int chartY);
    static void FinishSliderPlacement();
    static void CancelSliderPlacement();
    static void RenderSliderPreview(const ChartArea& chartArea);
    
    // Spinner placement
    static bool s_isPlacingSpinner;
    static int s_spinnerX, s_spinnerY;
    static int s_spinnerStartTime;
    static void PlaceSpinnerAt(int chartX, int chartY);
    static void FinishSpinnerPlacement();
    static void CancelSpinnerPlacement();
    static void RenderSpinnerPreview(const ChartArea& chartArea);
    
    // Hold placement
    static bool s_isPlacingHold;
    static int s_holdX, s_holdY;
    static int s_holdStartTime;
    static void PlaceHoldAt(int chartX, int chartY);
    static void FinishHoldPlacement();
    static void CancelHoldPlacement();
    static void RenderHoldPreview(const ChartArea& chartArea);
    
    // Timeline interaction
    static bool s_timelineDragging;
    static float s_timelineStartX, s_timelineStartY, s_timelineWidth, s_timelineHeight;
    static void HandleTimelineClick(int screenX, int screenY);
};

