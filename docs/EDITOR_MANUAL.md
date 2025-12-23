# Elite Beat Agents: Music LIVES! - Editor Manual

**Version**: 1.0  
**Last Updated**: January 20, 2025

---

## 📖 Table of Contents

1. [Getting Started](#getting-started)
2. [Editor Interface](#editor-interface)
3. [Tools Guide](#tools-guide)
4. [Keyboard Shortcuts](#keyboard-shortcuts)
5. [Creating Your First Chart](#creating-your-first-chart)
6. [Advanced Techniques](#advanced-techniques)
7. [Tips & Tricks](#tips--tricks)
8. [Troubleshooting](#troubleshooting)

---

## 🚀 Getting Started

### Opening the Editor

1. Launch the game
2. Press **`E`** to enter the editor
3. The editor will load with a new empty chart (or auto-load the current chart)

### Basic Concepts

- **Chart Coordinates**: The playfield uses a fixed coordinate system (0-640 x, 0-480 y)
- **Timeline**: Shows the song's timeline at the bottom - click to scrub through time
- **Grid**: Visual grid overlay helps with note placement (toggle with **`G`**)
- **Snapping**: Notes can snap to grid or beat divisions for precise placement

---

## 🖥️ Editor Interface

### Main Areas

1. **Playfield** (Center)
   - The main chart editing area
   - Shows notes, grid, and visual feedback
   - Click and drag to place/edit notes

2. **Toolbar** (Left Side)
   - Tool selection buttons
   - Shows current active tool
   - Tool indicators: Select (1), Circle (2), Slider (3), Spinner (4), Hold (5)

3. **Timeline** (Bottom)
   - Visual representation of the song timeline
   - Click to jump to a specific time
   - Drag to scrub through the song
   - Shows current playback time

4. **Playback Controls** (Bottom Right)
   - Play/Pause button
   - Current time display

---

## 🛠️ Tools Guide

### 1. Select Tool (Press `1`)

**Purpose**: Select, move, and delete notes

**How to Use**:
- **Click** a note to select it (highlighted in yellow)
- **Click and drag** to move selected notes
- **Delete** or **Backspace** to delete selected notes
- **Shift + Click** to add notes to selection (multi-select)
- **Click empty space** to deselect all

**Tips**:
- Selected notes are highlighted in yellow
- You can move multiple notes if multiple are selected
- Notes snap to grid/beat when moving (if enabled)

---

### 2. Circle Tool (Press `2`)

**Purpose**: Place circle notes (tap notes)

**How to Use**:
1. Press **`2`** to select Circle tool
2. Navigate to desired time (use timeline or arrow keys)
3. **Click** on the playfield to place a circle note
4. The note will be placed at the current timeline position

**Properties**:
- Position: Set by click location
- Time: Set by current timeline position
- Automatically snaps to grid/beat if enabled

**Tips**:
- Use grid snapping for consistent spacing
- Use beat snapping for rhythmically accurate placement
- Notes are placed at the current timeline time, not when you click

---

### 3. Slider Tool (Press `3`)

**Purpose**: Place slider notes (follow the path notes)

**How to Use**:
1. Press **`3`** to select Slider tool
2. Navigate to desired start time
3. **Click** to place slider start position
4. **Click** additional points to add curve control points
5. **Right-click** or press **Enter** to finish the slider
6. Duration is automatically calculated from start time to current timeline

**Visual Preview**:
- Start circle (cyan)
- Control points (purple circles)
- Path lines connecting points (cyan)
- Real-time preview while placing

**Properties**:
- **Start Position**: First click location
- **Control Points**: Additional clicks add curve points
- **Duration**: Time from start to finish (based on timeline)
- **Repeat Count**: Default 1 (can be edited later)
- **Path Type**: Default Bezier curves

**Tips**:
- Add multiple control points for complex curves
- The slider path is drawn as you add points
- Press **Escape** to cancel placement
- Duration updates automatically as you move the timeline

**Example Workflow**:
1. Click at position (100, 200) at time 1000ms
2. Click at (300, 150) to add curve point
3. Click at (500, 250) to add another point
4. Move timeline to 3000ms
5. Press Enter to finish (creates 2000ms slider)

---

### 4. Spinner Tool (Press `4`)

**Purpose**: Place spinner notes (rotation notes)

**How to Use**:
1. Press **`4`** to select Spinner tool
2. Navigate to desired start time
3. **Click** to place spinner center position
4. **Click again** or move timeline to set duration
5. **Right-click** or press **Enter** to finish
6. Duration is calculated from start time to current timeline

**Visual Preview**:
- Large outer circle (spinner boundary)
- Center circle (start position)
- Rotation indicator (arrow showing direction)
- Duration text (seconds)

**Properties**:
- **Position**: Click location (center of spinner)
- **Duration**: Time from start to finish
- **Required Rotation**: Default 1 full rotation (2π radians)

**Tips**:
- Spinners are larger than regular notes (80px radius)
- Duration can be set by dragging on timeline
- Press **Escape** to cancel placement
- Minimum duration: 500ms

**Example Workflow**:
1. Click at position (320, 240) at time 5000ms
2. Move timeline to 10000ms (or click again)
3. Press Enter to finish (creates 5000ms spinner)

---

### 5. Hold Tool (Press `5`)

**Purpose**: Place hold notes (stationary button holds)

**How to Use**:
1. Press **`5`** to select Hold tool
2. Navigate to desired start time
3. **Click** to place hold start position
4. **Drag on timeline** or **click again** to set duration
5. **Right-click** or press **Enter** to finish
6. Duration is calculated from start time to current timeline

**Visual Preview**:
- Start circle (purple/cyan)
- Hold bar (vertical bar extending downward)
- End indicator (small circle at end)
- Duration text (seconds)

**Properties**:
- **Position**: Click location (stationary, no path)
- **Duration**: How long to hold the button
- **Purpose**: Gamepad/keyboard control scheme support

**Tips**:
- Hold notes are stationary (unlike sliders which have paths)
- Perfect for gamepad/keyboard gameplay
- Duration can be adjusted by dragging timeline
- Press **Escape** to cancel placement
- Minimum duration: 100ms

**Example Workflow**:
1. Click at position (200, 300) at time 2000ms
2. Drag timeline to 4000ms (or click again)
3. Press Enter to finish (creates 2000ms hold)

---

## ⌨️ Keyboard Shortcuts

### Tool Selection
- **`1`** - Select Tool
- **`2`** - Circle Tool
- **`3`** - Slider Tool
- **`4`** - Spinner Tool
- **`5`** - Hold Tool

### Playback Controls
- **`Space`** - Play/Pause
- **`Left Arrow`** - Move timeline backward (1/4 beat)
- **`Right Arrow`** - Move timeline forward (1/4 beat)

### Editing
- **`Delete`** or **`Backspace`** - Delete selected notes
- **`Ctrl+Z`** - Undo
- **`Ctrl+Y`** - Redo
- **`Ctrl+Shift+Z`** - Redo (alternative)
- **`Enter`** - Finish current placement (slider/spinner/hold)
- **`Escape`** - Cancel current placement

### File Operations
- **`Ctrl+S`** - Save chart
- **`Ctrl+O`** - Load chart
- **`Ctrl+N`** - New chart

### Grid & Snapping
- **`G`** - Toggle grid visibility
- **`Ctrl+G`** - Toggle grid snapping
- **`Ctrl+B`** - Toggle beat snapping

### Navigation
- **`E`** - Enter/Exit editor mode

---

## 📝 Creating Your First Chart

### Step-by-Step Tutorial

#### 1. Set Up Your Chart

1. Press **`E`** to enter the editor
2. Press **`Ctrl+N`** to create a new chart (or use existing)
3. Set your BPM (currently requires editing chart metadata directly)
4. Load your audio file (set in chart metadata)

#### 2. Place Circle Notes

1. Press **`2`** for Circle tool
2. Use **Left/Right arrows** to navigate timeline
3. Click on playfield to place notes
4. Place notes at beat positions for rhythm

**Tip**: Enable beat snapping (**`Ctrl+B`**) for accurate timing

#### 3. Add Sliders

1. Press **`3`** for Slider tool
2. Navigate to start time
3. Click to start slider
4. Click to add curve points
5. Move timeline to end time
6. Press **Enter** to finish

#### 4. Add Spinners

1. Press **`4`** for Spinner tool
2. Navigate to start time
3. Click to place spinner center
4. Move timeline to end time
5. Press **Enter** to finish

#### 5. Add Holds

1. Press **`5`** for Hold tool
2. Navigate to start time
3. Click to place hold start
4. Drag timeline to set duration
5. Press **Enter** to finish

#### 6. Test Your Chart

1. Press **`Space`** to play
2. Watch notes approach and test timing
3. Use timeline to scrub through song
4. Adjust notes as needed

#### 7. Save Your Work

1. Press **`Ctrl+S`** to save
2. Chart is saved as JSON format
3. Can be loaded later with **`Ctrl+O`**

---

## 🎯 Advanced Techniques

### Grid Snapping

**Enable Grid Snapping**:
- Press **`Ctrl+G`** to toggle
- Notes snap to grid when placing/moving
- Grid size: 32px (default, configurable)

**Benefits**:
- Consistent note spacing
- Cleaner chart appearance
- Easier alignment

### Beat Snapping

**Enable Beat Snapping**:
- Press **`Ctrl+B`** to toggle
- Notes snap to beat divisions
- Beat snap divisor: 1/4 (configurable: 1/1, 1/2, 1/3, 1/4, 1/6, 1/8)

**Benefits**:
- Rhythmically accurate placement
- Aligns with song's beat
- Professional timing

### Multi-Select

**Select Multiple Notes**:
- Use Select tool (**`1`**)
- **Shift + Click** to add to selection
- Selected notes highlighted in yellow
- Move or delete multiple notes at once

**Tip**: Currently click-based. Drag-to-select box coming soon!

### Undo/Redo

**Undo Last Action**:
- Press **`Ctrl+Z`**
- Unlimited undo (up to 100 actions)

**Redo**:
- Press **`Ctrl+Y`** or **`Ctrl+Shift+Z`**
- Redoes last undone action

**Supported Actions**:
- Place note
- Delete note
- Move note
- Modify note properties

### Timeline Navigation

**Quick Navigation**:
- **Left Arrow**: Move back 1/4 beat
- **Right Arrow**: Move forward 1/4 beat
- **Click Timeline**: Jump to specific time
- **Drag Timeline**: Scrub through song

**Timeline Features**:
- Shows current playback time
- Visual time indicator
- Clickable area for precise positioning

---

## 💡 Tips & Tricks

### Workflow Tips

1. **Start with Circle Notes**
   - Place all circle notes first
   - Get the basic rhythm down
   - Then add sliders/spinners/holds

2. **Use Grid Snapping**
   - Enable grid snapping for consistent spacing
   - Makes charts look more professional
   - Easier to align notes

3. **Test Frequently**
   - Press **`Space`** to play and test
   - Check timing and difficulty
   - Adjust as you go

4. **Save Often**
   - Press **`Ctrl+S`** regularly
   - Prevents loss of work
   - Charts save as JSON

5. **Use Undo Liberally**
   - Don't be afraid to undo mistakes
   - Experiment freely
   - Up to 100 undo levels

### Placement Tips

**Circle Notes**:
- Place at beat positions for rhythm
- Use grid for visual consistency
- Space notes appropriately for difficulty

**Sliders**:
- Start simple (2-3 control points)
- Add more points for complex curves
- Consider player's ability to follow path

**Spinners**:
- Place at song climaxes or breaks
- Give enough duration for rotation
- Consider required rotation difficulty

**Holds**:
- Use for sustained notes in music
- Good for gamepad/keyboard players
- Set appropriate duration

### Timing Tips

1. **Listen to the Music**
   - Play the song while editing
   - Match notes to musical elements
   - Use beat snapping for accuracy

2. **Test Playback**
   - Use **`Space`** to play
   - Watch approach rings
   - Adjust timing windows if needed

3. **Use Beat Snapping**
   - Enable beat snapping for rhythm
   - Ensures notes align with music
   - Professional timing

---

## 🔧 Troubleshooting

### Common Issues

**Q: Notes aren't placing where I click**
- **A**: Check if grid snapping is enabled (**`Ctrl+G`**)
- Notes snap to grid when enabled
- Disable for free placement

**Q: Can't see my notes**
- **A**: Check timeline position
- Notes only visible near current time
- Use timeline to navigate

**Q: Slider/Spinner/Hold won't finish**
- **A**: Press **`Enter`** or **Right-click** to finish
- Press **`Escape`** to cancel
- Make sure you're in the correct tool

**Q: Undo/Redo not working**
- **A**: Check if action is undoable
- Some actions (like timeline scrubbing) aren't undoable
- Only note placement/editing is undoable

**Q: Timeline not responding**
- **A**: Click directly on timeline bar
- Drag to scrub through song
- Use arrow keys for precise movement

**Q: Can't delete notes**
- **A**: Make sure note is selected (yellow highlight)
- Use Select tool (**`1`**) first
- Press **`Delete`** or **`Backspace`**

### Performance Tips

- Editor handles 1000+ notes smoothly
- Large charts may slow down slightly
- Save frequently to prevent data loss

---

## 📚 Quick Reference

### Tool Summary

| Tool | Key | Use Case | Duration Setting |
|------|-----|----------|-----------------|
| Select | `1` | Select, move, delete | N/A |
| Circle | `2` | Tap notes | Automatic (timeline) |
| Slider | `3` | Path-following notes | Timeline drag/click |
| Spinner | `4` | Rotation notes | Timeline drag/click |
| Hold | `5` | Button hold notes | Timeline drag/click |

### Essential Shortcuts

| Action | Shortcut |
|--------|----------|
| Enter Editor | `E` |
| Play/Pause | `Space` |
| Undo | `Ctrl+Z` |
| Redo | `Ctrl+Y` |
| Save | `Ctrl+S` |
| Delete Note | `Delete` |
| Toggle Grid | `G` |

---

## 🎓 Learning Path

### Beginner
1. Learn Select and Circle tools
2. Create simple chart with circle notes
3. Practice with grid and beat snapping
4. Test playback and timing

### Intermediate
1. Add sliders to your charts
2. Experiment with slider paths
3. Add spinners for variety
4. Use multi-select for efficiency

### Advanced
1. Combine all note types
2. Create complex slider paths
3. Optimize timing and difficulty
4. Master undo/redo workflow

---

## 📞 Additional Resources

- **Architecture Guide**: `docs/GEMINI_ARCHITECTURE_RESPONSES.md`
- **Editor Implementation**: `docs/EDITOR_IMPLEMENTATION.md`
- **Session Checkpoint**: `SESSION_CHECKPOINT_2025_01_20.md`

---

## 🎮 Editor Features Status

### ✅ Fully Implemented
- All 5 tools (Select, Circle, Slider, Spinner, Hold)
- Grid and beat snapping
- Timeline navigation and scrubbing
- Audio playback
- Undo/Redo system
- Save/Load charts

### 🔄 Coming Soon
- Multi-select box (drag-to-select)
- Note properties panel
- BPM editing UI
- Copy/Paste notes
- Zoom controls
- Waveform visualization

---

**Happy Chart Creating!** 🎵

If you encounter any issues or have questions, refer to the troubleshooting section or check the architecture documentation.





