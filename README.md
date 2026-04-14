# Chrome History to Facebook Marketplace

A Hermes/Sage skill that reads Chrome history through direct SQL, reasons over the browsing trail to identify recurring product interests, and checks Facebook Marketplace for relevant searches and listing links.

## Description

This project contains a reusable skill for turning longer-horizon Chrome shopping history into Marketplace watch queries. It is designed to:
- read Chrome history safely from a copied SQLite database
- infer product families from browsing behavior rather than rigid keyword matching
- search Facebook Marketplace with a logged-in local Chrome profile
- return search URLs and concrete listing URLs
- maintain a watch note and scratchpad so the workflow improves over time with feedback

## Repository contents

- `SKILL.md` — the main skill definition
- `references/extract_chrome_history.py` — helper script that emits raw shopping-like history rows for agent reasoning
- `templates/cron-prompt.md` — self-contained recurring-run prompt
- `templates/scratchpad-template.md` — starter scratchpad for evolving preferences and feedback

## Notes

This repository is sanitized for sharing. It does not include private history exports, cookies, tokens, or account-specific data.
