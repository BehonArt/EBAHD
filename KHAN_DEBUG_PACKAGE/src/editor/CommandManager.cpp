#include "CommandManager.h"
#include "EditorState.h"

CommandManager& CommandManager::GetInstance() {
    static CommandManager instance;
    return instance;
}

void CommandManager::ExecuteCommand(EditorState& state, std::unique_ptr<Command> cmd) {
    if (!cmd) return;
    
    // Execute the command
    cmd->Execute(state);
    
    // Add to undo stack
    undoStack.push_back(std::move(cmd));
    
    // CRITICAL: New action clears the redo history
    redoStack.clear();
    
    // Memory limit: Trim the oldest command if we exceed MAX_HISTORY
    if (undoStack.size() > MAX_HISTORY) {
        undoStack.erase(undoStack.begin());
    }
}

void CommandManager::Undo(EditorState& state) {
    if (undoStack.empty()) return;
    
    // Move command from undo stack to redo stack
    auto cmd = std::move(undoStack.back());
    undoStack.pop_back();
    
    // Undo the command
    cmd->Undo(state);
    
    // Add to redo stack
    redoStack.push_back(std::move(cmd));
}

void CommandManager::Redo(EditorState& state) {
    if (redoStack.empty()) return;
    
    // Move command from redo stack to undo stack
    auto cmd = std::move(redoStack.back());
    redoStack.pop_back();
    
    // Execute the command again
    cmd->Execute(state);
    
    // Add to undo stack
    undoStack.push_back(std::move(cmd));
}

const char* CommandManager::GetUndoDescription() const {
    if (undoStack.empty()) return "";
    return undoStack.back()->GetDescription();
}

const char* CommandManager::GetRedoDescription() const {
    if (redoStack.empty()) return "";
    return redoStack.back()->GetDescription();
}

void CommandManager::ClearHistory() {
    undoStack.clear();
    redoStack.clear();
}


