import json, sys
B = json.load(open('/tmp/speech_bounds.json'))
for ep in ['jik02_rabbit', 'jik03_pig']:
    e = json.load(open(f'{ep}_spec.json'))
    t = 0.0
    for s in e['shots']:
        if s['kind'] == 'video':
            on, off, dur = B[f"{ep}_{s['id']}"]
            pre = {'S1': 0.35, 'S4': 0.25}.get(s['id'], 0.15)
            post = {'S6': 0.4, 'S4': 0.35}.get(s['id'], 0.3)
            a = round(max(0.0, on - pre), 2)
            b = round(min(dur - 0.06, off + post), 2)
            s['use'] = [a, b]
            s['t'] = [round(t, 2), round(t + b - a, 2)]
            t = s['t'][1]
            if s['id'] == 'S1':
                s['sfx'] = [[0.0, 'pop', 0.8]]
            elif s['id'] in ('S2', 'S3'):
                s['sfx'] = [[s['t'][0], 'tick', 0.6]]
            elif s['id'] == 'S4':
                s['sfx'] = [[s['t'][0], 'scratch', 0.9]]
            elif s['id'] == 'S5':
                s['sfx'] = [[s['t'][0], 'chime', 0.7], [round(s['t'][1] - 0.4, 2), 'coin', 0.8]]
            else:
                s['sfx'] = []
        else:
            s['t'] = [round(t, 2), round(t + 3.0, 2)]
            s['sfx'] = [[s['t'][0], 'logo', 0.9]]
            t = s['t'][1]
    e['target_sec'] = round(t, 2)
    e['title'] = e['title'] + ' 편집판'
    json.dump(e, open(f'{ep}_edit.json', 'w'), ensure_ascii=False, indent=1)
    print(ep, e['target_sec'], [(s['id'], s['t'], s.get('use')) for s in e['shots']])
