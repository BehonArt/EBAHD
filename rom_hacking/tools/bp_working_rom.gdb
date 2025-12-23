# GDB script for working ROM - break on caller and all call sites
# Usage: gdb-multiarch -q --nx --nh -x bp_working_rom.gdb

set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765

# Verify code is at address
x/8i 0x0206a1f8

# Check registers and CPSR
info registers
p/x $cpsr

# Break on CALLER (more reliable - will hit before any call)
break *0x02069ffc

# Also break on all 4 call sites inside func_02069ffc
break *0x0206a00c
break *0x0206a014
break *0x0206a01c
break *0x0206a02c

# Alternative: break on table lookup
break *0x02057d48

continue




