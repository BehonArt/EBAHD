#include "EditorManager.h"
#include "EditorState.h"
#include "CommandManager.h"
#include "Command.h"
#include "../graphics/Renderer.h"
#include "../graphics/ChartArea.h"
#include "../graphics/opengl/SpriteRenderer.h"
#include "../graphics/opengl/TextRenderer.h"
#include "../gameplay/ChartLoader.h"
#include "../core/Window.h"
#include "../core/Constants.h"
#include "../input/InputManager.h"
#include "../audio/AudioSystem.h"
#include <iostream>
#include <sstream>
#include <iomanip>
#include <algorithm>
#include <cmath>
#include <windows.h>  // For Sleep()

bool EditorManager::s_editorActive = false;
size_t EditorManager::s_draggingNoteIndex = SIZE_MAX;
bool EditorManager::s_isDragging = false;
int EditorManager::s_dragStartX = 0;
int EditorManager::s_dragStartY = 0;
bool EditorManager::s_isPlacingSlider = false;
int EditorManager::s_sliderStartX = 0;
int EditorManager::s_sliderStartY = 0;
int EditorManager::s_sliderStartTime = 0;
std::vector<std::pair<int, int>> EditorManager::s_sliderPoints;
bool EditorManager::s_isPlacingSpinner = false;
int EditorManager::s_spinnerX = 0;
int EditorManager::s_spinnerY = 0;
int EditorManager::s_spinnerStartTime = 0;
bool EditorManager::s_isPlacingHold = false;
int EditorManager::s_holdX = 0;
int EditorManager::s_holdY = 0;
int EditorManager::s_holdStartTime = 0;
bool EditorManager::s_timelineDragging = false;
float EditorManager::s_timelineStartX = 0;
float EditorManager::s_timelineStartY = 0;
float EditorManager::s_timelineWidth = 0;
float EditorManager::s_timelineHeight = 0;

void EditorManager::Initialize() {
    std::cout << "EditorManager initialized" << std::endl;
}

void EditorManager::Shutdown() {
    std::cout << "EditorManager shutdown" << std::endl;
}

void EditorManager::EnterEditor() {
    s_editorActive = true;
    auto& state = EditorState::GetInstance();
    
    // Initialize editor state if needed
    if (state.notes.empty()) {
        // Auto-load Walkie Talkie Man if available, otherwise create new chart
        std::string defaultChart = "assets/charts/eba_walkie_talkie_man_remastered.json";
        LoadChart(defaultChart);
        
        // Check if chart loaded successfully (has notes)
        if (state.notes.empty()) {
            // Chart file not found or empty, create new chart instead
            state.NewChart();
            std::cout << "[Editor] Chart file not found, created new empty chart" << std::endl;
        } else {
            std::cout << "[Editor] Auto-loaded Walkie Talkie Man (" << state.notes.size() << " notes)" << std::endl;
        }
    }
    
    std::cout << "Entered editor mode" << std::endl;
}

void EditorManager::ExitEditor() {
    s_editorActive = false;
    s_isDragging = false;
    s_draggingNoteIndex = SIZE_MAX;
    CancelSliderPlacement();
    CancelSpinnerPlacement();
    CancelHoldPlacement();
    std::cout << "Exited editor mode" << std::endl;
}

bool EditorManager::IsEditorActive() {
    return s_editorActive;
}

void EditorManager::Update(float deltaTime) {
    if (!s_editorActive) return;
    
    auto& state = EditorState::GetInstance();
    
    // Update playback time if playing
    if (state.isPlaying) {
        float timeDelta = deltaTime * 1000.0f * state.playbackRate;  // Convert to ms
        state.SetCurrentTime(state.currentTime + static_cast<int>(timeDelta));
        
        // Stop at end of timeline
        if (state.currentTime > state.timelineEndTime) {
            state.StopPlayback();
        }
    }
}

void EditorManager::Render(int width, int height) {
    if (!s_editorActive) return;
    
    RenderPlayfield(width, height);
    RenderUI(width, height);
    RenderTimeline(width, height);
    RenderToolbar(width, height);
}

// C-style functions for external access (must be in global namespace)
void EditorManager_Render(int width, int height) {
    EditorManager::Render(width, height);
}

void EditorManager_Enter() {
    EditorManager::EnterEditor();
}

void EditorManager_Exit() {
    EditorManager::ExitEditor();
}

void EditorManager_OnKeyPress(int keyCode) {
    EditorManager::OnKeyPress(keyCode);
}

void EditorManager_OnMouseClick(int x, int y, bool leftButton) {
    EditorManager::OnMouseClick(x, y, leftButton);
}

void EditorManager_OnMouseMove(int x, int y) {
    EditorManager::OnMouseMove(x, y);
}

void EditorManager_OnMouseRelease(int x, int y, bool leftButton) {
    EditorManager::OnMouseRelease(x, y, leftButton);
}

void EditorManager_OnKeyPressWithModifiers(int keyCode, bool ctrl, bool shift) {
    EditorManager::OnKeyPressWithModifiers(keyCode, ctrl, shift);
}

void EditorManager_Undo() {
    EditorManager::Undo();
}

void EditorManager_Redo() {
    EditorManager::Redo();
}

void EditorManager::Undo() {
    if (!s_editorActive) return;
    auto& state = EditorState::GetInstance();
    auto& cmdMgr = CommandManager::GetInstance();
    if (cmdMgr.CanUndo()) {
        cmdMgr.Undo(state);
        std::cout << "[Editor] Undo: " << cmdMgr.GetRedoDescription() << std::endl;
    }
}

void EditorManager::Redo() {
    if (!s_editorActive) return;
    auto& state = EditorState::GetInstance();
    auto& cmdMgr = CommandManager::GetInstance();
    if (cmdMgr.CanRedo()) {
        cmdMgr.Redo(state);
        std::cout << "[Editor] Redo: " << cmdMgr.GetUndoDescription() << std::endl;
    }
}

void EditorManager::RenderGrid(const ChartArea& chartArea, int gridSize) {
    // Draw grid lines
    float scale = chartArea.scale;
    
    // Vertical lines
    for (int x = 0; x <= CHART_WIDTH; x += gridSize) {
        int screenX = chartArea.x + static_cast<int>(x * scale);
        SpriteRenderer::DrawQuad((float)screenX, (float)chartArea.y, 1.0f, 
                                (float)chartArea.height, 0.3f, 0.3f, 0.3f, 0.5f);
    }
    
    // Horizontal lines
    for (int y = 0; y <= CHART_HEIGHT; y += gridSize) {
        int screenY = chartArea.y + static_cast<int>(y * scale);
        SpriteRenderer::DrawQuad((float)chartArea.x, (float)screenY, 
                                (float)chartArea.width, 1.0f, 0.3f, 0.3f, 0.3f, 0.5f);
    }
}

void EditorManager::RenderNotes(const ChartArea& chartArea, EditorState& state) {
    // Only render notes within a time window (like osu! editor)
    // Show notes from 2 seconds before current time to 5 seconds after
    const int previewWindowBefore = 2000;  // 2 seconds before
    const int previewWindowAfter = 5000;    // 5 seconds after
    int minTime = state.currentTime - previewWindowBefore;
    int maxTime = state.currentTime + previewWindowAfter;
    
    for (size_t i = 0; i < state.notes.size(); ++i) {
        const auto& note = state.notes[i];
        
        // Calculate note end time for sliders/holds/spinners
        int noteEndTime = note.time;
        if (note.type == NoteType::SLIDER && note.sliderDuration > 0) {
            noteEndTime += note.sliderDuration;
        } else if (note.type == NoteType::SPINNER && note.spinnerDuration > 0) {
            noteEndTime += note.spinnerDuration;
        } else if (note.type == NoteType::HOLD && note.holdDuration > 0) {
            noteEndTime += note.holdDuration;
        }
        
        // Skip notes that are completely outside the visible time window
        if (noteEndTime < minTime || note.time > maxTime) {
            continue;
        }
        
        // Calculate fade alpha based on distance from current time
        float alpha = 1.0f;
        if (note.time < state.currentTime) {
            // Note is in the past - fade out
            int timePast = state.currentTime - note.time;
            if (timePast > 1000) {
                alpha = std::max(0.0f, 1.0f - (timePast - 1000) / 1000.0f);
            }
        } else {
            // Note is in the future - fade in
            int timeUntil = note.time - state.currentTime;
            if (timeUntil < previewWindowBefore) {
                alpha = std::min(1.0f, (previewWindowBefore - timeUntil) / 1000.0f);
            }
        }
        
        if (alpha <= 0.0f) continue;  // Don't render if fully faded
        
        // Convert chart to screen coordinates
        int screenX, screenY;
        chartArea.ChartToScreen(note.x, note.y, screenX, screenY);
        
        float radius = NOTE_RADIUS_CHART * chartArea.scale;
        
        // Check if selected
        bool isSelected = std::find(state.selectedNoteIndices.begin(), 
                                    state.selectedNoteIndices.end(), i) != state.selectedNoteIndices.end();
        
        // Draw note circle
        float r, g, b;
        if (isSelected) {
            r = 1.0f; g = 0.8f; b = 0.0f;  // Yellow for selected
        } else {
            // Use combo color
            int colorIdx = note.comboColor % 4;
            switch (colorIdx) {
                case 0: r = 1.0f; g = 0.3f; b = 0.3f; break;  // Red
                case 1: r = 0.3f; g = 1.0f; b = 0.3f; break;  // Green
                case 2: r = 0.3f; g = 0.3f; b = 1.0f; break;  // Blue
                default: r = 1.0f; g = 0.8f; b = 0.3f; break; // Orange
            }
        }
        
        // Apply fade alpha to colors
        float finalAlpha = alpha;
        
        // Handle spinner notes
        if (note.type == NoteType::SPINNER) {
            // Draw spinner circle (larger than regular notes)
            float spinnerRadius = 80.0f * chartArea.scale;
            if (spinnerRadius < 40.0f) spinnerRadius = 40.0f;
            
            // Outer circle
            SpriteRenderer::DrawCircleOutline((float)screenX, (float)screenY, spinnerRadius, 
                                              2.0f, r, g, b, 0.8f * finalAlpha);
            
            // Center circle (same as regular note)
            SpriteRenderer::DrawCircle((float)screenX, (float)screenY, radius, r, g, b, finalAlpha);
            
            // Draw duration text if available
            if (TextRenderer::IsInitialized() && note.spinnerDuration > 0) {
                std::stringstream ss;
                ss << std::fixed << std::setprecision(1);
                ss << (note.spinnerDuration / 1000.0f) << "s";
                std::string durationStr = ss.str();
                TextRenderer::RenderText((float)screenX - 15, (float)screenY + spinnerRadius + 8, 
                                        durationStr, 1.0f, 1.0f, 1.0f, 0.9f);
            }
        }
        
        // Handle hold notes
        if (note.type == NoteType::HOLD && note.holdDuration > 0) {
            // Draw start circle
            SpriteRenderer::DrawCircle((float)screenX, (float)screenY, radius, r, g, b, finalAlpha);
            
            // Draw hold bar (vertical bar showing duration)
            float barWidth = radius * 0.3f;
            if (barWidth < 3.0f) barWidth = 3.0f;
            
            // Calculate bar height based on duration
            float barHeight = (note.holdDuration / 1000.0f) * 100.0f * chartArea.scale;
            if (barHeight < 10.0f) barHeight = 10.0f;
            if (barHeight > 200.0f) barHeight = 200.0f;
            
            // Draw hold bar (vertical rectangle extending downward)
            float barX = screenX - barWidth * 0.5f;
            float barY = screenY + radius;
            SpriteRenderer::DrawQuad(barX, barY, barWidth, barHeight, r, g, b, 0.7f * finalAlpha);
            
            // Draw end indicator (small circle at end of bar)
            float endY = barY + barHeight;
            float endRadius = radius * 0.4f;
            SpriteRenderer::DrawCircle((float)screenX, endY, endRadius, r, g, b, 0.8f * finalAlpha);
            SpriteRenderer::DrawCircleOutline((float)screenX, endY, endRadius, 1.5f, 1.0f, 1.0f, 1.0f, finalAlpha);
            
            // Draw duration text if available
            if (TextRenderer::IsInitialized()) {
                std::stringstream ss;
                ss << std::fixed << std::setprecision(1);
                ss << (note.holdDuration / 1000.0f) << "s";
                std::string durationStr = ss.str();
                TextRenderer::RenderText((float)screenX - 15, (float)screenY - radius - 12, 
                                        durationStr, 1.0f, 1.0f, 1.0f, 0.9f);
            }
        }
        
        // Handle slider notes
        if (note.type == NoteType::SLIDER && !note.sliderPoints.empty()) {
            // Draw slider path
            int prevScreenX = screenX;
            int prevScreenY = screenY;
            
            float sliderWidth = 4.0f * chartArea.scale;
            if (sliderWidth < 2.0f) sliderWidth = 2.0f;
            
            for (const auto& point : note.sliderPoints) {
                int pointScreenX, pointScreenY;
                chartArea.ChartToScreen(point.first, point.second, pointScreenX, pointScreenY);
                
                // Draw line segment
                float dx = (float)(pointScreenX - prevScreenX);
                float dy = (float)(pointScreenY - prevScreenY);
                float length = std::sqrt(dx * dx + dy * dy);
                
                if (length > 0.1f) {
                    // Draw line as series of circles (simple approximation)
                    int segments = (int)(length / (sliderWidth * 0.5f)) + 1;
                    for (int s = 0; s <= segments; ++s) {
                        float t = (float)s / (float)segments;
                        float px = prevScreenX + dx * t;
                        float py = prevScreenY + dy * t;
                        SpriteRenderer::DrawCircle(px, py, sliderWidth * 0.5f, 0.5f, 0.8f, 1.0f, 0.8f);
                    }
                }
                
                // Draw control point
                float pointRadius = radius * 0.4f;
                SpriteRenderer::DrawCircle((float)pointScreenX, (float)pointScreenY, pointRadius, 0.8f, 0.5f, 1.0f, 1.0f);
                
                prevScreenX = pointScreenX;
                prevScreenY = pointScreenY;
            }
            
            // Draw end point
            int endScreenX = prevScreenX;
            int endScreenY = prevScreenY;
            SpriteRenderer::DrawCircle((float)endScreenX, (float)endScreenY, radius * 0.6f, r, g, b, 0.7f * finalAlpha);
        }
        
        SpriteRenderer::DrawCircle((float)screenX, (float)screenY, radius, r, g, b, finalAlpha);
        
        // Draw outline
        float outlineWidth = isSelected ? 3.0f : 2.0f;
        SpriteRenderer::DrawCircleOutline((float)screenX, (float)screenY, radius, 
                                          outlineWidth, 1.0f, 1.0f, 1.0f, finalAlpha);
        
        // Draw combo number
        if (TextRenderer::IsInitialized() && note.comboNumber > 0) {
            std::string numStr = std::to_string(note.comboNumber);
            TextRenderer::RenderText((float)screenX - 8, (float)screenY - 12, numStr, 1.0f, 1.0f, 1.0f, 1.0f);
        }
    }
}

void EditorManager::RenderPlayfield(int width, int height) {
    auto& state = EditorState::GetInstance();
    
    // Calculate chart area
    ChartArea chartArea;
    chartArea.CalculatePosition(width, height);
    Renderer::SetChartArea(chartArea);
    
    // Render background (dark gray for editor)
    SpriteRenderer::DrawQuad(0, 0, (float)width, (float)height, 0.1f, 0.1f, 0.1f, 1.0f);
    
    // Render chart area background
    SpriteRenderer::DrawQuad((float)chartArea.x, (float)chartArea.y, 
                            (float)chartArea.width, (float)chartArea.height,
                            0.2f, 0.2f, 0.2f, 1.0f);
    
    // Render grid if enabled
    if (state.showGrid) {
        RenderGrid(chartArea, state.gridSize);
    }
    
    // Render notes
    RenderNotes(chartArea, state);
    
    // Render slider preview if placing
    if (s_isPlacingSlider) {
        RenderSliderPreview(chartArea);
    }
    
    // Render spinner preview if placing
    if (s_isPlacingSpinner) {
        RenderSpinnerPreview(chartArea);
    }
    
    // Render hold preview if placing
    if (s_isPlacingHold) {
        RenderHoldPreview(chartArea);
    }
}

void EditorManager::RenderUI(int width, int height) {
    auto& state = EditorState::GetInstance();
    
    // Top menu bar
    float menuHeight = 30.0f;
    SpriteRenderer::DrawQuad(0, 0, (float)width, menuHeight, 0.2f, 0.2f, 0.3f, 1.0f);
    
    // Mode tabs
    const char* modes[] = { "Compose", "Design", "Timing", "Song Setup" };
    float tabWidth = 120.0f;
    for (int i = 0; i < 4; ++i) {
        float x = i * tabWidth;
        bool isActive = (static_cast<int>(state.currentMode) == i);
        float r = isActive ? 0.3f : 0.15f;
        float g = isActive ? 0.3f : 0.15f;
        float b = isActive ? 0.5f : 0.25f;
        SpriteRenderer::DrawQuad(x, 0, tabWidth, menuHeight, r, g, b, 1.0f);
        
        if (TextRenderer::IsInitialized()) {
            TextRenderer::RenderText(x + 10, 5, modes[i], 1.0f, 1.0f, 1.0f, 1.0f);
        }
    }
    
    // Beat snap divisor
    if (TextRenderer::IsInitialized()) {
        std::stringstream ss;
        ss << "Beat Snap: 1/" << state.beatSnapDivisor;
        TextRenderer::RenderText((float)width - 200, 5, ss.str(), 1.0f, 1.0f, 1.0f, 1.0f);
    }
}

void EditorManager::RenderTimeline(int width, int height) {
    auto& state = EditorState::GetInstance();
    
    // Timeline bar at bottom
    float timelineHeight = 80.0f;
    float timelineY = (float)height - timelineHeight;
    
    SpriteRenderer::DrawQuad(0, timelineY, (float)width, timelineHeight, 0.15f, 0.15f, 0.2f, 1.0f);
    
    // Timeline scale
    float timelineWidth = (float)width - 200.0f;  // Leave room for controls
    float startX = 100.0f;
    
    // Draw timeline line (clickable area)
    SpriteRenderer::DrawQuad(startX, timelineY + 40, timelineWidth, 2.0f, 0.5f, 0.5f, 0.5f, 1.0f);
    
    // Store timeline bounds for mouse interaction
    s_timelineStartX = startX;
    s_timelineStartY = timelineY + 20;
    s_timelineWidth = timelineWidth;
    s_timelineHeight = 40.0f;
    
    // Current time indicator
    float timeRange = (float)(state.timelineEndTime - state.timelineStartTime);
    if (timeRange > 0) {
        float progress = (float)(state.currentTime - state.timelineStartTime) / timeRange;
        float indicatorX = startX + progress * timelineWidth;
        SpriteRenderer::DrawQuad(indicatorX - 2, timelineY + 20, 4.0f, 40.0f, 1.0f, 0.3f, 0.3f, 1.0f);
    }
    
    // Time display
    if (TextRenderer::IsInitialized()) {
        int minutes = state.currentTime / 60000;
        int seconds = (state.currentTime % 60000) / 1000;
        int ms = (state.currentTime % 1000) / 10;
        std::stringstream ss;
        ss << std::setfill('0') << std::setw(2) << minutes << ":"
           << std::setw(2) << seconds << ":" << std::setw(2) << ms;
        TextRenderer::RenderText(startX, timelineY + 50, ss.str(), 1.0f, 1.0f, 1.0f, 1.0f);
    }
    
    // Playback controls
    float controlX = (float)width - 180.0f;
    float controlY = timelineY + 20.0f;
    const char* playText = state.isPlaying ? "Pause" : "Play";
    if (TextRenderer::IsInitialized()) {
        TextRenderer::RenderText(controlX, controlY, playText, 1.0f, 1.0f, 1.0f, 1.0f);
    }
}

void EditorManager::RenderToolbar(int width, int height) {
    auto& state = EditorState::GetInstance();
    
    // Left sidebar
    float sidebarWidth = 150.0f;
    SpriteRenderer::DrawQuad(0, 30, sidebarWidth, (float)height - 30 - 80, 0.15f, 0.15f, 0.2f, 1.0f);
    
    // Tool buttons
    const char* tools[] = { "Select (1)", "Circle (2)", "Slider (3)", "Spinner (4)", "Hold (5)" };
    float toolY = 40.0f;
    for (int i = 0; i < 5; ++i) {
        bool isActive = (static_cast<int>(state.currentTool) == i);
        float r = isActive ? 0.4f : 0.2f;
        float g = isActive ? 0.4f : 0.2f;
        float b = isActive ? 0.6f : 0.3f;
        SpriteRenderer::DrawQuad(5, toolY, sidebarWidth - 10, 25.0f, r, g, b, 1.0f);
        
        if (TextRenderer::IsInitialized()) {
            TextRenderer::RenderText(10, toolY + 5, tools[i], 1.0f, 1.0f, 1.0f, 1.0f);
        } else {
            // Debug: Log when text renderer is not initialized
            static bool logged = false;
            if (!logged) {
                std::cout << "[Editor] WARNING: TextRenderer not initialized, text will not render!" << std::endl;
                logged = true;
            }
        }
        toolY += 30.0f;
    }
    
    // Settings
    toolY += 20.0f;
    if (TextRenderer::IsInitialized()) {
        TextRenderer::RenderText(10, toolY, "Settings:", 0.8f, 0.8f, 0.8f, 1.0f);
        toolY += 25.0f;
        
        std::string gridText = state.showGrid ? "Grid: ON" : "Grid: OFF";
        TextRenderer::RenderText(10, toolY, gridText, 1.0f, 1.0f, 1.0f, 1.0f);
        toolY += 20.0f;
        
        std::string snapText = state.snapToGrid ? "Snap Grid: ON" : "Snap Grid: OFF";
        TextRenderer::RenderText(10, toolY, snapText, 1.0f, 1.0f, 1.0f, 1.0f);
        toolY += 20.0f;
        
        std::string beatText = state.snapToBeat ? "Snap Beat: ON" : "Snap Beat: OFF";
        TextRenderer::RenderText(10, toolY, beatText, 1.0f, 1.0f, 1.0f, 1.0f);
    }
}

void EditorManager::OnMouseClick(int screenX, int screenY, bool leftButton) {
    if (!s_editorActive) return;
    
    auto& state = EditorState::GetInstance();
    
    // Check if clicking on timeline
    if (leftButton && screenY >= s_timelineStartY && screenY <= s_timelineStartY + s_timelineHeight &&
        screenX >= s_timelineStartX && screenX <= s_timelineStartX + s_timelineWidth) {
        HandleTimelineClick(screenX, screenY);
        s_timelineDragging = true;
        return;
    }
    
    ChartArea chartArea = Renderer::GetChartArea();
    
    // Convert screen to chart coordinates
    int chartX, chartY;
    chartArea.ScreenToChart(screenX, screenY, chartX, chartY);
    
    if (leftButton) {
        if (state.currentTool == EditorTool::SELECT) {
            // Check if clicking on a note (use GetNoteAtPosition to ignore time filtering)
            EditorNote* note = state.GetNoteAtPosition(chartX, chartY);
            if (note) {
                // Find index and start dragging
                for (size_t i = 0; i < state.notes.size(); ++i) {
                    if (&state.notes[i] == note) {
                        s_draggingNoteIndex = i;
                        s_isDragging = true;
                        s_dragStartX = chartX;
                        s_dragStartY = chartY;
                        state.SelectNote(i, false);
                        break;
                    }
                }
            } else {
                HandleNoteSelection(screenX, screenY, false);
            }
        } else if (state.currentTool == EditorTool::CIRCLE) {
            PlaceNoteAt(chartX, chartY);
        } else if (state.currentTool == EditorTool::SLIDER) {
            if (!s_isPlacingSlider) {
                // Start new slider
                s_isPlacingSlider = true;
                s_sliderStartX = chartX;
                s_sliderStartY = chartY;
                s_sliderStartTime = state.currentTime;
                s_sliderPoints.clear();
                std::cout << "Started slider at (" << chartX << ", " << chartY << ")" << std::endl;
            } else {
                // Add control point
                s_sliderPoints.push_back(std::make_pair(chartX, chartY));
                std::cout << "Added slider point (" << chartX << ", " << chartY << ")" << std::endl;
            }
        } else if (state.currentTool == EditorTool::SPINNER) {
            if (!s_isPlacingSpinner) {
                // Start spinner placement
                s_isPlacingSpinner = true;
                s_spinnerX = chartX;
                s_spinnerY = chartY;
                s_spinnerStartTime = state.currentTime;
                std::cout << "Started spinner at (" << chartX << ", " << chartY << ")" << std::endl;
            } else {
                // Second click: finish spinner with duration based on timeline
                FinishSpinnerPlacement();
            }
        } else if (state.currentTool == EditorTool::HOLD) {
            if (!s_isPlacingHold) {
                // Start hold placement
                s_isPlacingHold = true;
                s_holdX = chartX;
                s_holdY = chartY;
                s_holdStartTime = state.currentTime;
                std::cout << "Started hold at (" << chartX << ", " << chartY << ")" << std::endl;
            } else {
                // Second click: finish hold with duration based on timeline
                FinishHoldPlacement();
            }
        }
    } else if (!leftButton) {
        // Right-click: finish placement if active
        if (s_isPlacingSlider && state.currentTool == EditorTool::SLIDER) {
            FinishSliderPlacement();
        } else if (s_isPlacingSpinner && state.currentTool == EditorTool::SPINNER) {
            FinishSpinnerPlacement();
        } else if (s_isPlacingHold && state.currentTool == EditorTool::HOLD) {
            FinishHoldPlacement();
        }
    }
}

void EditorManager::OnMouseMove(int screenX, int screenY) {
    if (!s_editorActive) return;
    
    auto& state = EditorState::GetInstance();
    
    // Handle timeline dragging
    if (s_timelineDragging) {
        if (screenX >= s_timelineStartX && screenX <= s_timelineStartX + s_timelineWidth) {
            HandleTimelineClick(screenX, screenY);
        }
        return;
    }
    
    // Handle note dragging
    if (s_isDragging && s_draggingNoteIndex < state.notes.size()) {
        ChartArea chartArea = Renderer::GetChartArea();
        int chartX, chartY;
        chartArea.ScreenToChart(screenX, screenY, chartX, chartY);
        
        // Snap coordinates
        if (state.snapToGrid) {
            chartX = state.SnapToGrid(chartX);
            chartY = state.SnapToGrid(chartY);
        }
        
        // Update note position
        state.notes[s_draggingNoteIndex].x = chartX;
        state.notes[s_draggingNoteIndex].y = chartY;
    }
}

void EditorManager::OnMouseRelease(int screenX, int screenY, bool leftButton) {
    if (!s_editorActive) return;
    
    if (leftButton) {
        if (s_isDragging) {
            s_isDragging = false;
            s_draggingNoteIndex = SIZE_MAX;
        }
        if (s_timelineDragging) {
            s_timelineDragging = false;
        }
    }
}

void EditorManager::OnKeyPress(int keyCode) {
    if (!s_editorActive) return;
    
    auto& state = EditorState::GetInstance();
    
    // Tool shortcuts
    switch (keyCode) {
        case '1': SetTool(EditorTool::SELECT); break;
        case '2': SetTool(EditorTool::CIRCLE); break;
        case '3': SetTool(EditorTool::SLIDER); break;
        case '4': SetTool(EditorTool::SPINNER); break;
        case '5': SetTool(EditorTool::HOLD); break;
        
        // Playback
        case VK_SPACE: 
            PlayPause(); 
            break;
        
        // Timeline navigation (1/4 beat)
        case VK_LEFT:
            {
                float beatDurationMs = 60000.0f / state.chart.metadata.bpm;
                float quarterBeat = beatDurationMs / 4.0f;
                int newTime = state.currentTime - static_cast<int>(quarterBeat);
                if (newTime < 0) newTime = 0;
                SeekTo(newTime);
            }
            break;
        case VK_RIGHT:
            {
                float beatDurationMs = 60000.0f / state.chart.metadata.bpm;
                float quarterBeat = beatDurationMs / 4.0f;
                int newTime = state.currentTime + static_cast<int>(quarterBeat);
                SeekTo(newTime);
            }
            break;
        
        // Delete
        case VK_DELETE:
        case VK_BACK:
            state.DeleteSelectedNotesCommand();  // Use command-based method
            break;
        
        // Enter: Finish placement
        case VK_RETURN:
            if (s_isPlacingSlider && state.currentTool == EditorTool::SLIDER) {
                FinishSliderPlacement();
            } else if (s_isPlacingSpinner && state.currentTool == EditorTool::SPINNER) {
                FinishSpinnerPlacement();
            } else if (s_isPlacingHold && state.currentTool == EditorTool::HOLD) {
                FinishHoldPlacement();
            }
            break;
        
        // Escape: Cancel placement
        case VK_ESCAPE:
            if (s_isPlacingSlider && state.currentTool == EditorTool::SLIDER) {
                CancelSliderPlacement();
            } else if (s_isPlacingSpinner && state.currentTool == EditorTool::SPINNER) {
                CancelSpinnerPlacement();
            } else if (s_isPlacingHold && state.currentTool == EditorTool::HOLD) {
                CancelHoldPlacement();
            }
            break;
    }
}

void EditorManager::OnKeyPressWithModifiers(int keyCode, bool ctrl, bool shift) {
    if (!s_editorActive) return;
    
    auto& state = EditorState::GetInstance();
    
    // Ctrl+S: Save
    if (ctrl && keyCode == 'S') {
        // Use current chart's audio file path as base, or default
        std::string defaultPath = "assets/charts/editor_chart.json";
        if (!state.chart.metadata.audioFile.empty()) {
            // Try to derive chart path from audio file
            std::string audioPath = state.chart.metadata.audioFile;
            size_t lastSlash = audioPath.find_last_of("\\/");
            if (lastSlash != std::string::npos) {
                defaultPath = audioPath.substr(0, lastSlash + 1) + "editor_chart.json";
            }
        }
        SaveChart(defaultPath);
        return;
    }
    
    // Ctrl+O: Load
    if (ctrl && keyCode == 'O') {
        // For now, load the default chart
        // TODO: Add file dialog
        std::string defaultPath = "assets/charts/eba_walkie_talkie_man_remastered.json";
        LoadChart(defaultPath);
        std::cout << "[Editor] Loaded chart (Ctrl+O pressed)" << std::endl;
        return;
    }
    
    // Ctrl+N: New chart
    if (ctrl && keyCode == 'N') {
        NewChart();
        std::cout << "[Editor] New chart created (Ctrl+N pressed)" << std::endl;
        return;
    }
    
    // Ctrl+Z: Undo (or Ctrl+Shift+Z: Redo)
    if (ctrl && keyCode == 'Z') {
        if (shift) {
            Redo();  // Ctrl+Shift+Z: Redo
        } else {
            Undo();  // Ctrl+Z: Undo
        }
        return;
    }
    
    // Ctrl+Y: Redo
    if (ctrl && keyCode == 'Y') {
        Redo();
        return;
    }
    
    // Fall back to regular key press
    OnKeyPress(keyCode);
}

void EditorManager::NewChart() {
    auto& state = EditorState::GetInstance();
    state.NewChart();
    std::cout << "Created new chart" << std::endl;
}

void EditorManager::LoadChart(const std::string& filePath) {
    Chart chart;
    if (ChartLoader::LoadFromFile(filePath, chart)) {
        auto& state = EditorState::GetInstance();
        state.LoadChart(chart);
        std::cout << "Loaded chart: " << filePath << std::endl;
    } else {
        std::cout << "Failed to load chart: " << filePath << std::endl;
    }
}

void EditorManager::SaveChart(const std::string& filePath) {
    auto& state = EditorState::GetInstance();
    Chart chart = state.GetChart();
    
    if (ChartLoader::SaveToFile(filePath, chart)) {
        std::cout << "[Editor] Chart saved successfully to: " << filePath << std::endl;
        std::cout << "[Editor] Saved " << chart.notes.size() << " notes" << std::endl;
    } else {
        std::cout << "[Editor] ERROR: Failed to save chart to: " << filePath << std::endl;
    }
}

void EditorManager::SetTool(EditorTool tool) {
    auto& state = EditorState::GetInstance();
    state.currentTool = tool;
    std::cout << "Tool set to: " << static_cast<int>(tool) << std::endl;
}

EditorTool EditorManager::GetCurrentTool() {
    return EditorState::GetInstance().currentTool;
}

void EditorManager::SetMode(EditorMode mode) {
    auto& state = EditorState::GetInstance();
    state.currentMode = mode;
}

EditorMode EditorManager::GetCurrentMode() {
    return EditorState::GetInstance().currentMode;
}

void EditorManager::PlayPause() {
    auto& state = EditorState::GetInstance();
    
    // CRITICAL FIX: Trust our internal editor state, NOT MCI status
    // MCI takes a few frames to update its status, causing restart loops
    if (state.isPlaying) {
        // Currently playing - pause it
        state.isPlaying = false;
        AudioSystem::PauseMusic();
        std::cout << "[Editor] Paused playback" << std::endl;
    } else {
        // Currently paused - start playing
        state.isPlaying = true;
        
        // Start audio if chart has audio file
        if (!state.chart.metadata.audioFile.empty()) {
            std::wstring audioPath(state.chart.metadata.audioFile.begin(), 
                                  state.chart.metadata.audioFile.end());
            
            std::cout << "[Editor] Starting audio: " << state.chart.metadata.audioFile << " at " << state.currentTime << "ms" << std::endl;
            
            // Load audio if not already loaded (like gameplay does)
            if (!AudioSystem::IsMusicLoaded()) {
                AudioSystem::StartMusic(audioPath);
                Sleep(100);  // Let MCI initialize
            } else {
                // Audio already loaded, just resume
                AudioSystem::ResumeMusic();
            }
            
            // Seek to current time (works whether we just loaded or resumed)
            AudioSystem::SeekMusic(state.currentTime);
            
            std::cout << "[Editor] Playback started" << std::endl;
        } else {
            std::cout << "[Editor] Warning: No audio file specified in chart" << std::endl;
        }
    }
}

void EditorManager::Stop() {
    auto& state = EditorState::GetInstance();
    state.StopPlayback();
    AudioSystem::StopMusic();
    state.SetCurrentTime(0);
    std::cout << "[Editor] Stopped playback" << std::endl;
}

void EditorManager::SeekTo(int timeMs) {
    auto& state = EditorState::GetInstance();
    state.SetCurrentTime(timeMs);
    
    // Seek audio to this position (allow scrubbing even when paused)
    if (!state.chart.metadata.audioFile.empty()) {
        // Load audio if not already loaded (like gameplay does)
        if (!AudioSystem::IsMusicLoaded()) {
            // Audio not loaded - load it but don't play (for scrubbing)
            std::wstring audioPath(state.chart.metadata.audioFile.begin(), 
                                  state.chart.metadata.audioFile.end());
            AudioSystem::StartMusic(audioPath);
            // Immediately pause it if we're not playing
            if (!state.isPlaying) {
                Sleep(100);  // Let MCI initialize
                AudioSystem::PauseMusic();
            }
        }
        
        // Now seek to the position (works whether playing or paused)
        if (AudioSystem::IsMusicLoaded()) {
            AudioSystem::SeekMusic(timeMs);
        }
    }
}

void EditorManager::ToggleGrid() {
    auto& state = EditorState::GetInstance();
    state.showGrid = !state.showGrid;
}

void EditorManager::ToggleSnapToGrid() {
    auto& state = EditorState::GetInstance();
    state.snapToGrid = !state.snapToGrid;
}

void EditorManager::ToggleSnapToBeat() {
    auto& state = EditorState::GetInstance();
    state.snapToBeat = !state.snapToBeat;
}

void EditorManager::SetBeatSnapDivisor(int divisor) {
    auto& state = EditorState::GetInstance();
    state.beatSnapDivisor = divisor;
}

void EditorManager::PlaceNoteAt(int chartX, int chartY) {
    auto& state = EditorState::GetInstance();
    
    // Snap coordinates
    if (state.snapToGrid) {
        chartX = state.SnapToGrid(chartX);
        chartY = state.SnapToGrid(chartY);
    }
    
    // Snap time
    int noteTime = state.currentTime;
    if (state.snapToBeat) {
        noteTime = state.SnapToBeat(noteTime);
    }
    
    // Create new note
    EditorNote note;
    note.time = noteTime;
    note.x = chartX;
    note.y = chartY;
    note.type = NoteType::CIRCLE;
    note.hitSound = HitSound::NORMAL;
    note.comboNumber = state.nextComboNumber;
    note.comboColor = state.currentComboColor;
    
    // Check if note already exists at this time/position
    bool exists = false;
    for (const auto& existing : state.notes) {
        if (existing.time == noteTime && 
            existing.x == chartX && 
            existing.y == chartY) {
            exists = true;
            break;
        }
    }
    
    if (!exists) {
        state.AddNoteCommand(note);  // Use command-based method
        std::cout << "Placed note at (" << chartX << ", " << chartY << ") at " << noteTime << "ms" << std::endl;
    }
}

void EditorManager::PlaceSliderAt(int chartX, int chartY) {
    // This is called when adding control points - handled in OnMouseClick
}

void EditorManager::FinishSliderPlacement() {
    if (!s_isPlacingSlider) return;
    
    auto& state = EditorState::GetInstance();
    
    // Snap start coordinates
    int startX = s_sliderStartX;
    int startY = s_sliderStartY;
    if (state.snapToGrid) {
        startX = state.SnapToGrid(startX);
        startY = state.SnapToGrid(startY);
    }
    
    // Snap start time
    int noteTime = s_sliderStartTime;
    if (state.snapToBeat) {
        noteTime = state.SnapToBeat(noteTime);
    }
    
    // Calculate duration based on current time vs start time
    int currentTime = state.currentTime;
    int sliderDuration = std::max(100, currentTime - noteTime);  // Minimum 100ms
    
    // Snap duration to beat if enabled
    if (state.snapToBeat) {
        int beatDuration = state.SnapToBeat(sliderDuration) - state.SnapToBeat(0);
        if (beatDuration > 0) {
            sliderDuration = beatDuration;
        }
    }
    
    // Create slider note
    EditorNote note;
    note.time = noteTime;
    note.x = startX;
    note.y = startY;
    note.type = NoteType::SLIDER;
    note.hitSound = HitSound::NORMAL;
    note.comboNumber = state.nextComboNumber;
    note.comboColor = state.currentComboColor;
    
    // Slider properties
    note.sliderType = "bezier";  // Default to bezier
    note.sliderDuration = sliderDuration;
    note.sliderRepeatCount = 1;  // Default to 1 repeat
    note.sliderVelocity = 1.0f;
    note.sliderPoints = s_sliderPoints;  // Copy control points
    
    // Check if slider already exists at this time/position
    bool exists = false;
    for (const auto& existing : state.notes) {
        if (existing.time == noteTime && 
            existing.x == startX && 
            existing.y == startY &&
            existing.type == NoteType::SLIDER) {
            exists = true;
            break;
        }
    }
    
    if (!exists) {
        state.AddNoteCommand(note);  // Use command-based method
        std::cout << "Placed slider at (" << startX << ", " << startY << ") at " << noteTime 
                  << "ms, duration: " << sliderDuration << "ms, points: " << s_sliderPoints.size() << std::endl;
    }
    
    // Reset slider placement state
    CancelSliderPlacement();
}

void EditorManager::CancelSliderPlacement() {
    s_isPlacingSlider = false;
    s_sliderStartX = 0;
    s_sliderStartY = 0;
    s_sliderStartTime = 0;
    s_sliderPoints.clear();
}

void EditorManager::PlaceSpinnerAt(int chartX, int chartY) {
    // This is handled in OnMouseClick
}

void EditorManager::FinishSpinnerPlacement() {
    if (!s_isPlacingSpinner) return;
    
    auto& state = EditorState::GetInstance();
    
    // Snap position
    int spinnerX = s_spinnerX;
    int spinnerY = s_spinnerY;
    if (state.snapToGrid) {
        spinnerX = state.SnapToGrid(spinnerX);
        spinnerY = state.SnapToGrid(spinnerY);
    }
    
    // Snap start time
    int noteTime = s_spinnerStartTime;
    if (state.snapToBeat) {
        noteTime = state.SnapToBeat(noteTime);
    }
    
    // Calculate duration based on current time vs start time
    int currentTime = state.currentTime;
    int spinnerDuration = std::max(500, currentTime - noteTime);  // Minimum 500ms
    
    // Snap duration to beat if enabled
    if (state.snapToBeat) {
        int beatDuration = state.SnapToBeat(spinnerDuration) - state.SnapToBeat(0);
        if (beatDuration > 0) {
            spinnerDuration = beatDuration;
        }
    }
    
    // Create spinner note
    EditorNote note;
    note.time = noteTime;
    note.x = spinnerX;
    note.y = spinnerY;
    note.type = NoteType::SPINNER;
    note.hitSound = HitSound::SPINNER;
    note.comboNumber = state.nextComboNumber;
    note.comboColor = state.currentComboColor;
    
    // Spinner properties
    note.spinnerDuration = spinnerDuration;
    note.spinnerRequiredRotation = 6.28f;  // Default: 1 full rotation (2π radians)
    
    // Check if spinner already exists at this time/position
    bool exists = false;
    for (const auto& existing : state.notes) {
        if (existing.time == noteTime && 
            existing.x == spinnerX && 
            existing.y == spinnerY &&
            existing.type == NoteType::SPINNER) {
            exists = true;
            break;
        }
    }
    
    if (!exists) {
        state.AddNoteCommand(note);  // Use command-based method
        std::cout << "Placed spinner at (" << spinnerX << ", " << spinnerY << ") at " << noteTime 
                  << "ms, duration: " << spinnerDuration << "ms" << std::endl;
    }
    
    // Reset spinner placement state
    CancelSpinnerPlacement();
}

void EditorManager::CancelSpinnerPlacement() {
    s_isPlacingSpinner = false;
    s_spinnerX = 0;
    s_spinnerY = 0;
    s_spinnerStartTime = 0;
}

void EditorManager::PlaceHoldAt(int chartX, int chartY) {
    // This is handled in OnMouseClick
}

void EditorManager::FinishHoldPlacement() {
    if (!s_isPlacingHold) return;
    
    auto& state = EditorState::GetInstance();
    
    // Snap position
    int holdX = s_holdX;
    int holdY = s_holdY;
    if (state.snapToGrid) {
        holdX = state.SnapToGrid(holdX);
        holdY = state.SnapToGrid(holdY);
    }
    
    // Snap start time
    int noteTime = s_holdStartTime;
    if (state.snapToBeat) {
        noteTime = state.SnapToBeat(noteTime);
    }
    
    // Calculate duration based on current time vs start time
    int currentTime = state.currentTime;
    int holdDuration = std::max(100, currentTime - noteTime);  // Minimum 100ms
    
    // Snap duration to beat if enabled
    if (state.snapToBeat) {
        int beatDuration = state.SnapToBeat(holdDuration) - state.SnapToBeat(0);
        if (beatDuration > 0) {
            holdDuration = beatDuration;
        }
    }
    
    // Create hold note
    EditorNote note;
    note.time = noteTime;
    note.x = holdX;
    note.y = holdY;
    note.type = NoteType::HOLD;
    note.hitSound = HitSound::NORMAL;
    note.comboNumber = state.nextComboNumber;
    note.comboColor = state.currentComboColor;
    
    // Hold properties
    note.holdDuration = holdDuration;
    
    // Check if hold already exists at this time/position
    bool exists = false;
    for (const auto& existing : state.notes) {
        if (existing.time == noteTime && 
            existing.x == holdX && 
            existing.y == holdY &&
            existing.type == NoteType::HOLD) {
            exists = true;
            break;
        }
    }
    
    if (!exists) {
        state.AddNoteCommand(note);  // Use command-based method
        std::cout << "Placed hold at (" << holdX << ", " << holdY << ") at " << noteTime 
                  << "ms, duration: " << holdDuration << "ms" << std::endl;
    }
    
    // Reset hold placement state
    CancelHoldPlacement();
}

void EditorManager::CancelHoldPlacement() {
    s_isPlacingHold = false;
    s_holdX = 0;
    s_holdY = 0;
    s_holdStartTime = 0;
}

void EditorManager::RenderSliderPreview(const ChartArea& chartArea) {
    if (!s_isPlacingSlider) return;
    
    // Convert start position to screen coordinates
    int startScreenX, startScreenY;
    chartArea.ChartToScreen(s_sliderStartX, s_sliderStartY, startScreenX, startScreenY);
    
    float radius = NOTE_RADIUS_CHART * chartArea.scale;
    
    // Draw start circle
    SpriteRenderer::DrawCircle((float)startScreenX, (float)startScreenY, radius, 0.5f, 0.8f, 1.0f, 1.0f);
    SpriteRenderer::DrawCircleOutline((float)startScreenX, (float)startScreenY, radius, 2.0f, 1.0f, 1.0f, 1.0f, 1.0f);
    
    // Draw control points and lines
    int prevScreenX = startScreenX;
    int prevScreenY = startScreenY;
    
    for (const auto& point : s_sliderPoints) {
        int screenX, screenY;
        chartArea.ChartToScreen(point.first, point.second, screenX, screenY);
        
        // Draw line from previous point
        float lineWidth = 2.0f * chartArea.scale;
        if (lineWidth < 1.0f) lineWidth = 1.0f;
        
        // Simple line drawing using quads (approximation)
        float dx = (float)(screenX - prevScreenX);
        float dy = (float)(screenY - prevScreenY);
        float length = std::sqrt(dx * dx + dy * dy);
        
        if (length > 0.1f) {
            float angle = std::atan2(dy, dx);
            float cosA = std::cos(angle);
            float sinA = std::sin(angle);
            
            // Draw line as a rotated quad
            float halfWidth = lineWidth * 0.5f;
            float px1 = prevScreenX - sinA * halfWidth;
            float py1 = prevScreenY + cosA * halfWidth;
            float px2 = prevScreenX + sinA * halfWidth;
            float py2 = prevScreenY - cosA * halfWidth;
            float px3 = screenX + sinA * halfWidth;
            float py3 = screenY - cosA * halfWidth;
            float px4 = screenX - sinA * halfWidth;
            float py4 = screenY + cosA * halfWidth;
            
            // Simple quad drawing (would need proper quad function, using circles for now)
            SpriteRenderer::DrawCircle((float)prevScreenX, (float)prevScreenY, halfWidth, 0.5f, 0.8f, 1.0f, 0.7f);
            SpriteRenderer::DrawCircle((float)screenX, (float)screenY, halfWidth, 0.5f, 0.8f, 1.0f, 0.7f);
        }
        
        // Draw control point
        float pointRadius = radius * 0.6f;
        SpriteRenderer::DrawCircle((float)screenX, (float)screenY, pointRadius, 0.8f, 0.5f, 1.0f, 1.0f);
        SpriteRenderer::DrawCircleOutline((float)screenX, (float)screenY, pointRadius, 1.5f, 1.0f, 1.0f, 1.0f, 1.0f);
        
        prevScreenX = screenX;
        prevScreenY = screenY;
    }
}

void EditorManager::RenderSpinnerPreview(const ChartArea& chartArea) {
    if (!s_isPlacingSpinner) return;
    
    auto& state = EditorState::GetInstance();
    
    // Convert position to screen coordinates
    int screenX, screenY;
    chartArea.ChartToScreen(s_spinnerX, s_spinnerY, screenX, screenY);
    
    // Calculate duration
    int currentTime = state.currentTime;
    int spinnerDuration = std::max(500, currentTime - s_spinnerStartTime);
    
    // Draw spinner circle (large circle)
    float spinnerRadius = 80.0f * chartArea.scale;  // Larger than regular notes
    if (spinnerRadius < 40.0f) spinnerRadius = 40.0f;
    
    // Outer circle (spinner boundary)
    SpriteRenderer::DrawCircleOutline((float)screenX, (float)screenY, spinnerRadius, 
                                      3.0f, 0.5f, 0.8f, 1.0f, 1.0f);
    
    // Inner circle (center)
    float centerRadius = NOTE_RADIUS_CHART * chartArea.scale;
    SpriteRenderer::DrawCircle((float)screenX, (float)screenY, centerRadius, 0.5f, 0.8f, 1.0f, 1.0f);
    
    // Draw rotation indicator (arrow/line showing rotation direction)
    float indicatorLength = spinnerRadius * 0.7f;
    float angle = 0.0f;  // Default angle (could animate or show based on required rotation)
    
    float endX = screenX + std::cos(angle) * indicatorLength;
    float endY = screenY + std::sin(angle) * indicatorLength;
    
    // Draw indicator line
    float lineWidth = 3.0f * chartArea.scale;
    if (lineWidth < 2.0f) lineWidth = 2.0f;
    
    // Simple line using circles
    int segments = (int)(indicatorLength / (lineWidth * 0.5f)) + 1;
    for (int s = 0; s <= segments; ++s) {
        float t = (float)s / (float)segments;
        float px = screenX + std::cos(angle) * indicatorLength * t;
        float py = screenY + std::sin(angle) * indicatorLength * t;
        SpriteRenderer::DrawCircle(px, py, lineWidth * 0.5f, 0.8f, 0.5f, 1.0f, 1.0f);
    }
    
    // Draw duration text if text renderer is available
    if (TextRenderer::IsInitialized()) {
        std::stringstream ss;
        ss << std::fixed << std::setprecision(1);
        ss << (spinnerDuration / 1000.0f) << "s";
        std::string durationStr = ss.str();
            TextRenderer::RenderText((float)screenX - 20, (float)screenY + spinnerRadius + 10, 
                                durationStr, 1.0f, 1.0f, 1.0f, 1.0f);
    }
}

void EditorManager::RenderHoldPreview(const ChartArea& chartArea) {
    if (!s_isPlacingHold) return;
    
    auto& state = EditorState::GetInstance();
    
    // Convert position to screen coordinates
    int screenX, screenY;
    chartArea.ChartToScreen(s_holdX, s_holdY, screenX, screenY);
    
    // Calculate duration
    int currentTime = state.currentTime;
    int holdDuration = std::max(100, currentTime - s_holdStartTime);
    
    float radius = NOTE_RADIUS_CHART * chartArea.scale;
    
    // Draw start circle (approach circle)
    SpriteRenderer::DrawCircle((float)screenX, (float)screenY, radius, 0.8f, 0.5f, 1.0f, 1.0f);
    SpriteRenderer::DrawCircleOutline((float)screenX, (float)screenY, radius, 2.0f, 1.0f, 1.0f, 1.0f, 1.0f);
    
    // Draw hold bar (vertical bar showing duration)
    // The bar extends downward from the start position
    float barWidth = radius * 0.3f;
    if (barWidth < 3.0f) barWidth = 3.0f;
    
    // Calculate bar height based on duration (visual representation)
    // Scale: 1 second = 100 pixels (approximate)
    float barHeight = (holdDuration / 1000.0f) * 100.0f * chartArea.scale;
    if (barHeight < 10.0f) barHeight = 10.0f;
    if (barHeight > 200.0f) barHeight = 200.0f;  // Cap at reasonable size
    
    // Draw hold bar (vertical rectangle)
    float barX = screenX - barWidth * 0.5f;
    float barY = screenY + radius;
    SpriteRenderer::DrawQuad(barX, barY, barWidth, barHeight, 0.8f, 0.5f, 1.0f, 0.8f);
    
    // Draw end indicator (small circle at end of bar)
    float endY = barY + barHeight;
    float endRadius = radius * 0.4f;
    SpriteRenderer::DrawCircle((float)screenX, endY, endRadius, 0.8f, 0.5f, 1.0f, 0.9f);
    SpriteRenderer::DrawCircleOutline((float)screenX, endY, endRadius, 1.5f, 1.0f, 1.0f, 1.0f, 1.0f);
    
    // Draw duration text if text renderer is available
    if (TextRenderer::IsInitialized()) {
        std::stringstream ss;
        ss << std::fixed << std::setprecision(1);
        ss << (holdDuration / 1000.0f) << "s";
        std::string durationStr = ss.str();
        TextRenderer::RenderText((float)screenX - 20, (float)screenY - radius - 15, 
                                durationStr, 1.0f, 1.0f, 1.0f, 1.0f);
    }
}

void EditorManager::HandleNoteSelection(int screenX, int screenY, bool addToSelection) {
    auto& state = EditorState::GetInstance();
    ChartArea chartArea = Renderer::GetChartArea();
    
    int chartX, chartY;
    chartArea.ScreenToChart(screenX, screenY, chartX, chartY);
    
    // Use GetNoteAtPosition to ignore time filtering for editor selection
    EditorNote* note = state.GetNoteAtPosition(chartX, chartY);
    if (note) {
        // Find index
        for (size_t i = 0; i < state.notes.size(); ++i) {
            if (&state.notes[i] == note) {
                state.SelectNote(i, addToSelection);
                break;
            }
        }
    } else {
        if (!addToSelection) {
            state.ClearSelection();
        }
    }
}

void EditorManager::HandleTimelineClick(int screenX, int screenY) {
    auto& state = EditorState::GetInstance();
    
    // Calculate time from X position
    float timeRange = (float)(state.timelineEndTime - state.timelineStartTime);
    if (timeRange <= 0) return;
    
    float relativeX = screenX - s_timelineStartX;
    float progress = relativeX / s_timelineWidth;
    progress = std::max(0.0f, std::min(1.0f, progress));  // Clamp to [0, 1]
    
    int newTime = state.timelineStartTime + static_cast<int>(progress * timeRange);
    SeekTo(newTime);
}
