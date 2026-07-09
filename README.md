# CrowdWisdomTrading — Hermes Marketing Agent Team

A backend marketing-automation project built on **Hermes Agent** (Nous Research's
skill-driven agent framework) + **Obsidian** as the shared knowledge base, wired to
**OpenRouter** for LLM calls and **Apify** for data scraping.

## Why it's built this way

Hermes is not a Python class library you `import` and orchestrate yourself (like
CrewAI/LangGraph). It's a CLI agent whose behavior is composed from:

- **Skills** — Markdown files (`SKILL.md`) that teach the agent a repeatable
  procedure. Each is invoked with `/skill-name` and can call out to Python
  scripts/tools.
- **Profiles** — isolated agent instances, each with its own model, skill set,
  and memory. This is how we get "multiple agents" out of one Hermes install.
- **A shared Obsidian vault** — the coordination layer. Every agent reads/writes
  plain Markdown here, so a human can open the vault and see exactly what the
  team knows and has done.
- **The gateway** — exposes the whole thing over Telegram (and others) so you
  chat with the agent team instead of using the CLI.

So "the Hermes marketing agents team" = one Hermes install, **4 profiles**
(one per agent brief in the PDF), **7 skills**, one shared vault, one Kanban
board, wired to OpenRouter + Apify.

## Repo layout

```
cwt-hermes-marketing/
├── hermes/
│   ├── profiles.yaml         # 4 agent profiles (manager, ads, influencer, calendar)
│   └── skill-bundles/
│       └── marketing-team.yaml
├── skills/                   # symlink these into ~/.hermes/skills/
│   ├── marketing-manager/SKILL.md
│   ├── competitor-research/SKILL.md
│   ├── ads-manager/SKILL.md
│   ├── ad-pain-extractor/SKILL.md
│   ├── ad-script-writer/SKILL.md
│   ├── influencer-outreach/SKILL.md
│   └── content-calendar/SKILL.md      # "Your idea!!" slot
├── scripts/                  # the actual Python tool code skills call into
│   ├── apify_meta_ads_scraper.py
│   ├── apify_influencer_finder.py
│   ├── extract_ad_concepts.py
│   ├── generate_ad_script.py
│   ├── cold_outreach_drafter.py
│   ├── content_calendar.py
│   ├── kanban_utils.py
│   └── llm_client.py          # OpenRouter wrapper used by every script
├── vault/                     # the Obsidian vault (point Obsidian at this folder)
│   ├── Kanban/Marketing-Board.md
│   ├── Agents/*.md             # agent "identity" notes
│   ├── Ads/                    # winning ads + generated scripts land here
│   ├── Influencers/             # influencer profiles + outreach drafts
│   └── Reports/                 # md output required by the submission
├── data/                      # raw JSON dumps (ads.json, influencers.json)
├── .env.example
└── requirements.txt
```

## Setup (5-7 day timeline version)

```bash
# 1. Install Hermes
curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash
hermes setup

# 2. Point Hermes at OpenRouter
hermes model            # choose "OpenRouter", paste your OPENROUTER_API_KEY

# 3. Install project deps (for the Python tool scripts the skills call)
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env    # fill in APIFY_TOKEN, OPENROUTER_API_KEY, TELEGRAM_BOT_TOKEN

# 4. Wire the skills into Hermes
ln -s "$(pwd)/skills/"* ~/.hermes/skills/

# 5. Load the 4 profiles
hermes profile create --from hermes/profiles.yaml

# 6. Open the vault in Obsidian
#    Obsidian -> Open folder as vault -> select ./vault
#    Install the community "Kanban" plugin, open vault/Kanban/Marketing-Board.md

# 7. Start the Telegram gateway (per evaluation criteria)
hermes gateway   # then message your bot: /marketing-manager, /ads-manager, etc.
```

## How each PDF requirement maps to a file

| PDF requirement | Implementation |
|---|---|
| 1a. Marketing strategy manager | `skills/marketing-manager/SKILL.md` |
| 1b. Competitor research | `skills/competitor-research/SKILL.md` |
| 2a. Find & rank winning ads (Apify, last 30 days, JSON) | `skills/ads-manager/SKILL.md` → `scripts/apify_meta_ads_scraper.py` → `data/ads_ranked.json` |
| 2b. Extract pain/marketing concepts | `skills/ad-pain-extractor/SKILL.md` → `scripts/extract_ad_concepts.py` |
| 2c. Generate new ad script from pain + our data | `skills/ad-script-writer/SKILL.md` → `scripts/generate_ad_script.py` |
| 3a. Find >200K-sub retail-trading influencers | `skills/influencer-outreach/SKILL.md` → `scripts/apify_influencer_finder.py` → `data/influencers.json` |
| 3b. Personalized cold outreach draft | `scripts/cold_outreach_drafter.py` |
| 4. "Your idea" | `skills/content-calendar/SKILL.md` — turns validated ad concepts into a 30-day content calendar, written to the vault and a Kanban lane |
| Kanban | `vault/Kanban/Marketing-Board.md` (Obsidian Kanban plugin), updated by `scripts/kanban_utils.py` after every skill run |
| Loops + skills | Each skill's SKILL.md ends with a checklist loop (see "Loop" section in each file) that re-invokes itself until its Kanban card reaches "Done" |
| Telegram | `hermes gateway` — no extra code needed, it's a first-class Hermes transport |
| Deliverables | video: screen-record the Kanban board moving + Telegram exchange. MD output: `vault/Reports/*.md`, generated automatically by each skill's last step |

## Data sources handling

The YouTube URLs in the brief are treated as **seed examples** for the
"ad script based on pain + our data" step (2c) — `generate_ad_script.py`
pulls their transcripts (via `youtube_transcript_api`, no API key needed) as
raw creative reference material, never reproduced verbatim, only mined for
themes/structure.

## Submission checklist (from the brief)

- [ ] GitHub/GitLab repo link
- [ ] Apify tokens used (so Gilad can rerun) — **do not commit real tokens**;
      send them separately in the submission email, keep `.env` out of git
- [ ] Screen-recording video of the Kanban board + a Telegram conversation
- [ ] `vault/Reports/*.md` outputs of each agent
