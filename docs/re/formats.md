# Formats
- Event block (EVENT.BIN, 246): 12 u32 header, 6 sections; 0 tileset (palette 0, 768x252 8bpp at 0x600), 1/2/4 scripts, 3/5 text.
- Script: trigger, flags, opcodes at jump table 0x8008082c; bit 7 ends the script. Useful: 07 item 01 give; 10 name entry; 11 n street track; 12/13 n wild race;
  14 n cup race (cup*4+round); 15 mix; 16 n items shop (key items have price 0 and crash the division); 18 ranch; 19 inn; 1a map x y dir warp;
  1c species name[6] level owner[6] give monster; 1e n encyclopedia page; 2d n staff card (0c The End); 33 change hero.
- State: 0x800ac728 (album bits +4, +0x12), 0x800ac950 (money/10 u16 +0x12, items +0x77, flag 0x80 at +0x76 opens the album).
- PARTS.BIN 4bpp labels, sprite table 0x80082778. RACE.BIN: versus names 0x0, cup sheets 0x30800+n*0x10800 (sprite rects at +0x10400). OPENGRP/BACKCG title and menu backdrops.
- "The End": 112x24 4bpp in the executable at 0x800802ac.
