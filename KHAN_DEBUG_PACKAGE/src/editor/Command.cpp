#include "Command.h"
#include "EditorState.h"
#include <algorithm>

void AddNoteCommand::Execute(EditorState& state) {
    state.notes.push_back(note);
    
    // Keep sorted by time
    std::sort(state.notes.begin(), state.notes.end(),
        [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
    
    // Find where the note ended up after sorting
    for (size_t i = 0; i < state.notes.size(); ++i) {
        if (state.notes[i].time == note.time && 
            state.notes[i].x == note.x && 
            state.notes[i].y == note.y) {
            insertedIndex = i;
            break;
        }
    }
    
    // Update combo tracking
    state.nextComboNumber = note.comboNumber + 1;
}

void AddNoteCommand::Undo(EditorState& state) {
    if (insertedIndex < state.notes.size()) {
        // Verify it's the same note before deleting
        const auto& targetNote = state.notes[insertedIndex];
        if (targetNote.time == note.time &&
            targetNote.x == note.x &&
            targetNote.y == note.y) {
            state.notes.erase(state.notes.begin() + insertedIndex);
            
            // Remove from selection if selected
            auto it = std::find(state.selectedNoteIndices.begin(), 
                              state.selectedNoteIndices.end(), insertedIndex);
            if (it != state.selectedNoteIndices.end()) {
                state.selectedNoteIndices.erase(it);
            }
            
            // Decrement indices after the deleted one
            for (auto& idx : state.selectedNoteIndices) {
                if (idx > insertedIndex) {
                    --idx;
                }
            }
        }
    }
}

void DeleteNoteCommand::Execute(EditorState& state) {
    if (deletedIndex < state.notes.size()) {
        state.notes.erase(state.notes.begin() + deletedIndex);
        
        // Remove from selection
        auto it = std::find(state.selectedNoteIndices.begin(),
                          state.selectedNoteIndices.end(), deletedIndex);
        if (it != state.selectedNoteIndices.end()) {
            state.selectedNoteIndices.erase(it);
        }
        
        // Decrement indices after the deleted one
        for (auto& idx : state.selectedNoteIndices) {
            if (idx > deletedIndex) {
                --idx;
            }
        }
    }
}

void DeleteNoteCommand::Undo(EditorState& state) {
    // Insert the note back at its original position
    if (deletedIndex <= state.notes.size()) {
        state.notes.insert(state.notes.begin() + deletedIndex, note);
        
        // Keep sorted by time (should already be sorted, but ensure it)
        std::sort(state.notes.begin(), state.notes.end(),
            [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
        
        // Increment indices at or after the inserted position
        for (auto& idx : state.selectedNoteIndices) {
            if (idx >= deletedIndex) {
                ++idx;
            }
        }
    }
}

void MoveNoteCommand::Execute(EditorState& state) {
    if (noteIndex < state.notes.size()) {
        state.notes[noteIndex].x = newX;
        state.notes[noteIndex].y = newY;
    }
}

void MoveNoteCommand::Undo(EditorState& state) {
    if (noteIndex < state.notes.size()) {
        state.notes[noteIndex].x = oldX;
        state.notes[noteIndex].y = oldY;
    }
}

void ChangeNoteTimeCommand::Execute(EditorState& state) {
    if (noteIndex < state.notes.size()) {
        state.notes[noteIndex].time = newTime;
        
        // Keep sorted by time
        std::sort(state.notes.begin(), state.notes.end(),
            [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
    }
}

void ChangeNoteTimeCommand::Undo(EditorState& state) {
    if (noteIndex < state.notes.size()) {
        // Find the note first (since indices may have changed after sorting)
        for (size_t i = 0; i < state.notes.size(); ++i) {
            if (state.notes[i].time == newTime) {
                state.notes[i].time = oldTime;
                break;
            }
        }
        
        // Keep sorted by time
        std::sort(state.notes.begin(), state.notes.end(),
            [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
    }
}

void ModifyNoteCommand::Execute(EditorState& state) {
    if (noteIndex < state.notes.size()) {
        state.notes[noteIndex] = newNote;
        
        // If time changed, re-sort
        if (oldNote.time != newNote.time) {
            std::sort(state.notes.begin(), state.notes.end(),
                [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
        }
    }
}

void ModifyNoteCommand::Undo(EditorState& state) {
    if (noteIndex < state.notes.size()) {
        // Find the note (indices may have changed after sorting)
        for (size_t i = 0; i < state.notes.size(); ++i) {
            if (state.notes[i].time == newNote.time ||
                (state.notes[i].x == newNote.x && state.notes[i].y == newNote.y)) {
                state.notes[i] = oldNote;
                break;
            }
        }
        
        // If time changed, re-sort
        if (oldNote.time != newNote.time) {
            std::sort(state.notes.begin(), state.notes.end(),
                [](const EditorNote& a, const EditorNote& b) { return a.time < b.time; });
        }
    }
}

void CompoundCommand::AddCommand(std::unique_ptr<Command> cmd) {
    if (cmd) {
        commands.push_back(std::move(cmd));
    }
}

void CompoundCommand::Execute(EditorState& state) {
    for (const auto& cmd : commands) {
        cmd->Execute(state);
    }
}

void CompoundCommand::Undo(EditorState& state) {
    // CRITICAL: Undo in reverse order!
    for (auto it = commands.rbegin(); it != commands.rend(); ++it) {
        (*it)->Undo(state);
    }
}

