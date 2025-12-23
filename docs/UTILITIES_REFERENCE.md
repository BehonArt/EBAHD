# Utility Classes Reference

## Overview

Three header-only utility namespaces have been created to provide common functionality throughout the codebase:
- `MathUtils` - Mathematical operations and helpers
- `StringUtils` - String manipulation functions
- `FileUtils` - File and path operations

All utilities are header-only (no .cpp files), making them easy to use and compile.

## MathUtils

### Common Operations
```cpp
#include "utils/MathUtils.h"

// Clamp value between min and max
float value = MathUtils::Clamp(150.0f, 0.0f, 100.0f); // Returns 100.0f

// Linear interpolation
float result = MathUtils::Lerp(0.0f, 100.0f, 0.5f); // Returns 50.0f

// Distance calculations
float dist = MathUtils::Distance(x1, y1, x2, y2);
float distSq = MathUtils::DistanceSquared(x1, y1, x2, y2); // Faster, no sqrt

// Point-in-shape checks
bool inCircle = MathUtils::PointInCircle(px, py, cx, cy, radius);
bool inRect = MathUtils::PointInRect(px, py, rx, ry, rw, rh);

// Angle conversions
float radians = MathUtils::ToRadians(90.0f); // 90° to radians
float degrees = MathUtils::ToDegrees(3.14159f); // π to degrees
float normalized = MathUtils::NormalizeAngle(angle); // 0-2π range

// Easing functions
float smooth = MathUtils::SmoothStep(t); // Ease in/out
float easedIn = MathUtils::EaseIn(t); // Quadratic ease in
float easedOut = MathUtils::EaseOut(t); // Quadratic ease out

// Range mapping
float mapped = MathUtils::MapRange(value, 0, 100, 0, 255); // Map 0-100 to 0-255

// Rounding
int rounded = MathUtils::Round(3.7f); // Returns 4
int floored = MathUtils::Floor(3.7f); // Returns 3
int ceiled = MathUtils::Ceil(3.7f); // Returns 4
```

## StringUtils

### String Manipulation
```cpp
#include "utils/StringUtils.h"

// Trimming
std::string trimmed = StringUtils::Trim("  hello  "); // "hello"
std::string leftTrimmed = StringUtils::TrimLeft("  hello");
std::string rightTrimmed = StringUtils::TrimRight("hello  ");

// Case conversion
std::string lower = StringUtils::ToLower("Hello World"); // "hello world"
std::string upper = StringUtils::ToUpper("Hello World"); // "HELLO WORLD"

// Prefix/suffix checks
bool starts = StringUtils::StartsWith("hello.txt", "hello"); // true
bool ends = StringUtils::EndsWith("hello.txt", ".txt"); // true
bool contains = StringUtils::Contains("hello world", "world"); // true

// Splitting
std::vector<std::string> tokens = StringUtils::Split("a,b,c", ',');
// Result: {"a", "b", "c"}

std::vector<std::string> tokens2 = StringUtils::Split("a::b::c", "::");
// Result: {"a", "b", "c"}

// Joining
std::vector<std::string> vec = {"a", "b", "c"};
std::string joined = StringUtils::Join(vec, ","); // "a,b,c"

// Replacing
std::string replaced = StringUtils::Replace("hello world", "world", "universe");
// Result: "hello universe"

// Number conversion
std::string numStr = StringUtils::ToString(42); // "42"
int num = StringUtils::ToNumber<int>("42", 0); // 42 (default 0 if invalid)
float fnum = StringUtils::ToNumber<float>("3.14", 0.0f); // 3.14f

// Padding
std::string padded = StringUtils::PadLeft("42", 5, '0'); // "00042"
std::string paddedRight = StringUtils::PadRight("42", 5); // "42   "
```

## FileUtils

### File Operations
```cpp
#include "utils/FileUtils.h"

// Existence checks
bool exists = FileUtils::FileExists("path/to/file.txt");
bool dirExists = FileUtils::DirectoryExists("path/to/dir");

// Path manipulation
std::string ext = FileUtils::GetExtension("file.txt"); // "txt"
std::string filename = FileUtils::GetFileName("path/to/file.txt"); // "file.txt"
std::string dir = FileUtils::GetDirectory("path/to/file.txt"); // "path/to"
std::string nameOnly = FileUtils::GetFileNameWithoutExtension("file.txt"); // "file"

// Path normalization
std::string normalized = FileUtils::NormalizePath("path\\to\\file.txt");
// Result: "path/to/file.txt"

// Path combination
std::string combined = FileUtils::CombinePath("path/to", "file.txt");
// Result: "path/to/file.txt"

// File I/O
std::string content = FileUtils::ReadFile("path/to/file.txt");
bool success = FileUtils::WriteFile("path/to/file.txt", "content");

// File info
size_t size = FileUtils::GetFileSize("path/to/file.txt"); // Size in bytes

// Directory operations
bool created = FileUtils::CreateDirectory("path/to/newdir"); // Creates dirs recursively

// Path checks
bool isAbsolute = FileUtils::IsAbsolutePath("C:/path/file.txt"); // true (Windows)
bool isAbsolute2 = FileUtils::IsAbsolutePath("/path/file.txt"); // true (Unix)
```

## Usage Examples

### In ChartLoader (already integrated)
```cpp
// Using StringUtils for parsing
std::string typeStr = StringUtils::ToLower(ExtractStringValue(json, "type"));
if (StringUtils::Contains(typeStr, "slider")) {
    note.type = NoteType::SLIDER;
}

// Using FileUtils for file operations
std::string jsonData = FileUtils::ReadFile(filePath);
```

### In Gameplay (future use)
```cpp
// Using MathUtils for distance checks
float dist = MathUtils::Distance(tapX, tapY, noteX, noteY);
if (dist <= hitRadius) {
    // Hit!
}

// Using MathUtils for interpolation
float approachScale = MathUtils::Lerp(minScale, maxScale, approachTime);
```

### In Renderer (future use)
```cpp
// Using MathUtils for easing animations
float alpha = MathUtils::SmoothStep(animationProgress);
float scale = MathUtils::Lerp(startScale, endScale, t);
```

## Benefits

1. **Consistency** - Common operations use the same functions everywhere
2. **Readability** - Clear, descriptive function names
3. **Maintainability** - Changes to utility logic affect all usages
4. **Performance** - Header-only means compiler can inline everything
5. **No Dependencies** - Pure C++ standard library

## Integration Status

- ✅ Created and available for use
- ✅ Integrated into ChartLoader
- ✅ CMakeLists.txt updated with include directory
- ⏳ Ready for use in other systems (GameplayManager, Renderer, etc.)

---

**Note**: All utilities are in the `src/utils/` directory and can be included individually or via `utils/Utils.h` for all utilities at once.


