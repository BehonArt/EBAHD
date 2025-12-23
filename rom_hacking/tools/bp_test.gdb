# Diagnostic script for breakpoint issues
# Usage: gdb-multiarch -q --nx --nh -x bp_test.gdb

set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765

# Sanity check: is the code actually at this address?
x/8i 0x0206a1f8

# Check registers and CPSR to verify processor
info registers
p/x $cpsr

# Try both ARM and Thumb entry points
break *0x0206a1f8
break *0x0206a1f9

# Also break on caller (more reliable)
break *0x02069ffc

continue





