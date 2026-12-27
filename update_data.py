"""Обновляет data.json из football-data.org. ID, рейтинги и потенциалы не меняются, никто не удаляется."""
import json, os, sys, time, urllib.request, datetime
CODES = ['PL', 'PD', 'BL1', 'SA', 'FL1', 'PPL', 'DED']
POS = {'Goalkeeper': 'GK', 'Defence': 'CB', 'Midfield': 'CM', 'Offence': 'ST'}

def fetch(code):
    req = urllib.request.Request(f'https://api.football-data.org/v4/competitions/{code}/teams',
                                 headers={'X-Auth-Token': os.environ['FOOTBALL_DATA_TOKEN']})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)['teams']

def merge(db, teams, code):
    clubs = {c[0]: c for c in db['clubs']}
    players = {p[0]: p for p in db['players']}
    added = moved = 0
    for t in teams:
        club = clubs.get(t['id'])
        if not club:
            continue  # новый клуб требует ручной настройки
        club[5] = code
        if t.get('crest'):
            club[4] = t['crest']
        ovrs = sorted(p[6] for p in db['players'] if p[5] == t['id'])
        base = max(55, ovrs[len(ovrs) // 4]) if ovrs else 62
        for s in t.get('squad') or []:
            p = players.get(s['id'])  # только по ID, не по имени
            dob, nat = s.get('dateOfBirth') or '', s.get('nationality') or ''
            if p:
                moved += p[5] != t['id']
                p[5] = t['id']
                p[3], p[4] = dob or p[3], nat or p[4]
            elif s.get('name') and dob:
                row = [s['id'], s['name'], POS.get(s.get('position'), 'CM'), dob, nat, t['id'], base, base + 4, 0]
                db['players'].append(row)
                players[s['id']] = row
                added += 1
    return added, moved

def main():
    with open('data.json', encoding='utf-8') as f:
        db = json.load(f)
    done = 0
    for code in CODES:
        try:
            teams = fetch(code)
            print(code, 'added %d, moved %d' % merge(db, teams, code))
            done += 1
        except Exception as e:
            print(code, 'FAILED', e)
        time.sleep(7)
    if not done:
        sys.exit('Nothing updated')
    if os.path.exists('coaches_override.json'):
        with open('coaches_override.json', encoding='utf-8') as f:
            names = json.load(f)
        for c in db['clubs']:
            c[11] = names.get(str(c[0]), c[11])
    db['loadedAt'] = datetime.datetime.now(datetime.timezone.utc).strftime('%d.%m.%Y %H:%M')
    with open('data.json', 'w', encoding='utf-8') as f:
        json.dump(db, f, ensure_ascii=False, separators=(',', ':'))

if __name__ == '__main__':
    main()
