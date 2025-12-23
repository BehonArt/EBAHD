cmake_minimum_required(VERSION 3.16)
project(EliteBeatAgentsMusicLIVES)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# Set output directories
set(CMAKE_RUNTIME_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/bin)
set(CMAKE_LIBRARY_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)
set(CMAKE_ARCHIVE_OUTPUT_DIRECTORY ${CMAKE_BINARY_DIR}/lib)

# Source files - modular structure
set(SOURCES
    src/main.cpp
    src/core/Window.cpp
    src/core/Logger.cpp
    src/core/ErrorHandler.cpp
    src/audio/AudioSystem.cpp
    src/graphics/GraphicsAssets.cpp
    src/graphics/Renderer.cpp
    src/graphics/opengl/OpenGLContext.cpp
    src/graphics/opengl/TextureLoader.cpp
    src/graphics/opengl/SpriteRenderer.cpp
    src/graphics/opengl/TextRenderer.cpp
    src/input/InputManager.cpp
    src/gameplay/GameplayManager.cpp
    src/gameplay/ChartLoader.cpp
    src/gameplay/SliderPath.cpp
    src/utils/DifficultyCalculations.cpp
    src/utils/Easing.cpp
    src/editor/EditorState.cpp
    src/editor/EditorManager.cpp
    src/editor/Command.cpp
    src/editor/CommandManager.cpp
    # Note: Manifest embedded via code-based DPI awareness (see main.cpp)
)

# Create executable
add_executable(EliteBeatAgentsRemastered ${SOURCES})

# Include directories
target_include_directories(EliteBeatAgentsRemastered PRIVATE
    ${CMAKE_SOURCE_DIR}/src
    ${CMAKE_SOURCE_DIR}/src/core
    ${CMAKE_SOURCE_DIR}/src/graphics
    ${CMAKE_SOURCE_DIR}/src/audio
    ${CMAKE_SOURCE_DIR}/src/input
    ${CMAKE_SOURCE_DIR}/src/gameplay
    ${CMAKE_SOURCE_DIR}/src/utils
    ${CMAKE_SOURCE_DIR}/third_party
)

# Link libraries - Windows, GDI+, and OpenGL
target_link_libraries(EliteBeatAgentsRemastered
    gdiplus
    opengl32      # OpenGL for rendering
    user32
    kernel32
    gdi32
    winmm
    ole32
    uuid
    shcore  # For DPI awareness functions
)

# IMPORTANT: Assets are copied from source to build directory on each build
# If you've updated assets (textures, sounds, fonts, etc.), ensure they're in the
# assets/ directory before building - they will be automatically copied.
#
# Recent asset updates to check:
#   - assets/textures/backgrounds/bg0_m.png
#   - assets/textures/effects/hit100.png
#   - assets/textures/notes/sliderball.png
#   - assets/textures/notes/sliderfollowcircle.png
#   - assets/fonts/placeholder.ttf (font for text rendering)

# Copy assets next to the executable for each configuration (Debug/Release)
# This ensures relative paths like "assets/..." resolve from the exe's folder
add_custom_command(TARGET EliteBeatAgentsRemastered POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E echo "Copying assets from ${CMAKE_SOURCE_DIR}/assets to build directory..."
    COMMAND ${CMAKE_COMMAND} -E copy_directory
            ${CMAKE_SOURCE_DIR}/assets
            $<TARGET_FILE_DIR:EliteBeatAgentsRemastered>/assets
    COMMAND ${CMAKE_COMMAND} -E echo "Assets copied successfully."
)

# Set Windows-specific properties
if(WIN32)
    set_target_properties(EliteBeatAgentsRemastered PROPERTIES
        WIN32_EXECUTABLE TRUE
        OUTPUT_NAME "EBAHD"
    )
    
    # Manifest is embedded via resource file (src/EliteBeatAgentsHD.rc)
endif()

# Compiler flags
if(MSVC)
    target_compile_options(EliteBeatAgentsRemastered PRIVATE /W4)
endif()
