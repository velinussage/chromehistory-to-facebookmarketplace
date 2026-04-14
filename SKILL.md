---
name: wishlist
description: USE WHEN you want Hermes to turn recent Chrome browsing into a product watchlist, store it in your vault, and run repeated Facebook checks for brands or products you were researching. DON'T USE WHEN you need a one-off shopping search, you are not already logged into Facebook in a local Chrome profile, or you want the agent to message sellers or make purchases.
version: 1.0.0
metadata:
  hermes:
    tags: [shopping, wishlist, chrome-history, facebook, marketplace, browser-automation, enzyme]
    related_skills: [browser-use, browser-use-hermes-setup, obsidian]
---

# Wishlist

This skill turns recent Chrome history into a living product-interest watchlist, saves the result into the indexed vault, and uses a logged-in browser session to search Facebook Marketplace for any product family that looks worth watching. The deliverable is not just a summary — it should include concrete Marketplace links for the retained product searches and notable listings.

## What this skill is for

Use it when the user says things like:
- "watch what I’ve been shopping for"
- "build a wishlist from my Chrome history"
- "check Facebook for things I’ve been researching"
- "I was looking at kneeling chairs; keep an eye out"

The intended loop is:
1. read Chrome history with direct SQL over a long enough horizon to catch older recurring interests, not just the last few days
2. identify product families that recur across shopping-like evidence
3. derive candidate Marketplace searches for those families
4. validate those searches in a logged-in Facebook Marketplace session
5. write or update a vault watch note plus a separate scratchpad/preferences note
6. incorporate user feedback about what kinds of products, brands, price bands, or false positives should matter more or less next time
7. deliver a concise report with Marketplace search URLs plus notable listing URLs
8. never message sellers, post, or purchase unless the user explicitly asks

## Hard requirements

- macOS with local Chrome history available
- Chrome history DB discoverable from a local Chrome profile directory
  - for example a default profile history database
  - or another local Chrome profile path
- A local Chrome profile that is already logged into Facebook
- Enzyme indexing available for the personal vault
- Browser Use CLI installed if you want a repeatable logged-in browser workflow from terminal/cron

## Important constraints

- Read Chrome history by copying the SQLite DB first; Chrome often locks the live DB.
- Do not rely on ephemeral browser sessions for Facebook logins; use the real Chrome profile.
- Default to read-only monitoring. Do not message sellers, comment, post, or buy anything unless the user explicitly asks.
- Treat Facebook results as leads to summarize, not as automatically trusted recommendations.

## Workflow

### 1. Orient to the vault first

Start from the indexed vault, not raw grep. Use the user’s request as the initial query, then use follow-up semantic retrieval to find any existing shopping, product, furniture, ergonomics, or wishlist notes.

What to look for:
- existing wishlist or shopping notes
- prior mentions of a category like kneeling chairs
- brand names already preferred or rejected
- price sensitivity, ergonomic goals, or style constraints in the user’s own words

### 2. Extract product interests from Chrome history

Use SQL against the copied Chrome history DB first. Do not start by key-phrase matching your way to a watchlist.

Read from the actual Chrome history schema:
- `urls.url`
- `urls.title`
- `urls.visit_count`
- `urls.typed_count`
- `urls.last_visit_time`
- `visits.visit_time`
- `visits.transition`
- `visits.visit_duration`

Interpretation rule:
- the helper script should only surface raw shopping-like evidence rows from history
- the agent should read those rows and determine what Marketplace searches make sense
- a single page title is not enough
- promote a candidate when the browsing trail forms a coherent product or product-family story across multiple source types

What a coherent story looks like:
- official product pages
- Marketplace searches or listings
- review / YouTube pages
- discussion pages
- repeated revisits or adjacent comparison shopping

Strong signals:
- repeated product families or model names across different surfaces
- evidence that the user moved from research into resale/used-market hunting
- multiple related pages that converge on the same shopping intent even if the exact wording differs

Weak signals to discard or down-rank:
- generic category terms on their own (`chair`, `couch`, `desk`)
- generic home pages
- account pages
- unrelated work tabs
- one-off broad searches with no supporting research trail

Use the helper script in `references/extract_chrome_history.py` to surface raw rows, then let the agent reason over them.

Default lookback guidance:
- start wider than a week
- a good default is 60 to 180 days depending on browsing volume
- narrow only after the user says they want fresher / trendier results

Example:

```bash
python3 ~/.hermes/skills/browser-automation/wishlist/references/extract_chrome_history.py \
  --profile Default \
  --hours 2160 \
  --limit 1200
```

### 3. Normalize into a watchlist

Turn the extracted history into a compact watchlist with fields like:
- entity family
- candidate Marketplace queries
- brands
- products/models
- evidence URLs/titles
- source-type coverage
- last seen timestamp
- confidence
- notes

Important:
- do not freeze the watchlist to one exact query string too early
- do not derive the watchlist from rigid phrase-counting alone
- read the browsing trail as a sequence of decisions: what the user researched, compared, reviewed, and then tried to find used
- support multiple families at once; do not overfit the whole watchlist to whatever category was discussed most recently

For example, one run may legitimately recover more than one active family, such as:
- a couch/sectional family from repeated Sundays / Movie Night / cloud-couch research
- an ergonomic-seating family from repeated Varier / Balans / Capisco research

The retained Marketplace searches should be the agent’s best compact expression of that trail, not just the most frequent literal string in history.

Do not invent brands. Only include what appears in history or the user’s notes.

### 4. Write or update the vault notes

Create or update two notes such as:
- `Shopping/Wishlist Watch.md`
- `Shopping/Wishlist Scratchpad.md`

Use them differently:

`Wishlist Watch.md`
- current retained product families
- current retained Marketplace searches
- current promising listing URLs
- recent run summaries

`Wishlist Scratchpad.md`
- user feedback about what is or is not worth tracking
- learned preferences (for example brands to prioritize, categories to suppress, acceptable price bands, condition preferences, local-versus-shipping preferences)
- corrections from prior runs
- parking lot of older interests that may still be worth revisiting later
- notes about false positives the agent should avoid in future runs

Recommended structure:

```md
# Wishlist Scratchpad

## Preference signals
- Prefer ...
- Ignore ...
- Price sensitivity ...

## Product families to keep warm
- ...

## False positives to suppress
- ...

## Feedback from recent runs
- 2026-04-13 — user said ...
```

Keep both notes concise so they remain useful for semantic retrieval later.

### 5. Run Facebook checks in a logged-in browser

For authenticated Facebook browsing, prefer Browser Use with the real Chrome profile.

If Browser Use is not installed, set it up first using the Browser Use setup skill.

Typical pattern:

```bash
browser-use --profile "Default" open https://www.facebook.com/marketplace/
browser-use state
```

Verified behavior in this environment:
- Browser Use can open logged-in Facebook Marketplace with the local Chrome profile
- it can see the Marketplace search box, location, filters, and listing cards
- it can submit searches and read the result grid

Then for each watchlist candidate:
1. search Marketplace
2. inspect whether the results are actually relevant
3. keep query variants that produce focused product results
4. collect the Marketplace search URL plus the hrefs of promising listing cards
5. drop query variants that are too broad or noisy

In this environment, Browser Use can read listing-card `href` attributes from result links, so the workflow can include concrete listing URLs in the report instead of only human-readable titles.

Marketplace validation rule:
- broad brand-only searches can drift into unrelated inventory
- model/family queries often perform better
- only keep a query in the recurring watchlist if the live Marketplace results are relevant enough to monitor repeatedly

Also optionally search the main Facebook search surface for brand/product mentions, then capture a short summary back into the vault note.

Always re-run page-state inspection after actions because element indices can shift.

### 6. Summarize, don’t transact

The default deliverable is a concise summary with links:
- what product families were checked
- which Marketplace search URLs were retained for monitoring
- notable listing URLs for promising results
- listing titles, prices, and rough quality when visible
- whether each retained query looked focused or noisy
- what older interests were still considered relevant because of the longer history window
- what was learned or updated in the scratchpad for future runs
- next follow-up search to run later

## Scheduling 3 times per day

Attach this skill to a cron job after the skill is reviewed and Browser Use is working.

Suggested local schedule:

```text
0 9,13,18 * * *
```

Example cron prompt shape:
- load this skill
- read longer-horizon Chrome-history interests
- update the wishlist watch note and scratchpad note
- check Facebook for the active watchlist
- write a concise summary with Marketplace search URLs, listing URLs, and scratchpad updates to the origin chat or local target
- never message, post, or purchase

See `templates/cron-prompt.md`.

## Verification checklist

Before calling the workflow complete, verify:
- Chrome history path exists
- direct SQL against the copied history DB covers a sufficiently long horizon for the user's use case
- the watchlist contains entity families plus validated query variants, not just one brittle keyword guess
- the wishlist watch note was created or updated
- the scratchpad/preferences note was created or updated
- Facebook opened in the real Chrome profile, not a blank anonymous session
- Marketplace searches returned relevant listings for the retained query variants
- broad/noisy queries were removed from the recurring watchlist
- the final summary names the retained query variants, why they were kept, and what changed in the scratchpad

## Pitfalls

- `browser-use: command not found` means Browser Use CLI is not on the non-interactive shell `PATH` yet; in this environment it resolved via `~/.browser-use-env/bin/browser-use`, so verify with a login shell before assuming the tool is absent.
- Live Chrome SQLite files can be locked; always copy the DB first.
- Cron runs in a fresh session, so the prompt must be self-contained.
- If the lookback window is too short, the watcher will overfit to whatever was researched most recently and miss older personal interests that still matter.
- If Facebook auth is missing in the selected Chrome profile, the run will degrade to anonymous browsing and is not valid for this workflow.
- Avoid overfitting from one noisy tab title; require repeated evidence or a clearly product-specific page before adding a watchlist item.
- Broad brand-only Marketplace searches can be misleading. Validate the query live before scheduling it.
- Search quality matters more than search literalness: do not keep an exact term just because it appeared once in history if a nearby model/family query performs better on Marketplace.
- Naive history clustering can merge unrelated shopping families if they share generic furniture words. Keep multiple product families separate and prefer the clean family labels (for example a Sundays/Movie Night sofa family versus an ergonomic-chair family) over one blended mega-cluster.
- Do not promote raw listing-title phrases or location phrases into recurring searches just because they repeat. Phrases like a specific seller title or place name can look frequent in history but are poor long-term watch queries.
- Browser Use can read listing-card `href` attributes from Marketplace result cards. Use that to include concrete listing URLs in the report, not just titles and prices.

## Safe default behavior

Unless the user explicitly says otherwise, this skill is read-only and should only:
- inspect history
- infer interests
- update the vault note
- browse Facebook
- report findings

No messages. No posting. No purchases.
