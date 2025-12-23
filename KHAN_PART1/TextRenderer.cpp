#define NOMINMAX 1
#include <windows.h>
#include <gl/GL.h>
#include "TextRenderer.h"
#include <iostream>
#include <fstream>
#include <vector>
#include <unordered_map>
#include <algorithm>
#include <cstring>

// stb_truetype - header-only TTF font rendering library
#define STB_TRUETYPE_IMPLEMENTATION
#define STBTT_STATIC
#include "../../../third_party/stb_truetype.h"

namespace {
    constexpr int ATLAS_WIDTH = 1024;
    constexpr int ATLAS_HEIGHT = 1024;
    constexpr int ATLAS_PADDING = 2;

    struct GlyphInfo {
        float u0 = 0.0f;
        float v0 = 0.0f;
        float u1 = 0.0f;
        float v1 = 0.0f;
        float width = 0.0f;
        float height = 0.0f;
        float xOffset = 0.0f;
        float yOffset = 0.0f;
        float xAdvance = 0.0f;
        int glyphIndex = 0;
        bool valid = false;
    };
}

// Font data
static unsigned char* s_fontData = nullptr;
static stbtt_fontinfo s_fontInfo;
static int s_fontSize = 32;
static float s_scale = 1.0f;
static bool s_initialized = false;
static float s_baseline = 0.0f;
static float s_lineHeight = 0.0f;

// Texture atlas
static GLuint s_atlasTexture = 0;
static std::vector<unsigned char> s_atlasBitmap;
static int s_atlasX = 0;
static int s_atlasY = 0;
static int s_atlasRowHeight = 0;

// Glyph cache
static std::unordered_map<int, GlyphInfo> s_glyphCache;

static void UploadRegionToGPU(int x, int y, int width, int height) {
    if (s_atlasTexture == 0 || s_atlasBitmap.empty()) return;
    const unsigned char* data = s_atlasBitmap.data() + ((y * ATLAS_WIDTH + x) * 4);
    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    
    // CRITICAL: Use 1-byte alignment for sub-image uploads too
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    glTexSubImage2D(GL_TEXTURE_2D, 0, x, y, width, height, GL_RGBA, GL_UNSIGNED_BYTE, data);
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);  // Restore default
}

static void EnsureAtlasCapacity() {
    if (s_atlasBitmap.empty()) {
        s_atlasBitmap.resize(ATLAS_WIDTH * ATLAS_HEIGHT * 4, 0);
    }
}

static GlyphInfo AddGlyphToAtlas(int codepoint) {
    GlyphInfo info;
    if (!s_initialized || !s_fontData) return info;

    int glyphIndex = stbtt_FindGlyphIndex(&s_fontInfo, codepoint);
    if (glyphIndex == 0 && codepoint != ' ') {
        return info;
    }

    int advanceWidth, leftSideBearing;
    stbtt_GetGlyphHMetrics(&s_fontInfo, glyphIndex, &advanceWidth, &leftSideBearing);

    int x0, y0, x1, y1;
    stbtt_GetGlyphBitmapBox(&s_fontInfo, glyphIndex, s_scale, s_scale, &x0, &y0, &x1, &y1);
    int glyphWidth = x1 - x0;
    int glyphHeight = y1 - y0;

    info.xAdvance = advanceWidth * s_scale;
    info.xOffset = static_cast<float>(x0);
    info.yOffset = static_cast<float>(y0);
    info.glyphIndex = glyphIndex;
    info.width = static_cast<float>(glyphWidth);
    info.height = static_cast<float>(glyphHeight);

    if (glyphWidth <= 0 || glyphHeight <= 0) {
        info.valid = true; // still advance for whitespace
        return info;
    }

    int paddedWidth = glyphWidth + ATLAS_PADDING * 2;
    int paddedHeight = glyphHeight + ATLAS_PADDING * 2;

    if (s_atlasX + paddedWidth >= ATLAS_WIDTH) {
        s_atlasX = 0;
        s_atlasY += s_atlasRowHeight;
        s_atlasRowHeight = 0;
    }

    if (s_atlasY + paddedHeight >= ATLAS_HEIGHT) {
        std::cerr << "TextRenderer: Atlas exhausted while adding glyph " << codepoint << std::endl;
        return info;
    }

    EnsureAtlasCapacity();

    std::vector<unsigned char> bitmap(glyphWidth * glyphHeight);
    stbtt_MakeGlyphBitmap(&s_fontInfo, bitmap.data(), glyphWidth, glyphHeight, glyphWidth, s_scale, s_scale, glyphIndex);

    int destX = s_atlasX + ATLAS_PADDING;
    int destY = s_atlasY + ATLAS_PADDING;
    for (int y = 0; y < glyphHeight; ++y) {
        for (int x = 0; x < glyphWidth; ++x) {
            unsigned char alpha = bitmap[y * glyphWidth + x];
            int dstIndex = ((destY + y) * ATLAS_WIDTH + (destX + x)) * 4;
            s_atlasBitmap[dstIndex + 0] = 255;
            s_atlasBitmap[dstIndex + 1] = 255;
            s_atlasBitmap[dstIndex + 2] = 255;
            s_atlasBitmap[dstIndex + 3] = alpha;
        }
    }

    UploadRegionToGPU(s_atlasX, s_atlasY, paddedWidth, paddedHeight);

    info.u0 = static_cast<float>(destX) / ATLAS_WIDTH;
    info.v0 = static_cast<float>(destY) / ATLAS_HEIGHT;
    info.u1 = static_cast<float>(destX + glyphWidth) / ATLAS_WIDTH;
    info.v1 = static_cast<float>(destY + glyphHeight) / ATLAS_HEIGHT;
    info.valid = true;

    s_atlasX += paddedWidth;
    s_atlasRowHeight = std::max(s_atlasRowHeight, paddedHeight);

    return info;
}

static GlyphInfo GetGlyph(int codepoint) {
    auto it = s_glyphCache.find(codepoint);
    if (it != s_glyphCache.end()) {
        return it->second;
    }

    GlyphInfo info = AddGlyphToAtlas(codepoint);
    if (info.valid) {
        s_glyphCache[codepoint] = info;
        // Debug: log first few glyphs added
        static int glyphCount = 0;
        if (glyphCount < 5) {
            std::cout << "[TextRenderer] Added glyph " << codepoint << " (" << (char)codepoint << ") to atlas (total: " << s_glyphCache.size() << ")" << std::endl;
            glyphCount++;
        }
    } else {
        // Debug: log failed glyphs
        static int failCount = 0;
        if (failCount < 5) {
            std::cerr << "[TextRenderer] Failed to add glyph " << codepoint << " (" << (char)codepoint << ") to atlas" << std::endl;
            failCount++;
        }
    }
    return info;
}

bool TextRenderer::Initialize(const char* fontPath, int fontSize) {
    if (s_initialized) {
        Shutdown();
    }

    s_fontSize = fontSize;

    std::ifstream file(fontPath, std::ios::binary | std::ios::ate);
    if (!file.is_open()) {
        std::cerr << "TextRenderer: Failed to open font file: " << fontPath << std::endl;
        return false;
    }

    std::streamsize size = file.tellg();
    file.seekg(0, std::ios::beg);
    s_fontData = new unsigned char[size];
    if (!file.read(reinterpret_cast<char*>(s_fontData), size)) {
        delete[] s_fontData;
        s_fontData = nullptr;
        std::cerr << "TextRenderer: Failed to read font file" << std::endl;
        return false;
    }
    file.close();

    if (stbtt_InitFont(&s_fontInfo, s_fontData, 0) == 0) {
        std::cerr << "TextRenderer: Failed to initialize font data" << std::endl;
        delete[] s_fontData;
        s_fontData = nullptr;
        return false;
    }

    s_scale = stbtt_ScaleForPixelHeight(&s_fontInfo, static_cast<float>(fontSize));
    int ascent, descent, lineGap;
    stbtt_GetFontVMetrics(&s_fontInfo, &ascent, &descent, &lineGap);
    s_baseline = ascent * s_scale;
    s_lineHeight = (ascent - descent + lineGap) * s_scale;

    EnsureAtlasCapacity();
    std::fill(s_atlasBitmap.begin(), s_atlasBitmap.end(), static_cast<unsigned char>(0));

    // Clear any previous OpenGL errors
    while (glGetError() != GL_NO_ERROR) {}

    glGenTextures(1, &s_atlasTexture);
    GLenum error = glGetError();
    if (error != GL_NO_ERROR) {
        std::cerr << "TextRenderer: OpenGL error creating texture: 0x" << std::hex << error << std::dec << std::endl;
        delete[] s_fontData;
        s_fontData = nullptr;
        return false;
    }

    if (s_atlasTexture == 0) {
        std::cerr << "TextRenderer: Failed to generate texture (ID is 0)" << std::endl;
        delete[] s_fontData;
        s_fontData = nullptr;
        return false;
    }

    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    error = glGetError();
    if (error != GL_NO_ERROR) {
        std::cerr << "TextRenderer: OpenGL error binding texture: 0x" << std::hex << error << std::dec << std::endl;
        glDeleteTextures(1, &s_atlasTexture);
        s_atlasTexture = 0;
        delete[] s_fontData;
        s_fontData = nullptr;
        return false;
    }

    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP);
    
    // CRITICAL FIX: Force 1-byte alignment for generated bitmaps
    // stb_truetype generates tightly packed bitmaps that may not align to 4-byte boundaries
    glPixelStorei(GL_UNPACK_ALIGNMENT, 1);
    
    glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, ATLAS_WIDTH, ATLAS_HEIGHT, 0, GL_RGBA, GL_UNSIGNED_BYTE, s_atlasBitmap.data());
    
    // Restore default alignment
    glPixelStorei(GL_UNPACK_ALIGNMENT, 4);
    error = glGetError();
    if (error != GL_NO_ERROR) {
        std::cerr << "TextRenderer: OpenGL error creating texture image: 0x" << std::hex << error << std::dec << std::endl;
        glDeleteTextures(1, &s_atlasTexture);
        s_atlasTexture = 0;
        delete[] s_fontData;
        s_fontData = nullptr;
        return false;
    }

    s_atlasX = 0;
    s_atlasY = 0;
    s_atlasRowHeight = 0;
    s_glyphCache.clear();

    s_initialized = true;
    std::cout << "TextRenderer initialized with font: " << fontPath << " (size: " << fontSize << ")" << std::endl;
    
    // Pre-populate atlas with common ASCII characters to avoid on-demand issues
    // This ensures text renders immediately instead of needing first render to add glyphs
    const char* testChars = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*()[]{};:,.<>?/|\\~` ";
    for (int i = 0; testChars[i] != '\0'; ++i) {
        GetGlyph(testChars[i]);
    }
    std::cout << "[TextRenderer] Pre-populated atlas with " << s_glyphCache.size() << " common characters" << std::endl;
    
    return true;
}

void TextRenderer::Shutdown() {
    if (!s_initialized) return;

    if (s_atlasTexture != 0) {
        glDeleteTextures(1, &s_atlasTexture);
        s_atlasTexture = 0;
    }

    delete[] s_fontData;
    s_fontData = nullptr;

    s_atlasBitmap.clear();
    s_glyphCache.clear();
    s_initialized = false;
}

void TextRenderer::RenderText(float x, float y, const std::string& text,
                              float r, float g, float b, float a) {
    RenderTextUTF8(x, y, text, r, g, b, a);
}

static void AdvanceUTF8(const std::string& text, size_t& i, int& codepoint, int& glyphBytes) {
    const unsigned char* str = reinterpret_cast<const unsigned char*>(text.c_str());
    size_t len = text.length();
    unsigned char c = str[i];
    glyphBytes = 0;
    codepoint = 0;

    if (c < 0x80) {
        codepoint = c;
        glyphBytes = 1;
    } else if ((c & 0xE0) == 0xC0 && i + 1 < len) {
        codepoint = (c & 0x1F) << 6 | (str[i + 1] & 0x3F);
        glyphBytes = 2;
    } else if ((c & 0xF0) == 0xE0 && i + 2 < len) {
        codepoint = (c & 0x0F) << 12 | ((str[i + 1] & 0x3F) << 6) | (str[i + 2] & 0x3F);
        glyphBytes = 3;
    } else if ((c & 0xF8) == 0xF0 && i + 3 < len) {
        codepoint = (c & 0x07) << 18 | ((str[i + 1] & 0x3F) << 12) |
                    ((str[i + 2] & 0x3F) << 6) | (str[i + 3] & 0x3F);
        glyphBytes = 4;
    } else {
        glyphBytes = 1;
        codepoint = '?';
    }
}

void TextRenderer::RenderTextUTF8(float x, float y, const std::string& utf8Text,
                                  float r, float g, float b, float a) {
    if (!s_initialized || s_atlasTexture == 0) {
        static bool warned = false;
        if (!warned) {
            std::cerr << "[TextRenderer] RenderText called but not initialized or texture is 0!" << std::endl;
            warned = true;
        }
        return;
    }

    // DEBUG: Draw the whole atlas as a test quad (COMMENT OUT AFTER TESTING)
    /*
    glEnable(GL_TEXTURE_2D);
    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE);
    glColor4f(1.0f, 0.0f, 0.0f, 1.0f); // Red tint to prove texture works
    glBegin(GL_QUADS);
        glTexCoord2f(0.0f, 0.0f); glVertex2f(100.0f, 100.0f);
        glTexCoord2f(1.0f, 0.0f); glVertex2f(600.0f, 100.0f);
        glTexCoord2f(1.0f, 1.0f); glVertex2f(600.0f, 600.0f);
        glTexCoord2f(0.0f, 1.0f); glVertex2f(100.0f, 600.0f);
    glEnd();
    // return; // Uncomment to ONLY show the debug quad
    */

    // Ensure we're in the right matrix mode for immediate mode
    glMatrixMode(GL_MODELVIEW);
    
    glEnable(GL_BLEND);
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    glEnable(GL_TEXTURE_2D);
    glBindTexture(GL_TEXTURE_2D, s_atlasTexture);
    
    // Verify texture is actually bound (debug check)
    GLint boundTexture = 0;
    glGetIntegerv(GL_TEXTURE_BINDING_2D, &boundTexture);
    if (boundTexture != static_cast<GLint>(s_atlasTexture)) {
        static bool warned = false;
        if (!warned) {
            std::cerr << "[TextRenderer] WARNING: Texture binding mismatch! Expected " << s_atlasTexture 
                      << " but got " << boundTexture << std::endl;
            warned = true;
        }
        glBindTexture(GL_TEXTURE_2D, s_atlasTexture);  // Force rebind
    }
    
    // Critical for immediate mode: tell fixed-function pipeline to modulate vertex color with texture
    glTexEnvi(GL_TEXTURE_ENV, GL_TEXTURE_ENV_MODE, GL_MODULATE);
    
    glColor4f(r, g, b, a);

    float cursorX = x;
    float cursorY = y + s_baseline;
    int prevGlyph = -1;

    for (size_t i = 0; i < utf8Text.size();) {
        int codepoint = 0;
        int bytes = 0;
        AdvanceUTF8(utf8Text, i, codepoint, bytes);
        if (bytes <= 0) break;

        if (codepoint == '\r') {
            i += bytes;
            continue;
        }
        if (codepoint == '\n') {
            cursorX = x;
            cursorY += s_lineHeight;
            prevGlyph = -1;
            i += bytes;
            continue;
        }

        GlyphInfo glyph = GetGlyph(codepoint);
        if (!glyph.valid) {
            i += bytes;
            continue;
        }

        if (prevGlyph >= 0) {
            float kern = stbtt_GetGlyphKernAdvance(&s_fontInfo, prevGlyph, glyph.glyphIndex) * s_scale;
            cursorX += kern;
        }

        if (glyph.width > 0 && glyph.height > 0) {
            float x0 = cursorX + glyph.xOffset;
            float y0 = cursorY + glyph.yOffset;
            float x1 = x0 + glyph.width;
            float y1 = y0 + glyph.height;

            glBegin(GL_QUADS);
            glTexCoord2f(glyph.u0, glyph.v0); glVertex2f(x0, y0);
            glTexCoord2f(glyph.u1, glyph.v0); glVertex2f(x1, y0);
            glTexCoord2f(glyph.u1, glyph.v1); glVertex2f(x1, y1);
            glTexCoord2f(glyph.u0, glyph.v1); glVertex2f(x0, y1);
            glEnd();
        }

        cursorX += glyph.xAdvance;
        prevGlyph = glyph.glyphIndex;
        i += bytes;
    }

    glBindTexture(GL_TEXTURE_2D, 0);
    glDisable(GL_TEXTURE_2D);
    glDisable(GL_BLEND);
    glColor4f(1.0f, 1.0f, 1.0f, 1.0f);
}

void TextRenderer::GetTextSize(const std::string& text, float& width, float& height) {
    width = 0.0f;
    height = s_lineHeight;
    if (!s_initialized) return;

    float lineWidth = 0.0f;
    int prevGlyph = -1;

    for (size_t i = 0; i < text.size();) {
        int codepoint = 0;
        int bytes = 0;
        AdvanceUTF8(text, i, codepoint, bytes);
        if (bytes <= 0) break;

        if (codepoint == '\r') {
            i += bytes;
            continue;
        }
        if (codepoint == '\n') {
            width = std::max(width, lineWidth);
            lineWidth = 0.0f;
            height += s_lineHeight;
            prevGlyph = -1;
            i += bytes;
            continue;
        }

        GlyphInfo glyph = GetGlyph(codepoint);
        if (!glyph.valid) {
            i += bytes;
            continue;
        }

        if (prevGlyph >= 0) {
            lineWidth += stbtt_GetGlyphKernAdvance(&s_fontInfo, prevGlyph, glyph.glyphIndex) * s_scale;
        }

        lineWidth += glyph.xAdvance;
        prevGlyph = glyph.glyphIndex;
        i += bytes;
    }

    width = std::max(width, lineWidth);
}

bool TextRenderer::IsInitialized() {
    return s_initialized;
}
