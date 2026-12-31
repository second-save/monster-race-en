-- versus mode with one controller: both players read pad 1 (the index in the pad reader becomes 0). Code is only cached cold: patch at frame FROM
local ffi = require('ffi')
L.on_frame(function(n) if n == (FROM or 700) then ffi.cast('uint32_t*', PCSX.getMemPtr())[0x59548 / 4] = 0x00008021; L.log('one pad') end end)
