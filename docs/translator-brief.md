# Translator brief: Monster Race (PS1, Koei 1998)
A light, funny children's RPG: a boy catches monsters, trains them and wins racing cups in every town to become champion, tangled up with two pop idols and
some silly rivals. Translate your batch into natural, lively English for a fan patch. Do the translation yourself: no scripts that translate, no subagents.

Read `glossary.md` and `tools/names.py` (names behind the codes) first. They are binding. Don't edit them.

Input `work/tl/BATCH.tsv`: `id<TAB>where<TAB>Japanese`. `where` is map + A/B (which hero hears it) + line number: neighbours on one map belong together. ` / ` is a line break.
Output `script/tl/BATCH.tsv`: `id<TAB>English`, every id once, same order, written with the Write/Edit tool (large batches: several files' worth of text in chunks is fine as long as the
final file is complete). Then run `.venv/bin/python tools/wrap.py check BATCH` from the repo root and fix everything until it prints OK.

Rules
- Don't write line breaks: the build wraps to a 250 px (about 42 characters) x 2-line box and adds pages. Keep `{p}` (new page) where a beat or punch line matters; you may drop or add
  `{p}`. `{g}` stays at the very end exactly when the Japanese has it. Lines without `{g}` lead into a yes/no choice or menu: end them on the question.
- Copy every other code exactly as often as the Japanese has it ({h0}, {i5}, {e52}...). No "a/an" clash or suffix glued to a code; `{c2}` already is the full name "Saint City".
- Drop honorifics. Keep who is speaking audible (old men, kids, tough guys, show-offs, rural folk), keep jokes funny, adapt puns.
- Be complete and faithful; don't add facts. Aim for about the length of a spoken line, not longer.
- Characters allowed: ASCII without `%` `$` `@` `<` `[` `_`, plus é … ♪ ★ ♥ × ○. Use `...` freely.
- System messages (`sys`): short, clear game English, consistent ("Which monster?", "Is that OK?").
Lines that hold only leftover labels (e.g. 風来坊１９) are unused: translate plainly.

Report only: line count, new recurring names you chose (jp -> en), and doubts. Keep it under 150 words.
