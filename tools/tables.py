"""Remaining record tables of the executable."""
SPEAKER = ['Lenny', 'Batch']                                   # 80081088 stride 13
RESERVED = ['Dad', 'Mom', 'Kappy', 'Benio', 'Cindy', 'Senji', 'Layla', 'Ness', 'Patao']    # 800810a4 stride 13: names the player may not take
GROUP = ['Group 1', 'Group 2', 'Group 3', 'Group 4', 'Group 5']                            # 80080a48 stride 13
TRAINER = ['Batch', 'Kappy', 'Benio', 'Businessman', 'Office Lady', 'Race Maniac', 'Collector', 'Ponytail', 'Playboy', 'Villager', 'Rich Kid',
 'Cheerleader', 'Ex-Hero', 'Sneakers', 'Salaryman', 'Miss Issie', 'Traveler', 'Marie', 'Lowe', 'Izumi', 'Mana', 'Yuma', 'Hostess', 'Retired Boss',
 'Stubborn Man', 'Villain', 'Shadow Boss', 'Leopardskin', 'Granny', 'Taro', 'Rigel', 'Kindergarten', 'Hermit', 'Ness', 'Yotsuoka', 'Spirit',
 'Onozo', 'Miyumiyu', 'Teruteru', 'Urilucina', 'Back Garden', 'Matsunaga', 'Herahera', 'Iwayama', 'Kenji', 'Old Timer', 'Treasure Box']   # 8008a964 stride 13
SKILL = [   # 8008acc4 stride 88: name 13 bytes, 2 data bytes, description 73 bytes
 ('Dash', 'Speed goes up,\nbut Calm goes down.'), ('Turbo', 'Speed goes way up,\nbut Power and Calm go down.'), ('Accelerate', 'Speed goes up a little.'),
 ('Slide In', 'Speed and Calm go up,\nbut Power goes down.'), ('Roll', 'Speed goes up,\nbut Power goes down.'), ('Tenacity', 'Power goes up.'),
 ('Relax', 'Calm goes up.'), ('Rampage', "Speed and Power go up,\nbut you can't swap."), ('Aura', 'Speed, Power and Calm all go up,\nbut Stamina drops.'),
 ('Big Jump', 'Speed goes up and terrain\naptitude becomes ○.'), ('Fly', 'Terrain aptitude becomes ◎.'),
 ('Glide', 'Speed and Calm go up and terrain\naptitude becomes ○.'), ('Gravity', "Both sides' terrain aptitude\nbecomes △."),
 ('Hypnosis', "Lowers the rival's terrain\naptitude by one step."), ('Warp', 'Doubles Speed.'), ('Willpower', 'Running costs no Stamina.'),
 ('Photosynth', 'Restores Stamina.'), ('Spirit', 'Guts goes up one step.'), ('Menace', 'Slows the rival down a lot.'), ('Slow Curse', 'Slows the rival down.'),
 ('Beam', "Lowers the rival's Power."), ('Taunt', "Lowers the rival's Calm."), ('Cataclysm', "Takes away a lot of the rival's\nStamina."),
 ('Pressure', "Drains the rival's Stamina faster."), ('Absorb', "Takes the rival's Stamina\nand adds it to yours."),
 ('Barrier', "Rival Skills have no effect on you."), ('Recover', 'Heals damage taken\nfrom rival Skills.'),
 ('Supersonic', "Cancels the rival's Skill."), ('Paralyze', "Paralyzes the rival:\nit can't do anything."), ('Confuse', "The rival can't swap."),
 ('Seal', "The rival can't use Skills."), ('Loud Noise', "The rival can't use Skills\nor swap."), ('Halt', 'Forces the rival to swap monsters.'),
 ('Sabotage', "Takes the rival's Stamina\nand brings it to a stop."), ('Prayer', "Stamina drops to 0, but the next\nmonster's Stamina goes up.")]
assert len(SKILL) == 35 and all(len(n) <= 12 and len(d) <= 72 for n, d in SKILL)
assert all(len(n) <= 12 for n in TRAINER + SPEAKER + RESERVED + GROUP)
