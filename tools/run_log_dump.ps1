param(
    [string]$GdbExe = "arm-none-eabi-gdb",
    [int]$Port = 9000,
    [string]$CommandFile = "tools/log_dump.gdb"
)

if (-not (Test-Path $CommandFile)) {
    Write-Error "Missing GDB command file: $CommandFile"
    exit 1
}

$cmd = "$GdbExe --command=$CommandFile"
Write-Host "Launching GDB: $cmd (target remote 127.0.0.1:$Port)"
& $GdbExe "--command=$CommandFile"



