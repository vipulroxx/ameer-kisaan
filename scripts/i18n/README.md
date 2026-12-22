# Adding a language

No tool can promise a perfect translation, and wrong farming advice can hurt someone. So a language goes
live only when **a native speaker has approved every line** and every number, dose, phone number, link and
`{placeholder}` still matches the original.

1. `node scripts/i18n/pack.js sheet bn` writes `translations/bn.csv`. It opens in Google Sheets or Excel.
2. The speaker fills in `translation`, and writes their name (or initials) in `approved_by` on each line they are sure
   of. A machine draft may be pasted in first, but only a person fills in `approved_by`. `translations/` and the
   repository are public, so use initials if they prefer.
3. `node scripts/i18n/pack.js build bn` lists every line that is not ready, or writes `public/lang/bn.json`.
4. Set `live: true` for the language in `src/Components/i18n/languages.js`.

When the app's own text changes, that line's id changes too: farmers see Hindi (or English) for it, never an
outdated translation, until the speaker approves the new line. Run `sheet` again to see what is new.

`node scripts/i18n/check.js` runs the same checks on the app's own Hindi.

Not covered yet: Kisaan AI's replies, the videos and the API's error messages stay in Hindi or English, and Urdu
needs right-to-left styling before it can go live.
