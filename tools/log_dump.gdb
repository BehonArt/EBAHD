set pagination off
set confirm off

# Adjust port if melonDS GDB stub differs.
target remote 127.0.0.1:9000

# Break once at func_020267a4 entry, then dump the log buffer and resume.
break *0x020267A4
commands
  silent
  printf "Hit func_020267a4; dumping log buffer\\n"
  x/12wx 0x023FE000
  continue
end



