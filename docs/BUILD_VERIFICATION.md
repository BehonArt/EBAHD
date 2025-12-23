# Build Verification Checklist

## Before Building
Always check the EXE timestamp before building to establish a baseline:

```powershell
Get-Item "F:\EBAHD\build\bin\Release\EBAHD.exe" | Select-Object FullName, LastWriteTime, Length
```

## After Building
**CRITICAL**: Check the EXE timestamp again after building to verify it was actually updated:

```powershell
Get-Item "F:\EBAHD\build\bin\Release\EBAHD.exe" | Select-Object FullName, LastWriteTime, Length
```

## Verification Steps
1. **Before Build**: Note the `LastWriteTime` timestamp
2. **Run Build**: Execute `cmake --build . --config Release`
3. **After Build**: Verify `LastWriteTime` has changed to a more recent time
4. **If Timestamp Didn't Change**:
   - Check if EBAHD.exe is still running (file locked)
   - Check build output for errors
   - Verify the build actually compiled the changed files
   - Check if the EXE path is correct

## Why This Matters
- Builds can appear to succeed but not update the EXE if:
  - The EXE is locked by a running process
  - Only header files changed (no recompilation needed)
  - Build system cached the output
  - File permissions prevent overwrite

## Quick Check Command
```powershell
# Check if EXE is running (prevents update)
Get-Process -Name "EBAHD" -ErrorAction SilentlyContinue

# Check EXE timestamp
Get-Item "F:\EBAHD\build\bin\Release\EBAHD.exe" | Select-Object LastWriteTime
```




