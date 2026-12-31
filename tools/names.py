"""Fixed-size name tables in the executable, in table order. Used by the build, the line wrapper and the translators."""
TOWN = ['Morrison Town', 'Sue Town', 'Saint City', 'Issie Town', 'Billy Town', 'Gold City', 'Lute Town', 'Rookie Town', 'Dondon City',
        'Wells Town', 'Honest Town', 'Trial Island', 'Paris City']
CUP = ['Morrison Cup', 'Sue Town Cup', 'Greatest Cup', 'Issie Cup', "Billy's Cup", 'Golden Cup', 'Lute Cup', 'Rookie Town Cup',
       'Dondon City Cup', 'Origin Cup', 'Honest Cup', 'Very Best Cup']
ROUND = ['Round 1', 'Round 2', 'Semifinal', 'Final']
MONSTER = """Topps Giratopps Uriran Gumoran Nokonoko Ororo Winryu Watapii Winpii Kraken Sabotente Goraus Kokatosato Oonya Buyoyon Kairolon
Balbarun Clawrunner Mojatto Lesser Cachutopus Kumamy Panpyon Matomatto Maulock Honerus Mogoron Shadow Cappie Mussoo Nejapii Peepen Pentatto
Hinokko Moo Majiron Sharian Hisharian Utchie Ryustal Hanemucha Hanemusasa Nyantora Dokesy Shoozna Rollaroo Icer Umyuck Imomoo Tsubasa Latopom
Mewsii Heeron Milyun Calydos Milyua Ganryu Sheela Pubamos Wanyan Wagyara Bewtatts Camonuts Tsunostar Mogdrill Pupit Foobit Clowder Deathgon
Kaen Nekotama Poopuppy Sazotto Fuwawa Fuwawan Gododon Legyack Googu Devilun Rockun Bewgun Jumokk Seamya Gulf Galeon Hayaten Tedotto Gadrack
Gyamerock Mechadon Megalon Peelii Markitt Kooloo Hawk Usadd Metallet Sahra Juoh Baran Chandler Tictac Goripon Cabbet Morbit Cancan Lusia
Gorombo""".split()
HERO = ['Lenny', 'Batch']
SCRAP = 'A scrap of a machine.\nUseless as it is.'
PART = 'Part of some machine.\nFar too tricky for you to use.'
ITEM = [('Album', 'Holds photos of the monsters\nyou met on your travels.'), ('Go-Go', 'Hold the X button\nto zoom along.'),
 ('Entry Card', 'Entry card for the Morrison Cup.'), ('Cindy Autograph', "Cindy's fans want one badly."),
 ('Member Card', 'Shopping mall membership card.\nShow it to get a present.'), ('Silver Hairpin', 'Issie Cup prize.\nAll the village girls want it.'),
 ('Super NaviNavi', 'A magic navigation system.\nTakes you to any town you like.'), ('Town Map', 'Shows which town you are in now.'),
 ('Gold Cane', "Prize of the Honest Cup\nuntil last year."), ('Pocket Watch', 'Birthday present for the son\nin Rookie Town.'),
 ('Borsalino', "Rookie Town Cup prize.\nA dandy gentleman's hat."), ('Rattle Drum', 'Wells Town cup prize.\nNeeded to get to Honest Town.'),
 ('Right Hand Scrap', SCRAP), ('Left Hand Scrap', SCRAP), ('Right Eye Scrap', SCRAP), ('Left Eye Scrap', SCRAP), ('Wheel Scrap', SCRAP),
 ('Soul Scrap', SCRAP), ('Right Arm Part', PART), ('Left Arm Part', PART), ('Head Part', PART), ('Shell Part', PART),
 ('Caterpillar Part', PART), ('Motor Part', PART), ('Energy Part', PART), ('Catfish Whisker', 'Causes an earthquake\nin a certain place.'),
 ('Tuxedo', "Honest Cup prize.\nA must for any gentleman."), ('Aloha Shirt', "A loud, colorful shirt.\nThe landlord's wife wants it."),
 ('Item', '???'), ('Item', '???'), ('Strawberry', 'A favorite food of monsters.\nRestores 20 Stamina.'),
 ('Banana', 'A favorite food of monsters.\nRestores 60 Stamina.'), ('Melon', 'What monsters love the most.\nRestores 120 Stamina.'),
 ('Lev-L Bugle', "A mysterious bugle.\nRaises a monster's Level by 1."), ('Whirlwind', 'Makes a monster faster.\nRaises Speed by 1.'),
 ('Twister', 'A stronger Whirlwind.\nRaises Speed by 2.'), ('Gale', 'Even stronger than a Twister.\nRaises Speed by 3.'),
 ('Protein', 'Builds monster muscle.\nRaises Power by 1.'), ('Super-tein', 'A stronger Protein.\nRaises Power by 2.'),
 ('Miracle-tein', 'Even stronger than Super-tein.\nRaises Power by 3.'), ('Herb', 'A sweet-smelling herb.\nRaises Calm by 1.'),
 ('Blue Herb', 'A blue herb.\nRaises Calm by 2.'), ('Green Herb', 'A green herb.\nRaises Calm by 3.'),
 ('Sports Drink', 'A drink for monsters.\nRaises max Stamina by 1.'), ('Vitamin Drink', 'A drink for monsters.\nRaises max Stamina by 2.'),
 ('Nutrient Drink', 'A drink for monsters.\nRaises max Stamina by 3.'), ('Power Shower', "A portable shower.\nRestores the team's Stamina by 20."),
 ('Light Shower', "A stronger Power Shower.\nRestores the team's Stamina by 60."), ('Life Shower', "Better than a Light Shower.\nRestores the team's Stamina by 120."),
 ('Mystery Nut', 'Raises Speed, Power, max Stamina\nor Calm.'), ('Rainbow Nut', 'Raises Speed, Power and Calm\nby 1 each.'),
 ('Exchanger', 'Contacts the Monster Ranch\nfrom anywhere.'), ('Name Tag', "Changes a monster's name."),
 ('Topps Horn', 'Give this up instead of a monster\nwhen you lose a bet race.'), ('Evolvium', 'Makes a monster evolve.'), ('Item 55', '???'),
 ('Delivery No.1', 'Contacts the shop from anywhere.'), ('Delivery No.2', 'Contacts the shop from anywhere.'),
 ('Stroll Set', 'Trains your monsters: they gain\nexperience as you walk.'), ('Cheer Set', 'Even monsters that did not race\ngain experience.'),
 ('Mon-Radar', 'Shows which kinds of monsters\ncan be caught here.'), ('Mon-Mon Bell', 'Makes a sound monsters love.\nCalls them to you.'),
 ('Silver Card', 'Items cost a fifth less.'), ('Gold Card', 'Wow! Items cost almost a third less.'), ('Turbo Kit', 'Makes your Roller-Thru Go-Go\neven faster.'),
 ('Dig-Here Doggy', 'Lets you find money.'), ('Bankbook', 'Matures after a while and\nturns into a Payout Book.'), ('Item 67', '???'),
 ('Payout Book', 'A matured Bankbook.\nSell it at a shop for cash.'), ('Vibration OFF', 'Use it to turn vibration ON.'),
 ('Vibration ON', 'Use it to turn vibration OFF.'), ('Pass', 'Show this to enter\nthe Capture Plaza.'),
 ('Red Ticket', 'You need it to go further\nin the Capture Plaza.'), ('Blue Ticket', 'You need it to go further\nin the Capture Plaza.'),
 ('Pep Ball', 'Perks up all the monsters\nwith you.'), ('Ever-Exchanger', 'An Exchanger that never runs out.'),
 ('Jukebox', 'Plays your requests\nanytime, anywhere.')]
LIMITS = [('TOWN', TOWN, 13, 14), ('CUP', CUP, 12, 20), ('ROUND', ROUND, 4, 16), ('MONSTER', MONSTER, 108, 12), ('ITEM', [n for n, _ in ITEM], 77, 16)]
for what, names, count, room in LIMITS:
    assert len(names) == count, (what, len(names))
    assert all(len(n) <= room for n in names), (what, [n for n in names if len(n) > room])
assert all(len(d) <= 72 for _, d in ITEM), [d for _, d in ITEM if len(d) > 72]
# monsters given or met in event scripts: nickname / owner, 6 letters at most ('' = species name)
NICK = {'トプス': '', 'ウリラン': '', 'ノコノコ': '', 'こじろう': 'Kojiro', 'ヘラヘラ': 'Hera', 'ホセ': 'Jose', 'ウイノーナ': 'Winona', 'ロボッチ': 'Robo',
        'ペッパー': 'Pepper', 'たろう': 'Taro', 'だいち': 'Daichi', 'トシユキ': 'Toshi', 'パタさん': 'MrPata', 'キタッチ': 'Kitty', 'ミイタくん': 'Mita',
        'らいた': 'Raita', 'てつや': 'Tetsu', 'おとうさん': 'Dad', 'キャプテン': 'Capt.', 'センジー': 'Senji', 'わるガキ': 'Brat', 'ベッピンさん': 'Beauty',
        'おじいさん': 'Gramps', 'じいさん': 'Gramps', 'せんにん': 'Hermit', 'ロベルト': 'Robert', 'おばあさん': 'Granny', 'おっさん': 'Pops', 'パタオ': 'Patao',
        'ゴリ': 'Gori', 'だんちょう': 'Chief', 'プロデューサ': 'Boss'}
assert all(len(v) <= 6 for v in NICK.values())
