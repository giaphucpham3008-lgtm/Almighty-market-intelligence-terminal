# Market Intelligence Terminal — Free Cloud Edition

A free-first market news monitor for Gold (XAU/USD), WTI/Brent, crypto and US equities. This edition uses **GitHub Actions** to run the collector on a schedule and **GitHub Pages** to host the dashboard. Your Windows PC does not need to stay on.

## What it does

- Checks public RSS sources on a scheduled GitHub Actions run (configured for every 15 minutes).
- Remembers the last 500 collected stories in `docs/data/news.json` so old headlines are not repeatedly alerted.
- Sends new medium/high-impact stories to your Telegram chat.
- Adds a rule-based trader brief with potential catalysts, sentiment, and conditional bullish/bearish scenarios.
- Publishes a static web dashboard through GitHub Pages.
- Includes a catalyst watchlist with official reference links.

## Important limitations

- This is **scheduled monitoring**, not a continuously running process. GitHub says scheduled workflows can be delayed during high load, and a scheduled start is not guaranteed at the exact minute. The schedule is every 15 minutes, but actual delivery may be later.
- RSS publishers can delay, change or remove feeds. This is not a paid institutional newswire and does not guarantee complete breaking-news coverage.
- The free dashboard is public when hosted in a public GitHub repository. Do not put private information in the repository or dashboard.
- Keep the Telegram bot token and chat ID in GitHub Actions Secrets only. Never put them in code, JSON files, commits or screenshots.
- The economic-events section is a reference watchlist, not a live verified calendar with exact upcoming dates, consensus or actual values.
- No live prices or charting are provided. Sentiment/impact labels and bull/bear scenarios are simple headline-based screening, not verified causal analysis or investment advice.
- GitHub may automatically disable scheduled workflows in a public repository after 60 days without repository activity. Check the Actions tab periodically.

## Beginner setup (Windows)

### 1. Create your Telegram bot

1. Open Telegram and search for `@BotFather`.
2. Send `/newbot` and follow the prompts.
3. Copy the bot token. Treat it like a password.
4. Open your new bot and send it `/start`.

### 2. Find your Telegram chat ID

1. In a browser, open this address, replacing `YOUR_TOKEN` with the token from BotFather:
   `https://api.telegram.org/botYOUR_TOKEN/getUpdates`
2. Find the `chat` object for the message you just sent and copy its numeric `id`.
3. Do not share the URL or screenshot because it contains your bot token.

If `result` is empty, send `/start` to your bot again and refresh the page.

### 3. Create a public GitHub repository

1. Create or sign in to your account at https://github.com.
2. Install GitHub Desktop from https://desktop.github.com/ and sign in.
3. Extract this ZIP to a normal folder, for example `C:\MarketIntelligenceCloud`.
4. In GitHub Desktop, choose **File → Add Local Repository** and select that extracted folder. If it says the folder is not a Git repository, choose the option to create a repository there.
5. Name the repository `market-intelligence-terminal`.
6. Choose **Publish repository** and make sure **Keep this code private** is **unchecked**. A public repository is needed for the free hosted Actions runner and public Pages site.
7. Wait for the first publish to finish.

### 4. Add your Telegram secrets

On the repository page in GitHub:

1. Open **Settings → Secrets and variables → Actions**.
2. Select **New repository secret**.
3. Add a secret named `TELEGRAM_BOT_TOKEN` and paste the BotFather token as its value.
4. Add another secret named `TELEGRAM_CHAT_ID` and paste your numeric chat ID as its value.

Do not create a `.env` file for the cloud deployment.

### 5. Enable GitHub Pages

1. Open **Settings → Pages** in your repository.
2. Under **Build and deployment**, set **Source** to **GitHub Actions**.
3. Save if prompted.

### 6. Run the bot once

1. Open the repository's **Actions** tab.
2. Select **Market intelligence collector** on the left.
3. Choose **Run workflow → Run workflow**.
4. Wait for the run to finish with a green check mark. Open the run if you need to inspect logs.
5. The workflow sends Telegram alerts for new medium/high-impact stories it finds. The first run may send several alerts because it is building the initial history.
6. Return to **Settings → Pages**. GitHub will show the dashboard URL when deployment completes. It will look like `https://YOUR-USERNAME.github.io/market-intelligence-terminal/`.

The collector then runs automatically on its 15-minute schedule. The dashboard is a static page and reloads the published data; it does not run a server on your PC.

## Changing alert sensitivity

The workflow currently sends `medium` and `high` impact stories. To send only high-impact alerts, edit `.github/workflows/market-intelligence.yml` and change `ALERT_MIN_IMPACT: medium` to `ALERT_MIN_IMPACT: high`.

## Updating sources and events

- RSS sources: edit `app/feeds.py`.
- Event watchlist: edit `app/events.json`.
- Dashboard appearance: edit `docs/static/style.css` and `docs/index.html`.
- Dashboard rendering: edit `docs/static/app.js`.

After editing, commit and push the changes using GitHub Desktop.

## Project files

- `.github/workflows/market-intelligence.yml` — scheduled cloud job and Pages deployment
- `app/github_runner.py` — one-shot RSS collection and Telegram delivery
- `app/feeds.py` — RSS source list
- `app/analysis.py` — headline impact/sentiment and scenario logic
- `app/telegram.py` — Telegram message delivery
- `docs/index.html` — static dashboard
- `docs/data/news.json` — rolling headline history
- `docs/data/status.json` — feed health
- `docs/data/events.json` — catalyst watchlist

The original local FastAPI edition is retained in `app/main.py`, but it is not required for this cloud setup.
