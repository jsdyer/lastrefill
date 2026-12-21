"""Publish searchable inventories, using the same records and credits as the planner."""
from html import escape
import json
import re

BASE = 'https://coolcode.ca/lastrefill/'
NOTES = {
    'vancouver': 'Compare fountain seasons. Washroom hours and wheelchair access appear where the City supplies them.',
    'toronto': 'Check seasonal park water and washroom postings. A summer open flag can remain in winter.',
    'hamilton': 'Find bottle fillers, dog bowls and park washrooms. Fountain records have no operating season.',
    'ottawa': 'Compare outdoor and year-round fountains. Many are indoors. This inventory omits washrooms.',
}
FILTERS = {'Fountain':'Drinking water', 'Washroom':'Washrooms', 'year':'Year-round fountains',
           'open':'Water marked open (check date)', 'bottle':'Reported bottle fillers', 'outdoor':'Outdoor fountains'}


def washroom_coverage(records, status):
    """Separate missing details from missing facilities in the Vancouver export."""
    rows = [f for f in records if f['kind'] == 'Washroom']
    if (not rows or len(rows) != status['washrooms'] or len(records) != status['count']
            or sum(f['kind'] == 'Fountain' for f in records) != status['fountains']):
        raise ValueError('Incorrect Vancouver facility counts')
    coverage = {}
    for key in ('winter', 'summer', 'accessible'):
        for row in rows:
            if key not in row or (row[key] is not None and not isinstance(row[key], str)):
                raise ValueError('Invalid Vancouver washroom field ' + key)
        coverage[key] = sum(bool((row[key] or '').strip()) for row in rows)
        if not coverage[key]:
            raise ValueError('No Vancouver washroom values for ' + key)
    return coverage


def entry(f):
    tags = [f['kind']]
    if re.fullmatch('year[ -]round', f.get('season') or '', re.I):
        tags.append('year')
    for tag,key in [('open','markedOpen'), ('bottle','bottle'), ('outdoor','outdoor')]:
        if f.get(key):
            tags.append(tag)
    details = [f.get(key) for key in ('location','season','note')]
    for k,label in [('winter','Winter'),('summer','Summer'),('accessible','Wheelchair access')]:
        if k in f:
            details.append(label+' · '+(f[k] or 'unknown'))
    x,y = map(float,f['xy'])
    link = f'https://www.openstreetmap.org/?mlat={y}&amp;mlon={x}#map=18/{y}/{x}'
    name = escape(f['name'])
    detail = escape(' · '.join(v for v in details if v))
    identifier = " · "+escape(str(f["id"])) if f.get("id") else ""
    return tags, (f'<article data-tags="{" ".join(tags)}"><small>{escape(f["kind"])}{identifier}</small>'
                  f'<h2>{name}</h2><p>{detail}</p><a href="{link}" rel="noreferrer" '
                  f'aria-label="View {name} on OpenStreetMap">View on OpenStreetMap</a></article>')


def page(stage, city, title, description, body, credits=''):
    path = 'cities/'+(city+'/' if city else '')
    prefix = '../../' if city else '../'
    directory = stage/path
    directory.mkdir(parents=True, exist_ok=True)
    back = '<a href="../">All cities</a>' if city else '<a href="/">CoolCode</a>'
    script = '<script type="module" src="../../inventory.mjs"></script>' if city else ''
    (directory/'index.html').write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Last Refill</title><meta name="description" content="{escape(description)}">
<link rel="canonical" href="{BASE+path}"><link rel="stylesheet" href="{prefix}style.css">{script}
</head><body class="inventory"><nav><a href="{prefix}">Last Refill route planner</a>{back}</nav>
<header><div><p class="eyebrow">Municipal inventories</p><h1>{title}</h1><p class="dek">{escape(description)}</p></div></header>
<main>{body}</main><footer><h2>Sources and access</h2><p>Records can share a building or park. Check hours, closures and physical access before travelling. A listing cannot confirm availability today.</p>
{credits}<a href="{prefix}#sources">All municipal sources and licences</a></footer></body></html>""", encoding='utf-8')
    return BASE+path


def publish(stage, *, report=False):
    def read(name):
        return json.loads((stage/(name+'.json')).read_text())
    source = (stage/'index.html').read_text()
    datasets = {k:read('data' if k=='vancouver' else k) for k in NOTES}
    status = read('status')
    coverage = washroom_coverage(datasets['vancouver']['facilities'], status)
    status['washroom_coverage'] = coverage
    (stage/'status.json').write_text(json.dumps(status, separators=(',', ':'))+'\n')
    datasets['vancouver'].update(status)
    details = (f"The City lists winter hours for {coverage['winter']} of {status['washrooms']} washrooms, "
               f"summer hours for {coverage['summer']} and wheelchair access information for {coverage['accessible']}.")
    if report and min(coverage.values()) * 2 < status['washrooms']:
        print('::warning::Vancouver washroom details are incomplete. ' + details)
    extra = read('toronto-washrooms')
    for key,d in [('hamilton',datasets['hamilton']),('ottawa',datasets['ottawa']),('toronto-washrooms',extra)]:
        for field,kind in [('fountains','Fountain'),('washrooms','Washroom')]:
            if sum(f['kind']==kind for f in d['facilities'])!=d[field]:
                raise ValueError('Incorrect inventory count for '+key)
        if key!='toronto-washrooms' and d['boundary'][0]!=d['boundary'][-1]:
            raise ValueError('Open boundary for '+key)
        status = {k:d[k] for k in ('retrieved','dates','fountains','washrooms')}
        (stage/(key+'-status.json')).write_text(json.dumps(status)+'\n')
    datasets['toronto']['facilities'].extend(extra['facilities'])
    urls, cards, licences = [], [], []
    for city,note in NOTES.items():
        name = city.title()
        d = datasets[city]
        rows = sorted(d['facilities'],key=lambda f:f['name'].casefold())
        count = sum(f['kind']=='Fountain' for f in rows)
        totals = f'{count:,} water records'
        if count<len(rows):
            totals += f' and {len(rows)-count:,} washroom records'
        dates = ', '.join(k.replace('_',' ')+' '+v for k,v in d['dates'].items())
        dates = f'Retrieved {d["retrieved"]}. Source dates · {dates}.'
        if city=='vancouver':
            dates += ' ' + details
        if city=='toronto':
            dates += f' Washrooms retrieved {extra["retrieved"]}, export {extra["dates"]["washrooms"]}.'
        credit = source.split('<!-- credit '+city+' -->')[1].split('<!-- /credit -->')[0]
        licences.extend(re.findall(r'<p>Contains .*?</p>',credit))
        cards.append(f'<article><h2><a href="./{city}/">{name}</a></h2><strong>{totals}</strong><p>{note}</p></article>')
        entries = [entry(f) for f in rows]
        options = ''.join(f'<option value="{k}">{label} ({n})</option>' for k,label in FILTERS.items()
                          if (n:=sum(k in tags for tags,_ in entries)))
        body = f"""<p><a href="../../?city={city}">Try the {name} example or check your GPX route</a></p>
<p class="hint">{escape(dates)}</p><div id="controls" hidden>
<label for="query">Search names, streets and posted details</label><input type="search" id="query">
<label for="type">Show records</label><select id="type"><option value="">All facilities</option>{options}</select>
<p role="status" id="count"></p></div><section id="records" aria-label="Municipal facilities">
{''.join(html for _,html in entries)}</section><button id="more" hidden>Show more</button>"""
        title = name+' drinking fountains'+(' and washrooms' if count<len(rows) else '')
        urls.append(page(stage,city,title,f'Search {totals}. {note}',body,credit))
    urls.insert(0,page(stage,'','Drinking fountains and washrooms',
        'Explore four Canadian city inventories without a GPX file. Find a facility, check posted details or compare refill gaps along a route.',
        ''.join(cards),''.join(licences)))
    (stage/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
        ''.join(f'<url><loc>{u}</loc></url>\n' for u in [BASE, BASE+'coquihalla/',*urls])+'</urlset>\n')
