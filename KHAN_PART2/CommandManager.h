#pragma once

#include "Command.h"
#include <vector>
#include <memory>

// Forward declaration
class EditorState;

// Manages the undo/redo history for the editor
class CommandManager {
public:
    static CommandManager& GetInstance();
    
    // Execute a command and add it to undo history
    void ExecuteCommand(EditorState& state, std::unique_ptr<Command> cmd);
    
    // Undo the last command
    void Undo(EditorState& state);
    
    // Redo the last undone command
    void Redo(EditorState& state);
    
    // Check if undo/redo is possible
    bool CanUndo() const { return !undoStack.empty(); }
    bool CanRedo() const { return !redoStack.empty(); }
    
    // Get description of next undo/redo action for UI
    const char* GetUndoDescription() const;
    const char* GetRedoDescription() const;
    
    // Clear all history (e.g., when loading a new chart)
    void ClearHistory();
    
    // Get history limit
    static constexpr size_t MAX_HISTORY = 100;
    
private:
    std::vector<std::unique_ptr<Command>> undoStack;
    std::vector<std::unique_ptr<Command>> redoStack;
    
    CommandManager() = default;
    ~CommandManager() = default;
    CommandManager(const CommandManager&) = delete;
    CommandManager& operator=(const CommandManager&) = delete;
};


