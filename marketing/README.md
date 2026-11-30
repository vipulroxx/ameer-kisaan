# Marketing Ameer Kisaan for ₹0

Everything in this folder costs nothing. Spend comes only from things you choose to buy, and this plan
buys none of them.

| File | What it is |
|---|---|
| `flyer-hindi.html` | A4 Hindi flyer with a QR code. Open it in Chrome, press Ctrl/Cmd+P, then "Save as PDF" or print. |
| `qr-ameer-kisaan.svg` | QR code for https://ameer-kisaan.onrender.com/ |
| `whatsapp-messages.md` | Intro post, weekly tip, weather alert, scheme reminder and share request, all in Hindi |
| `outreach-letters.md` | Letters for KVKs, Birsa Agricultural University, JSLPS, FPOs and CSCs, plus pointers to the press |
| `press-release-hindi.md` | Hindi press release for the district desks of local papers |
| `video-scripts.md` | Five 30-45 second Shorts/Reels scripts |
| `pilot-tracker.csv` | One row per farmer you onboard. Open it in Google Sheets (free). |

## What changed in the app

- The landing page now opens **in Hindi** and remembers each visitor's language choice.
- New **"होम स्क्रीन पर जोड़ें"** (add to home screen) button. It uses the browser's install prompt where
  there is one, and shows step-by-step Hindi instructions where there isn't.
- New **"WhatsApp पर भेजें"** button. It uses WhatsApp's free `wa.me` share link, so there's no API and no cost.
- The app icon was the default React logo. It's now the Ameer Kisaan wheat logo, and the installed app's
  name is "अमीर किसान".
- WhatsApp/Facebook link previews (Open Graph tags) now show a Hindi title, a description and the logo.

## The plan, in order

**Weeks 1-2: one village, by hand.** Choose one village or one FPO. Onboard 10-20 farmers yourself, watch
them use the app, and record each one in `pilot-tracker.csv`. Fix whatever confuses them before you go wider.

**Weeks 2-4: borrow trust.** Send the KVK and JSLPS letters. Ask the local KVK for a 10-minute slot in a
training session. Bring printed flyers and help people install the app there and then.

**Every week: WhatsApp.** Post one useful tip (template 2) to the groups you're in, and start a free
WhatsApp Channel.

**Month 2: content and press.** Film videos 1, 2 and 5 from `video-scripts.md`. Once the pilot has real
farmers who agree to be quoted, send the press release.

**Goal for the first 50 users:** people still using it in week 4, not just sign-ups.
`used_week_4` in the tracker is the number that matters.

## ₹0 guardrails (read before you scale)

These free limits are what make sure the app **can't bill you**. When a limit runs out, that part pauses;
it never charges you. Growth means you'll reach these limits sooner, so know them:

| Limit | What happens when you reach it | What to do |
|---|---|---|
| Render free bandwidth, **5 GB/month** (a few thousand visits) | The site pauses until next month | Upload the two landing videos to YouTube (see `video-scripts.md`). They're the heaviest files. |
| Kisaan AI, **900 chats/day** (`AI_DAILY_CHAT_REQUESTS`) | Kisaan AI says "back tomorrow after 5:30 AM" | Nothing. That's the safety cap working as designed. |
| Render free instance sleeps when idle | The first open takes ~1 minute | The keep-awake pinger in `DEPLOY.md` handles this |

Things that **would** cost money, so don't do them:
- Adding a payment card to Render, Supabase, Groq, Google/Firebase or GitHub (see `DEPLOY.md`)
- **SMS / phone-OTP login.** Every SMS provider charges per message, and Firebase phone auth needs the paid
  Blaze plan. Email login stays for now.
- The Play Store ($25 one-time developer fee). The home-screen install does the same job for free.
- Paid ads, boosted posts, the WhatsApp Business API, bulk-SMS or bulk-WhatsApp senders
- Paid tiers of editing tools (CapCut Pro, Canva Pro)
- Making the app commercial (Open-Meteo's free weather is for non-commercial use only)

Printing flyers is the one real-world cost. Ask the KVK, JSLPS or FPO office to print them, since they
usually have a printer, or show the QR code on your phone instead.
