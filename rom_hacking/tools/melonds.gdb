set pagination off
set confirm off
set architecture armv5t
target remote localhost:8765
interrupt
break 0x206a1f8
continue

