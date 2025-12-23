# Logging and Error Handling Guide

## Overview

The project includes a comprehensive logging and error handling system to aid in debugging and development.

## Logger System

### Initialization

The logger is automatically initialized in `main.cpp`:

```cpp
Logger::Initialize("ebahd.log");  // Creates log file
```

### Log Levels

- **DEBUG**: Detailed information for debugging
- **INFO**: General information about program execution
- **WARNING**: Warning messages for potential issues
- **ERROR**: Error messages for recoverable errors
- **FATAL**: Critical errors that may cause program termination

### Basic Usage

```cpp
#include "core/Logger.h"

// Simple logging
Logger::Debug("Debug message");
Logger::Info("Info message");
Logger::Warning("Warning message");
Logger::Error("Error message");
Logger::Fatal("Fatal error");

// Category-specific logging
Logger::Info("ChartLoader", "Loading chart: song.json");
Logger::Error("AudioSystem", "Failed to load audio file");
```

### Convenience Macros

```cpp
// Simple macros
LOG_DEBUG("Debug message");
LOG_INFO("Info message");
LOG_WARNING("Warning message");
LOG_ERROR("Error message");
LOG_FATAL("Fatal error");

// Category-specific macros
LOG_INFO_CAT("ChartLoader", "Loading chart");
LOG_ERROR_CAT("AudioSystem", "Audio load failed");
```

### Configuration

```cpp
// Set minimum log level (only log WARNING and above)
Logger::SetMinLevel(LogLevel::WARNING);

// Disable console output (only log to file)
Logger::SetConsoleOutput(false);

// Disable file output (only log to console)
Logger::SetFileOutput(false);
```

### Output

- **Console**: Color-coded output with timestamps
- **File**: `ebahd.log` in the project root with full details

## Error Handling

### Exception Classes

```cpp
// File loading errors
throw FileLoadException("path/to/file.json", "File not found");

// Initialization errors
throw InitializationException("AudioSystem", "Failed to initialize audio");

// Invalid state errors
throw InvalidStateException("PLAYING", "MENU");
```

### Error Checking Macros

```cpp
// Throw file error
THROW_FILE_ERROR("chart.json", "File not found");

// Throw initialization error
THROW_INIT_ERROR("GraphicsSystem", "GDI+ failed to initialize");

// Throw state error
THROW_STATE_ERROR("PLAYING", "MENU");
```

### Safe Execution

```cpp
// Execute with error handling
SAFE_EXECUTE(
    LoadChart("song.json"),
    "Failed to load chart"
);

// Execute with return value
int result = SAFE_EXECUTE_RETURN(
    ParseInt(value),
    "Failed to parse integer",
    0  // Default return value
);
```

### Assertions

```cpp
// Assert with error (throws exception)
ASSERT(ptr != nullptr, "Pointer must not be null");
ASSERT(value >= 0 && value <= 100, "Value out of range");

// Assert with warning (logs but continues)
ASSERT_WARNING(fileExists, "File may not exist");
```

### Validation Helpers

```cpp
#include "core/ErrorHandler.h"

// Check file exists
if (!ErrorHandler::CheckFileExists("chart.json")) {
    // Handle error
}

// Check directory exists
if (!ErrorHandler::CheckDirectoryExists("assets/")) {
    // Handle error
}

// Validate pointer
if (!ErrorHandler::ValidatePointer(ptr, "MyPointer")) {
    // Handle null pointer
}

// Validate range
if (!ErrorHandler::ValidateRange(value, 0, 100, "Score")) {
    // Handle out of range
}
```

## Best Practices

### When to Use Each Log Level

- **DEBUG**: Detailed information only useful during development
- **INFO**: Important events (chart loaded, song started, etc.)
- **WARNING**: Potential issues that don't stop execution
- **ERROR**: Recoverable errors that affect functionality
- **FATAL**: Critical errors that may cause termination

### Error Handling Strategy

1. **Use exceptions** for unrecoverable errors
2. **Use return values** for recoverable errors
3. **Log all errors** with appropriate level
4. **Provide context** in error messages
5. **Handle exceptions** at appropriate levels

### Example: Chart Loading

```cpp
bool ChartLoader::LoadFromFile(const std::string& filePath, Chart& chart) {
    Logger::Info("ChartLoader", "Loading chart: " + filePath);
    
    // Check file exists
    if (!ErrorHandler::CheckFileExists(filePath)) {
        Logger::Error("ChartLoader", "Chart file not found: " + filePath);
        return false;
    }
    
    // Load file
    std::string jsonData = ReadFile(filePath);
    if (jsonData.empty()) {
        Logger::Error("ChartLoader", "Failed to read chart file: " + filePath);
        return false;
    }
    
    // Parse chart
    try {
        if (!ParseChart(jsonData, chart)) {
            Logger::Error("ChartLoader", "Failed to parse chart: " + filePath);
            return false;
        }
    } catch (const std::exception& e) {
        Logger::Error("ChartLoader", "Exception during parsing: " + std::string(e.what()));
        return false;
    }
    
    Logger::Info("ChartLoader", "Chart loaded successfully: " + chart.metadata.title);
    return true;
}
```

## Log File Location

- **Default**: `ebahd.log` in the project root
- **Custom**: Pass filename to `Logger::Initialize("custom.log")`

## Integration Status

- ✅ Logger system created and integrated
- ✅ ErrorHandler system created
- ✅ Integrated into main.cpp
- ✅ Integrated into ChartLoader
- ⏳ Ready for integration into other systems

---

**For more examples**, see the source code in `src/core/Logger.cpp` and `src/core/ErrorHandler.cpp`.


