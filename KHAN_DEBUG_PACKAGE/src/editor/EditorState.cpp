#include "EditorState.h"
#include "Command.h"
#include "CommandManager.h"
#include "../core/Constants.h"
#include <algorithm>
#include <cmath>
#include <memory>
#include <iostream>

EditorState& EditorState::GetInstance() {
    static EditorState instance;
    return instance;
}

void EditorState::NewChart() {
    chart = Chart();
    notes.clear();
    selectedNoteIndices.clear();
    currentTime = 0;
    nextComboNumber = 1;
    currentComboColor = 0;
    timelineEndTime = 60000;  // Default 1 minute
    
    // Set default metadata
    chart.metadata.title = "New Chart";
    chart.metadata.artist = "Unknown Artist";
    chart.metadata.creator = "Elite Beat Agents: Music LIVES! Editor";
    chart.metadata.version = "Normal";
    chart.metadata.bpm = 120.0f;
    chart.metadata.offset = 0.0f;
    chart.metadata.audioFile = "assets/music/walkie_talkie_man.wav";  // Default audio
    chart.metadata.backgroundFile = "assets/textures/backgrounds/bg0_m.png";
    
    // Add default difficulty
    ChartDifficulty diff;
    diff.name = "Normal";
    diff.starRating = 2.5f;
    diff.circleSize = 4.0f;
    diff.approachRate = 5.0f;
    diff.overallDifficulty = 5.0f;
    diff.hpDrainRate = 4.0f;
    diff.sliderMultiplier = 1.4f;
    diff.sliderTickRate = 1.0f;
    chart.difficulties.clear();
    chart.difficulties.push_back(diff);
}

void EditorState::LoadChart(const Chart& loadedChart) {
    chart = loadedChart;
    notes.clear();
    selectedNoteIndices.clear();
    
    // Clear undo/redo history when loading a new chart
    CommandManager::GetInstance().ClearHistory();
    
    // Convert Chart notes to EditorNotes
    for (const auto& note : chart.notes) {
        EditorNote editorNote;
        editorNote.time = note.time;
        editorNote.x = note.x;
        editorNote.y = note.y;
        editorNote.type = note.type;
        editorNote.hitSound = note.hitSound;
        editorNote.sliderType = note.sliderType;
        editorNote.sliderDuration = note.sliderDuration;
        editorNote.sliderRepeatCount = note.sliderRepeatCount;
        editorNote.sliderVelocity = note.sliderVelocity;
        editorNote.sliderPoints = note.sliderPoints;
        editorNote.spinnerDuration = note.spinnerDuration;
        editorNote.spinnerRequiredRotation = note.spinnerRequiredRotation;
        editorNote.holdDuration = note.holdDuration;
        
        // Assign combo numbers (simple sequential for now)
        editorNote.comboNumber = static_cast<int>(notes.size() % 3) + 1;
        editorNote.comboColor = (static_cast<int>(notes.size()) / 3) % 4;
        
        notes.push_back(editorNote);
    }
    
    // Sort by time
    std::sort(notes.begin(), notes.end(), 
        [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
    
    // Update combo tracking
    if (!notes.empty()) {
        nextComboNumber = notes.back().comboNumber + 1;
    }
    
    // Calculate timeline end time from last note + padding
    // Find the latest note time (including slider/hold/spinner end times)
    int latestTime = 0;
    for (const auto& note : notes) {
        int noteEndTime = note.time;
        if (note.type == NoteType::SLIDER && note.sliderDuration > 0) {
            noteEndTime += note.sliderDuration;
        } else if (note.type == NoteType::SPINNER && note.spinnerDuration > 0) {
            noteEndTime += note.spinnerDuration;
        } else if (note.type == NoteType::HOLD && note.holdDuration > 0) {
            noteEndTime += note.holdDuration;
        }
        if (noteEndTime > latestTime) {
            latestTime = noteEndTime;
        }
    }
    
    // Set timeline end to last note + 5 seconds padding, minimum 60 seconds
    timelineEndTime = std::max(60000, latestTime + 5000);
    std::cout << "[Editor] Timeline end time set to: " << timelineEndTime << "ms (last note at: " << latestTime << "ms)" << std::endl;
}

Chart EditorState::GetChart() const {
    Chart outputChart = chart;
    outputChart.notes.clear();
    
    // Convert EditorNotes to Chart notes
    for (const auto& editorNote : notes) {
        Note note;
        note.time = editorNote.time;
        note.x = editorNote.x;
        note.y = editorNote.y;
        note.type = editorNote.type;
        note.hitSound = editorNote.hitSound;
        note.sliderType = editorNote.sliderType;
        note.sliderDuration = editorNote.sliderDuration;
        note.sliderRepeatCount = editorNote.sliderRepeatCount;
        note.sliderVelocity = editorNote.sliderVelocity;
        note.sliderPoints = editorNote.sliderPoints;
        note.spinnerDuration = editorNote.spinnerDuration;
        note.spinnerRequiredRotation = editorNote.spinnerRequiredRotation;
        note.holdDuration = editorNote.holdDuration;
        
        outputChart.notes.push_back(note);
    }
    
    return outputChart;
}

void EditorState::AddNote(const EditorNote& note) {
    notes.push_back(note);
    
    // Keep sorted by time
    std::sort(notes.begin(), notes.end(),
        [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
    
    // Update combo tracking
    nextComboNumber = note.comboNumber + 1;
}

void EditorState::DeleteNote(size_t index) {
    if (index < notes.size()) {
        notes.erase(notes.begin() + index);
        
        // Remove from selection
        selectedNoteIndices.erase(
            std::remove(selectedNoteIndices.begin(), selectedNoteIndices.end(), index),
            selectedNoteIndices.end());
    }
}

void EditorState::DeleteSelectedNotes() {
    // Sort indices in descending order to delete from end
    std::sort(selectedNoteIndices.rbegin(), selectedNoteIndices.rend());
    
    for (size_t idx : selectedNoteIndices) {
        if (idx < notes.size()) {
            notes.erase(notes.begin() + idx);
        }
    }
    
    selectedNoteIndices.clear();
}

void EditorState::SelectNote(size_t index, bool addToSelection) {
    if (!addToSelection) {
        selectedNoteIndices.clear();
    }
    
    if (std::find(selectedNoteIndices.begin(), selectedNoteIndices.end(), index) == selectedNoteIndices.end()) {
        selectedNoteIndices.push_back(index);
    }
}

void EditorState::ClearSelection() {
    selectedNoteIndices.clear();
}

int EditorState::SnapToBeat(int timeMs) const {
    if (!snapToBeat || chart.metadata.bpm <= 0) {
        return timeMs;
    }
    
    // Calculate beat duration in ms
    float beatDurationMs = 60000.0f / chart.metadata.bpm;
    float snapIntervalMs = beatDurationMs / beatSnapDivisor;
    
    // Snap to nearest interval
    int snapped = static_cast<int>(std::round(timeMs / snapIntervalMs) * snapIntervalMs);
    return snapped;
}

int EditorState::SnapToGrid(int coord) const {
    if (!snapToGrid) {
        return coord;
    }
    
    return (coord / gridSize) * gridSize;
}

void EditorState::SetCurrentTime(int timeMs) {
    currentTime = timeMs;
    if (currentTime < 0) currentTime = 0;
}

void EditorState::TogglePlayback() {
    isPlaying = !isPlaying;
}

void EditorState::StopPlayback() {
    isPlaying = false;
    currentTime = 0;
}

EditorNote* EditorState::GetNoteAt(int chartX, int chartY, int timeWindowMs) {
    // Find note at position within time window
    for (auto& note : notes) {
        int timeDiff = abs(note.time - currentTime);
        if (timeDiff > timeWindowMs) continue;
        
        int dx = note.x - chartX;
        int dy = note.y - chartY;
        int distSq = dx * dx + dy * dy;
        
        if (distSq <= NOTE_RADIUS_CHART * NOTE_RADIUS_CHART) {
            return &note;
        }
    }
    
    return nullptr;
}

EditorNote* EditorState::GetNoteAtPosition(int chartX, int chartY) {
    // Find note at position regardless of time (for editor selection)
    for (auto& note : notes) {
        int dx = note.x - chartX;
        int dy = note.y - chartY;
        int distSq = dx * dx + dy * dy;
        
        if (distSq <= NOTE_RADIUS_CHART * NOTE_RADIUS_CHART) {
            return &note;
        }
    }
    
    return nullptr;
}

// Command-based methods (use these from UI)
void EditorState::AddNoteCommand(const EditorNote& note) {
    auto& cmdMgr = CommandManager::GetInstance();
    auto cmd = std::make_unique<::AddNoteCommand>(note);
    cmdMgr.ExecuteCommand(*this, std::move(cmd));
}

void EditorState::DeleteNoteCommand(size_t index) {
    if (index >= notes.size()) return;
    
    auto& cmdMgr = CommandManager::GetInstance();
    auto cmd = std::make_unique<::DeleteNoteCommand>(index, notes[index]);
    cmdMgr.ExecuteCommand(*this, std::move(cmd));
}

void EditorState::DeleteSelectedNotesCommand() {
    if (selectedNoteIndices.empty()) return;
    
    // Create compound command for multiple deletions
    auto compound = std::make_unique<::CompoundCommand>("Delete Notes");
    
    // Sort indices in descending order to avoid index shifting issues
    std::vector<size_t> sortedIndices = selectedNoteIndices;
    std::sort(sortedIndices.rbegin(), sortedIndices.rend());
    
    for (size_t idx : sortedIndices) {
        if (idx < notes.size()) {
            compound->AddCommand(std::make_unique<::DeleteNoteCommand>(idx, notes[idx]));
        }
    }
    
    if (!compound->IsEmpty()) {
        auto& cmdMgr = CommandManager::GetInstance();
        cmdMgr.ExecuteCommand(*this, std::move(compound));
    }
}

void EditorState::MoveNoteCommand(size_t index, int newX, int newY) {
    if (index >= notes.size()) return;
    
    int oldX = notes[index].x;
    int oldY = notes[index].y;
    
    if (oldX == newX && oldY == newY) return;  // No change
    
    auto& cmdMgr = CommandManager::GetInstance();
    auto cmd = std::make_unique<::MoveNoteCommand>(index, oldX, oldY, newX, newY);
    cmdMgr.ExecuteCommand(*this, std::move(cmd));
}

void EditorState::ModifyNoteCommand(size_t index, const EditorNote& newNote) {
    if (index >= notes.size()) return;
    
    auto& cmdMgr = CommandManager::GetInstance();
    auto cmd = std::make_unique<::ModifyNoteCommand>(index, notes[index], newNote);
    cmdMgr.ExecuteCommand(*this, std::move(cmd));
}

