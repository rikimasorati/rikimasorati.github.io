#!/usr/bin/env python3
"""Update the GitHub Pages index with all published sites.
Run: python3 update_index.py
Called automatically when a new site is published."""
import json, subprocess
from pathlib import Path
from datetime import datetime

PAGES_DIR = Path(__file__).parent
SITES_FILE = PAGES_DIR / 'sites.json'

def get_pages_repos():
    """Query GitHub API for all repos with Pages enabled."""
    result = subprocess.run(
        ['gh', 'api', 'users/rikimasorati/repos', '--paginate', '-q',
         '.[] | select(.has_pages == true) | {name: .name, description: .description, url: .html_url}'],
        capture_output=True, text=True,
        env={**__import__('os').environ, 'PATH': str(Path.home() / '.local/bin') + ':' + __import__('os').environ.get('PATH', '')}
    )
    if result.returncode != 0:
        print(f'gh api failed: {result.stderr}')
        return None
    
    import re
    repos = []
    for line in result.stdout.strip().split('\n'):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
            if r['name'] == 'rikimasorati.github.io':
                continue  # skip the index itself
            repos.append({
                'name': r['name'].replace('-', ' ').title(),
                'url': f"https://rikimasorati.github.io/{r['name']}/",
                'description': r.get('description') or '',
                'repo': r['name'],
                '_updated': datetime.utcnow().strftime('%Y-%m-%d')
            })
        except json.JSONDecodeError:
            continue
    return repos

if __name__ == '__main__':
    repos = get_pages_repos()
    if repos is not None:
        with open(SITES_FILE, 'w') as f:
            json.dump(repos, f, indent=2)
        print(f'Updated sites.json with {len(repos)} sites')
    else:
        print('Failed to fetch repos, sites.json unchanged')
