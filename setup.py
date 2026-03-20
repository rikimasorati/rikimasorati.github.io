import json, hashlib
from pathlib import Path
from datetime import datetime

DIR = Path('/tmp/ghpages-index')

PASSWORD = 'alex2026'
pw_hash = hashlib.sha256(PASSWORD.encode()).hexdigest()[:16]
hidden_name = f'd_{pw_hash}.html'

# Create the real index page (hidden behind password)
real_index = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>rikimasorati</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #0d1117; color: #c9d1d9; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; min-height: 100vh; display: flex; align-items: center; justify-content: center; }
.container { max-width: 560px; width: 100%; padding: 40px 24px; }
h1 { font-size: 20px; color: #f0f6fc; margin-bottom: 6px; }
.subtitle { color: #8b949e; font-size: 13px; margin-bottom: 32px; }
.sites { list-style: none; }
.sites li { margin-bottom: 8px; }
.sites a { display: block; padding: 14px 18px; background: #161b22; border: 1px solid #30363d; border-radius: 10px; color: #58a6ff; text-decoration: none; font-size: 15px; transition: border-color 0.15s, background 0.15s; }
.sites a:hover { border-color: #58a6ff; background: #1c2129; }
.sites .desc { color: #8b949e; font-size: 12px; margin-top: 3px; }
.empty { color: #8b949e; font-size: 14px; font-style: italic; }
.footer { margin-top: 40px; color: #484f58; font-size: 11px; text-align: center; }
</style>
</head>
<body>
<div class="container">
  <h1>Published Sites</h1>
  <p class="subtitle">rikimasorati.github.io</p>
  <ul class="sites" id="sites"><li id="loading">Loading...</li></ul>
  <div class="footer" id="footer"></div>
</div>
<script>
(async () => {
  try {
    const r = await fetch('sites.json');
    const sites = await r.json();
    const ul = document.getElementById('sites');
    ul.innerHTML = '';
    if (!sites.length) { ul.innerHTML = '<li class="empty">No sites published yet.</li>'; return; }
    for (const s of sites) {
      const li = document.createElement('li');
      li.innerHTML = '<a href="' + s.url + '">' + s.name + '<div class="desc">' + (s.description || '') + '</div></a>';
      ul.appendChild(li);
    }
    document.getElementById('footer').textContent = sites.length + ' site' + (sites.length > 1 ? 's' : '') + ' \\u00b7 last updated ' + (sites[0]._updated || '');
  } catch(e) { document.getElementById('sites').innerHTML = '<li class="empty">Could not load sites.</li>'; }
})();
</script>
</body>
</html>'''

# Password gate (same style as body-composition)
gate_html = '''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Private</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { background: #0d1117; color: #c9d1d9; font-family: -apple-system, BlinkMacSystemFont, sans-serif;
  display: flex; align-items: center; justify-content: center; min-height: 100vh; }
.gate { background: #161b22; border: 1px solid #30363d; border-radius: 12px; padding: 32px; width: 320px; text-align: center; }
.gate h1 { font-size: 16px; margin-bottom: 20px; color: #f0f6fc; }
.gate input { width: 100%; padding: 10px 14px; background: #0d1117; border: 1px solid #30363d; border-radius: 8px;
  color: #f0f6fc; font-size: 16px; text-align: center; letter-spacing: 2px; outline: none; }
.gate input:focus { border-color: #58a6ff; }
.gate .err { color: #f85149; font-size: 12px; margin-top: 10px; display: none; }
.gate .hint { color: #8b949e; font-size: 11px; margin-top: 14px; }
</style>
</head>
<body>
<div class="gate">
  <h1>&#128274;</h1>
  <input type="password" id="pw" placeholder="password" autofocus>
  <div class="err" id="err">wrong password</div>
  <div class="hint">press enter</div>
</div>
<script>
const H = async (s) => {
  const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2,'0')).join('').slice(0,16);
};
document.getElementById('pw').addEventListener('keydown', async (e) => {
  if (e.key !== 'Enter') return;
  const h = await H(e.target.value);
  const url = 'd_' + h + '.html';
  try {
    const r = await fetch(url, {method:'HEAD'});
    if (r.ok) { sessionStorage.setItem('_a', '1'); window.location.href = url; }
    else { throw 0; }
  } catch { document.getElementById('err').style.display = 'block'; }
});
</script>
</body>
</html>'''

# Sites index
sites = [
    {
        'name': 'Body Composition',
        'url': 'https://rikimasorati.github.io/body-composition/',
        'description': 'Pollock 7-skinfold assessments \u2014 tracking since Aug 2023',
        'repo': 'body-composition',
        '_updated': datetime.utcnow().strftime('%Y-%m-%d')
    }
]

# Write files
(DIR / 'index.html').write_text(gate_html)
(DIR / hidden_name).write_text(real_index)
(DIR / 'sites.json').write_text(json.dumps(sites, indent=2))

# Also create the update script that agents can use
update_script = '''#!/usr/bin/env python3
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
    for line in result.stdout.strip().split('\\n'):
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
'''
(DIR / 'update_index.py').write_text(update_script)

print(f'All files created in {DIR}')
print(f'Gate: index.html')
print(f'Real index: {hidden_name}')
print(f'Sites data: sites.json')
print(f'Update script: update_index.py')
