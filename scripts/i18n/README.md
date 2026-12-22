# Adding a language

No tool can promise a perfect translation, and wrong farming advice can hurt someone. A language goes live only when
**every line is translated and signed** and every number, dose, phone number, link and `{placeholder}` still matches
the original. A native speaker signing is best. If AI wrote and re-checked it, `approved_by` says `AI` and the language is
marked `checkedBy: 'ai'` in `languages.js`, so Settings tells farmers. Bengali is in that state now.

1. `node scripts/i18n/pack.js sheet bn` writes `translations/bn.csv`. It opens in Google Sheets or Excel.
2. The speaker fills in `translation`, and writes their name (or initials) in `approved_by` on each line they are sure
   of. A speaker who corrects an AI line replaces `AI` with their own name. `translations/` and the
   repository are public, so use initials if they prefer.
3. `node scripts/i18n/pack.js build bn` lists every line that is not ready, or writes `public/lang/bn.json` and
   `src/Backend/app/lang/bn.json` (Kisaan AI's own texts).
4. Set `live: true` for the language in `src/Components/i18n/languages.js`.

When the app's own text changes, that line's id changes too: farmers see Hindi (or English) for it, never an
outdated translation, until the speaker approves the new line. Run `sheet` again to see what is new.

`node scripts/i18n/check.js` runs the same checks on the app's own Hindi.

For Kisaan AI to answer and translate chats in it, add it to `src/Backend/app/ai/languages.py` and set `ai: true`; until then it
answers in the fallback language. Videos: `scripts/tutorials/README.md` and `video: true`. Some API error messages stay in English. Urdu
needs right-to-left styling before it can go live.
