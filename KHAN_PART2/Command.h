#pragma once

#include "EditorState.h"
#include <memory>
#include <string>
#include <vector>

// Abstract base class for all editor commands
class Command {
public:
    virtual ~Command() = default;
    
    // Apply the change to the EditorState
    virtual void Execute(EditorState& state) = 0;
    
    // Revert the change (must be the inverse of Execute)
    virtual void Undo(EditorState& state) = 0;
    
    // Optional: Description for UI display
    virtual const char* GetDescription() const { return "Command"; }
};

// Command to add a note
class AddNoteCommand : public Command {
private:
    EditorNote note;
    size_t insertedIndex;  // Where the note was inserted after sorting
    
public:
    explicit AddNoteCommand(const EditorNote& n) : note(n), insertedIndex(0) {}
    
    void Execute(EditorState& state) override;
    void Undo(EditorState& state) override;
    const char* GetDescription() const override { return "Add Note"; }
};

// Command to delete a note
class DeleteNoteCommand : public Command {
private:
    EditorNote note;
    size_t deletedIndex;
    
public:
    explicit DeleteNoteCommand(size_t index, const EditorNote& n) 
        : note(n), deletedIndex(index) {}
    
    void Execute(EditorState& state) override;
    void Undo(EditorState& state) override;
    const char* GetDescription() const override { return "Delete Note"; }
};

// Command to move a note's position
class MoveNoteCommand : public Command {
private:
    size_t noteIndex;
    int oldX, oldY;
    int newX, newY;
    
public:
    MoveNoteCommand(size_t index, int oldX_, int oldY_, int newX_, int newY_)
        : noteIndex(index), oldX(oldX_), oldY(oldY_), newX(newX_), newY(newY_) {}
    
    void Execute(EditorState& state) override;
    void Undo(EditorState& state) override;
    const char* GetDescription() const override { return "Move Note"; }
};

// Command to change a note's time
class ChangeNoteTimeCommand : public Command {
private:
    size_t noteIndex;
    int oldTime;
    int newTime;
    
public:
    ChangeNoteTimeCommand(size_t index, int oldT, int newT)
        : noteIndex(index), oldTime(oldT), newTime(newT) {}
    
    void Execute(EditorState& state) override;
    void Undo(EditorState& state) override;
    const char* GetDescription() const override { return "Change Note Time"; }
};

// Command to modify note properties (type, hitsound, etc.)
class ModifyNoteCommand : public Command {
private:
    size_t noteIndex;
    EditorNote oldNote;
    EditorNote newNote;
    
public:
    ModifyNoteCommand(size_t index, const EditorNote& oldN, const EditorNote& newN)
        : noteIndex(index), oldNote(oldN), newNote(newN) {}
    
    void Execute(EditorState& state) override;
    void Undo(EditorState& state) override;
    const char* GetDescription() const override { return "Modify Note"; }
};

// Composite command for grouping multiple operations
class CompoundCommand : public Command {
private:
    std::vector<std::unique_ptr<Command>> commands;
    std::string description;
    
public:
    explicit CompoundCommand(const std::string& desc = "Compound Action")
        : description(desc) {}
    
    void AddCommand(std::unique_ptr<Command> cmd);
    void Execute(EditorState& state) override;
    void Undo(EditorState& state) override;
    const char* GetDescription() const override { return description.c_str(); }
    
    bool IsEmpty() const { return commands.empty(); }
};

