#!/usr/bin/env python3
import argparse
import datetime as dt
import os
from pathlib import Path
import re
import shutil
import sqlite3
import sys
import tempfile
from urllib.parse import parse_qs, unquote, urlparse

EPOCH_OFFSET = 11644473600
NOISE_HINTS = {
    'zillow.', 'realtor.', 'redfin.', 'apartments.', 'homes for sale', 'real estate', 'sxyprn.com'
}
SHOPPING_SURFACES = {
    'facebook.com/marketplace', 'craigslist.org/search', 'ebay.com', 'etsy.com', 'amazon.', 'shop.app'
}
PRODUCT_SURFACES = {
    'sundays-company.com', 'sundays-company.ca', 'varierchairs.com', 'lovesac.com', 'sixpenny.com',
    'roomandboard.com', 'authenteak.com', 'serwalloutdoor.com'
}
QUERY_KEYS = ['q', 'query', 'search', 'search_query', 'k', 'keyword']


def chrome_history_path(profile: str) -> Path:
    return Path.home() / 'Library/Application Support/Google/Chrome' / profile / 'History'


def copy_db(src: Path) -> str:
    fd, tmp = tempfile.mkstemp(suffix='.sqlite')
    os.close(fd)
    shutil.copy2(src, tmp)
    return tmp


def chrome_ts_to_dt(value: int) -> str:
    return dt.datetime.fromtimestamp(value / 1_000_000 - EPOCH_OFFSET).strftime('%Y-%m-%d %H:%M:%S')


def clean(text: str) -> str:
    return re.sub(r'\s+', ' ', text or '').strip()


def contains_noise(text: str) -> bool:
    lowered = (text or '').lower()
    return any(h in lowered for h in NOISE_HINTS)


def source_type(url: str) -> str:
    lowered = url.lower()
    if 'facebook.com/marketplace/item/' in lowered or 'facebook.com/share/' in lowered:
        return 'marketplace_listing'
    if 'facebook.com/marketplace/' in lowered:
        return 'marketplace_search'
    if 'youtube.com' in lowered or 'youtu.be' in lowered:
        return 'video'
    if 'reddit.com' in lowered:
        return 'discussion'
    if 'craigslist.org/search/' in lowered:
        return 'classifieds'
    if 'google.com/search' in lowered or 'bing.com/search' in lowered:
        return 'search'
    return 'product'


def extract_search_terms(url: str) -> str:
    parsed = urlparse(url)
    params = parse_qs(parsed.query)
    for key in QUERY_KEYS:
        if key in params and params[key]:
            raw = clean(unquote(params[key][0]))
            if raw:
                return raw
    return ''


def productish(url: str, title: str) -> bool:
    text = f'{url} {title}'.lower()
    if contains_noise(text):
        return False
    if any(surface in text for surface in SHOPPING_SURFACES | PRODUCT_SURFACES):
        return True
    if any(k in text for k in ['sofa', 'couch', 'sectional', 'chair', 'stool', 'ottoman', 'recliner', 'furniture']):
        return True
    return False


def main():
    ap = argparse.ArgumentParser(description='Extract raw shopping-like Chrome history rows for agent reasoning.')
    ap.add_argument('--profile', default='Default')
    ap.add_argument('--hours', type=int, default=336)
    ap.add_argument('--limit', type=int, default=800)
    args = ap.parse_args()

    src = chrome_history_path(args.profile)
    if not src.exists():
        print(f'History DB not found: {src}', file=sys.stderr)
        sys.exit(1)

    tmp = copy_db(src)
    try:
        conn = sqlite3.connect(tmp)
        cur = conn.cursor()
        threshold = dt.datetime.now() - dt.timedelta(hours=args.hours)
        threshold_us = int((threshold.timestamp() + EPOCH_OFFSET) * 1_000_000)
        rows = list(cur.execute(
            '''
            SELECT last_visit_time, url, title, visit_count, typed_count
            FROM urls
            WHERE last_visit_time >= ?
            ORDER BY last_visit_time DESC
            LIMIT ?
            ''',
            (threshold_us, args.limit)
        ))
    finally:
        try:
            conn.close()
        except Exception:
            pass
        os.remove(tmp)

    for ts, url, title, visit_count, typed_count in rows:
        title = clean(title)
        if not productish(url, title):
            continue
        print(f'SEEN\t{chrome_ts_to_dt(ts)}')
        print(f'SOURCE\t{source_type(url)}')
        print(f'TITLE\t{title[:220]}')
        print(f'URL\t{url[:400]}')
        print(f'VISIT_COUNT\t{visit_count or 0}')
        print(f'TYPED_COUNT\t{typed_count or 0}')
        search_terms = extract_search_terms(url)
        if search_terms:
            print(f'SEARCH_TERMS\t{search_terms[:220]}')
        print('---')


if __name__ == '__main__':
    main()
