# Free production hosting

Ameer Kisaan runs in production on free tiers that need **no payment card**:

| Part | Service | Free allowance (checked Nov 2026) |
|---|---|---|
| Web app + API (one service, one origin) | [Render](https://render.com) free web service | 750 instance-hours/month, 5 GB bandwidth/month, 512 MB RAM |
| Database | [Supabase](https://supabase.com) Postgres | 500 MB |
| Report photos | Supabase Storage (S3 protocol) | 1 GB |
| Kisaan AI answers | [Groq](https://console.groq.com) (OpenAI-compatible) | per-model daily request caps |
| Knowledge-base search embeddings | [Google AI Studio](https://aistudio.google.com) Gemini embeddings | per-minute/day caps |

Free terms change; check each provider's pricing page.

## Zero-cost rules (must stay ₹0)

Ameer Kisaan must never cost money. Free plans cannot bill you without a payment card, and when a
free limit runs out the affected part **pauses until it resets**; it never charges you. Keep it that way:

1. **Never add a payment card or billing** to Render, Supabase, Groq, Google AI Studio / Google Cloud,
   Firebase (stay on Spark) or GitHub. A card is what turns limits into bills.
2. **Never apply `infra/terraform`.** That AWS stack costs about $130-180/month. It refuses to plan or apply
   unless `accept_aws_charges = true`, and the AWS deploy workflow has been removed.
3. **Keep the GitHub repositories public.** Actions minutes are free only for public repos. Every workflow
   skips itself on a private repo, so making one private stops CI rather than billing it.
4. **One free Render service only.** The 750 free hours a month are shared across all free services, and this
   one uses about 744 when kept awake.
5. **Keep the app non-commercial.** Open-Meteo's free weather API is for non-commercial use.

The application enforces the AI limits itself: `AI_DAILY_CHAT_REQUESTS` (900), `AI_DAILY_CHAT_TOKENS`
(180,000) and `AI_DAILY_EMBED_REQUESTS` (900) cap calls to Groq and Gemini per UTC day, below their free
quotas. `AI_DAILY_TRANSLATE_REQUESTS` (200) is a smaller cap inside the chat one for translating saved chats, so that
new questions always have room; each message is translated once and kept. Past a cap, Kisaan AI tells farmers it is back tomorrow after 5:30 AM India time, and no request is
sent. So even a card added by mistake could not raise AI usage beyond the free allowance.

Kisaan AI's web tools are free and need no key: Wikipedia search and the Open-Meteo district forecast. A
broader web search through Tavily is optional. To turn it on, set `WEB_SEARCH_API_KEY` to a free Tavily key
(1,000 searches a month, no card). `AI_DAILY_WEB_REQUESTS` (30) keeps usage below that. Leave the key unset to
stay on Wikipedia only, and set `AI_WEB_TOOLS=false` to switch every web tool off.

Bandwidth is the limit to watch: Render's free 5 GB covers a few thousand visits. The heaviest
downloads are the videos. The landing-page demo (~1.1 MB) loads only when someone presses play. The page video
guides (`public/videos/tutorials/`, ~1 MB each) open once per person and can be skipped, so a new farmer who opens all
12 screens uses up to 11 MB: 5 GB covers roughly 450 such farmers a month. Keep each guide under ~1.5 MB.

## How it fits together

- `Dockerfile.render` builds the React app and bundles it with the FastAPI API. The API serves the web
  app (`STATIC_DIR`) with the same security headers as `deploy/security-headers.conf`, so the browser and
  API share one origin and the `SameSite=Strict` refresh cookie works.
- With `DATABASE_URL` set, the API stores its tables in Postgres through `app/db/pgtable.py`, a
  DynamoDB-compatible layer. Route code is unchanged. The test suite runs against both backends, and
  `tests/test_pgtable.py` checks the two give identical results.
- `PHOTO_URL_MODE=proxy` serves private report photos through short-lived HMAC-signed links from the
  API, so any S3-compatible bucket works.
- Keep-awake: GitHub runs scheduled workflows far less often than asked (every few hours, not every 5
  minutes), so the reliable pinger is Supabase itself. Run once in the Supabase SQL Editor:
  `create extension if not exists pg_cron; create extension if not exists pg_net;
  select cron.schedule('keep-render-awake', '*/5 * * * *', $$ select net.http_get('https://ameer-kisaan.onrender.com/health/ready', timeout_milliseconds := 60000) $$);`
  Both extensions are included in the free plan.
- `.github/workflows/keepalive.yml` also pings `/health/ready` every 5 minutes. That keeps Render from
  sleeping (it sleeps after 15 idle minutes) and Supabase from pausing (it pauses after 7 idle days).
  It needs the repository variable `PRODUCTION_URL`. GitHub disables scheduled workflows after 60 days
  without repository activity; re-enable it in the Actions tab if that happens.

The AWS stack in `infra/terraform` is kept for reference only. It is paid (about $130-180/month) and is locked behind `accept_aws_charges`.

## Deploy

1. Create the four free accounts and fill in `~/.config/ameer-kisaan/prod.env` (Supabase database URL
   and S3 keys, Groq key, Gemini key, Render API key).
2. Create the Render web service from `render.yaml` (Blueprint), or with the Render API using the same
   settings, and set the `sync: false` variables. Generate `FIELD_ENCRYPTION_KEY` once with
   `python3 -c "import os,base64;print(base64.b64encode(os.urandom(32)).decode())"` and keep it. (Aadhaar
   and PAN are no longer collected; any stored by older versions are erased at startup.)
3. Create the private bucket `ameer-kisaan-uploads` in Supabase Storage.
4. Every push to `main` redeploys automatically.

## Continue with Google (optional, free)

The button appears once both keys are set. It needs no billing account and no payment card.

1. In [Google Cloud Console](https://console.cloud.google.com/auth/overview), create a project and fill in the consent
   screen: External, app name, your email. Add only the `openid`, `email` and `profile` scopes, then publish the app.
2. Create an OAuth client of type **Web application** with this authorised redirect URI:
   `https://ameer-kisaan.onrender.com/api/v1/auth/google/callback`
3. In Render → Environment, set `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET`.

`CORS_ORIGINS` must start with the site's own address, because Google sends people back there. When someone uses
Google with an email that already has a password account, that password stops working and other devices are signed
out: sign-up does not verify emails, so this keeps the account with the email's real owner. It also rescues people
who forgot their password.

## Client IP behind Render

Rate limits and audit logs need the visitor's real IP. On Render, Cloudflare sets `CF-Connecting-IP` and rejects
requests that try to forge it, while `X-Forwarded-For` keeps whatever the client sent. So production uses
`CLIENT_IP_HEADER=cf-connecting-ip`. This was verified by sending forged headers to the live service.

## Limits to know

- One small instance (less than 1 CPU, 512 MB). Fine for a launch, but slows down under heavy concurrent use.
- Groq and Gemini free tiers cap requests per minute and per day. Past the cap, Kisaan AI answers
  "temporarily unavailable" until the window resets; the rest of the app is unaffected.
- On the Gemini free tier, Google may use requests (knowledge-base text and farmers' questions, which
  are embedded for search) to improve its products. Switch to a paid key to opt out.

## Daily admin report

Admins see a live report under **Admin → Daily report**: users, activity, Kisaan AI topics and gaps,
crops and acres, expected harvest value and profit, stock, problem reports, Chaupal and the free-plan
limits. Counts only: no names, emails or phone numbers. Rough yields, prices and costs used for the
profit estimate live in `src/Backend/app/services/economics.py`.

The server saves each day's report by itself (shortly after midnight IST, kept awake by the
keep-alive job), so the trend table, past days and the "report ready" card on Today need no setup.

Optional morning email: `.github/workflows/daily-report.yml` can email a summary at 07:00 IST.
It needs:

1. A random token: `python3 -c "import secrets;print(secrets.token_urlsafe(32))"`
2. Render → ameer-kisaan → Environment → `INSIGHTS_CRON_TOKEN` = that token.
3. GitHub → repo Settings → Secrets and variables → Actions → secret `INSIGHTS_CRON_TOKEN` = the same token.
4. Secrets `REPORT_GMAIL_USER` (your Gmail address), `REPORT_GMAIL_APP_PASSWORD`
   (Google Account → Security → 2-Step Verification → App passwords) and optionally `REPORT_TO`.
5. Test it: Actions → Daily admin report → Run workflow.

The repository is public, so the job never prints report numbers to its log.
