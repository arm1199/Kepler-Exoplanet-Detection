"""Collect supplementary NASA HTML tables. Run with python scrape.py."""
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from time import sleep

import pandas as pd
import requests
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
BASE = 'https://exoplanetarchive.ipac.caltech.edu'
DICTIONARY = BASE + '/docs/API_kepcandidate_columns.html'
SYSTEMS = ('Kepler-10', 'Kepler-22', 'Kepler-62', 'Kepler-90')
FIELDS = {'koi_period', 'koi_duration', 'koi_depth', 'koi_impact',
          'koi_model_snr', 'koi_steff', 'koi_srad', 'koi_kepmag'}


def clean(node):
    if node is None:
        return None
    value = ' '.join(node.stripped_strings)
    value = ' '.join(value.split())
    return None if value.lower() in {'', '-', '—', '--', 'n/a', 'null'} else value


def fetch(session, url):
    response = session.get(url, timeout=(10, 45))
    response.raise_for_status()
    if 'html' not in response.headers.get('Content-Type', '').lower():
        raise ValueError(f'Expected HTML at {url}')
    return BeautifulSoup(response.content, 'html.parser'), {
        'source': response.url, 'retrieved_utc': datetime.now(timezone.utc).isoformat()
    }


def planet_rows(soup):
    table = soup.select_one('table.architecture_table')
    if table is None:
        raise ValueError('Missing architecture table')
    headers = [th.get('title') for th in table.select('th')]
    if not {'Object Name', 'Discovery Method', 'Discovery Year'}.issubset(headers):
        raise ValueError('Unexpected discovery headers')
    notes = {}
    for block in soup.select('#notes_data .object_data'):
        notes[clean(block.select_one('span.strong'))] = ' '.join(
            filter(None, (clean(item) for item in block.select('li')))) or None
    host = None
    for row in table.select('tr.star_row, tr.planet_row'):
        if 'star_row' in row.get('class', []):
            host = clean(row.select_one('a.anchor_link'))
            continue
        cells = row.find_all('td', recursive=False)
        name = clean(row.select_one('a.anchor_link'))
        fields = dict(zip(headers, map(clean, cells)))
        year = fields.get('Discovery Year')
        valid_year = year and year.isdigit() and 1000 <= int(year) <= datetime.now(timezone.utc).year
        yield {'planet': name if len(cells) == len(headers) else None, 'host': host,
               'discovery_method': fields.get('Discovery Method'),
               'discovery_year': int(year) if valid_year else None,
               'reference': fields.get('Reference'), 'scientific_note': notes.get(name)}


def collect():
    planets, features, stats = [], [], []
    seen = set()
    with requests.Session() as session:
        session.headers['User-Agent'] = 'Kepler-University-HTML-Project/2.0'
        soup, source = fetch(session, DICTIONARY)
        for row in soup.select('tr.column[id]'):
            if row['id'] in FIELDS:
                features.append(dict(feature=row['id'], label=clean(row.select_one('td.label')),
                                     description=clean(row.select_one('td.description')), **source))
        dictionary = pd.DataFrame(features).drop_duplicates()
        if set(dictionary.get('feature', [])) != FIELDS or len(dictionary) != len(FIELDS) or dictionary.isna().any().any():
            raise ValueError('Incomplete or conflicting feature dictionary')
        stats.append(dict(**source, scanned=len(features), saved=len(dictionary),
                          invalid=0, duplicates=len(features)-len(dictionary), missing_optional=0))
        for system in SYSTEMS:
            sleep(1)
            soup, source = fetch(session, BASE + '/overview/' + system)
            counts = dict(scanned=0, saved=0, invalid=0, duplicates=0, missing_optional=0)
            for item in planet_rows(soup):
                counts['scanned'] += 1
                if not item['planet'] or not item['host']:
                    counts['invalid'] += 1
                    continue
                key = item['host'].casefold(), item['planet'].casefold()
                if key in seen:
                    counts['duplicates'] += 1
                    continue
                seen.add(key)
                counts['missing_optional'] += sum(v is None for v in item.values())
                counts['saved'] += 1
                planets.append(dict(**item, **source))
            if not counts['saved']:
                raise ValueError(f'No usable planet rows for {system}')
            stats.append(dict(**source, **counts))
    return dictionary, pd.DataFrame(planets).astype({'discovery_year': 'Int64'}), pd.DataFrame(stats)


if __name__ == '__main__':
    try:
        dictionary, planets, stats = collect()
        data = ROOT / 'data'
        with TemporaryDirectory(dir=data) as stage:
            for name, frame in [('feature_dictionary', dictionary), ('planet_discoveries', planets),
                                ('scrape_statistics', stats)]:
                frame.to_csv(Path(stage) / f'{name}.csv', index=False)
            for path in Path(stage).glob('*.csv'):
                path.replace(data / path.name)
        print(stats.to_string(index=False))
    except (requests.RequestException, ValueError, OSError) as exc:
        raise SystemExit(f'Supplementary scrape failed: {exc}')
