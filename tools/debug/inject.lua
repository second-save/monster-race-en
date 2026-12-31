-- every script of the current map becomes SCRIPT (hex); examining anything runs it. AT = frames after the start
local ffi = require('ffi')
local done = false
L.on_frame(function(n)
  if n >= (AT or 10) and not done then
    done = true
    local m = ffi.cast('uint8_t*', PCSX.getMemPtr())
    local b = 0xea000; local k = m[b]; local at = 0x1f00
    local j = 0
    for i = 0, k - 1 do
      local o = m[b + 1 + 2 * i] + 256 * m[b + 2 + 2 * i]
      local t = m[b + o]
      if t == 4 or t == 5 then   -- header: 4, object | 5, x y pairs up to the one with bit 7; then no conditions
        local n = 2
        if t == 5 then n = 1; while m[b + o + n] < 128 do n = n + 2 end; n = n + 2 end
        for q = 0, n - 1 do m[b + at + q] = m[b + o + q] end
        m[b + at + n] = 0; m[b + at + n + 1] = 0; j = n + 2
        for h in SCRIPT:gmatch('%x%x') do m[b + at + j] = tonumber(h, 16); j = j + 1 end
        m[b + 1 + 2 * i] = at % 256; m[b + 2 + 2 * i] = math.floor(at / 256); at = at + j
      end
    end
    if POKE then POKE(m) end
    L.log('injected ' .. SCRIPT .. ' over ' .. k .. ' scripts')
  end
end)
