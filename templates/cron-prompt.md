Use the local `wishlist` skill.

Task:
1. Read the indexed vault first to recover any existing wishlist/watchlist note and user preferences around products, brands, budget, ergonomics, style, or dislikes.
2. Read Chrome history through direct SQL using the helper script in this skill over a longer-horizon window, not just the recent few days.
3. Recover multiple product families from the browsing history, not just the most recent category.
4. Read the history rows semantically and decide what Facebook Marketplace queries make sense from the full browsing trail; do not rely on rigid phrase-counting.
5. Create or update both:
   - `Shopping/Wishlist Watch.md`
   - `Shopping/Wishlist Scratchpad.md`
6. In the scratchpad, keep durable learned feedback such as:
   - product families to keep warm
   - categories or false positives to suppress
   - brands to prioritize or ignore
   - budget / condition / local-versus-shipping preferences
   - user corrections from prior runs
7. Using the real Chrome profile already logged into Facebook, open Facebook Marketplace and search for each retained query.
8. For each retained query, capture and deliver:
   - the Marketplace search URL
   - href-based listing URLs for promising listing cards
   - listing titles and visible prices
   - whether the query looked focused or noisy
9. Deliver a concise report that also says what changed in the scratchpad.

Rules:
- Read-only only.
- Do not message, post, comment, or purchase.
- If Browser Use is unavailable or Facebook is not authenticated in the chosen profile, report that clearly.
- Do not invent brands, products, or preferences not grounded in the vault, browser history, or explicit user feedback.
- Prefer direct SQL evidence over loose inference from a single page title.
- Default to a long enough history window that older recurring interests can still surface.
