#pragma once

#include <string>
#include <unordered_map>

// Forward declaration
struct stbtt_fontinfo;

namespace TextRenderer {
    // Initialize the text renderer with a TTF font file
    // Returns true on success, false on failure
    bool Initialize(const char* fontPath, int fontSize = 32);
    
    // Shutdown and free resources
    void Shutdown();
    
    // Render text at position (x, y) in screen coordinates
    // (0, 0) is top-left, y increases downward
    // Color is RGBA (0.0-1.0 range)
    void RenderText(float x, float y, const std::string& text, 
                    float r = 1.0f, float g = 1.0f, float b = 1.0f, float a = 1.0f);
    
    // Render UTF-8 text (supports Japanese characters)
    void RenderTextUTF8(float x, float y, const std::string& utf8Text,
                        float r = 1.0f, float g = 1.0f, float b = 1.0f, float a = 1.0f);
    
    // Get text dimensions (width, height) in pixels
    void GetTextSize(const std::string& text, float& width, float& height);
    
    // Check if text renderer is initialized
    bool IsInitialized();
}


