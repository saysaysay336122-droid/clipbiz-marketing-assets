import json
B = json.load(open('/tmp/speech_bounds.json'))
for ep in ['jik04_horse', 'jik05_ox', 'jik06_monkey']:
    e = json.load(open(f'{ep}_spec.json'))
    t = 0.0
    n = len([s for s in e['shots'] if s['kind'] == 'video'])
    for s in e['shots']:
        if s['kind'] == 'video':
            on, off, dur = B[f"{ep}_{s['id']}"]
            pre = {'S1': 0.35, 'S3': 0.25}.get(s['id'], 0.15)
            post = {'S3': 0.35, f'S{n}': 0.4}.get(s['id'], 0.3)
            a = round(max(0.0, on - pre), 2)
            b = round(min(dur - 0.06, off + post), 2)
            ov = {('jik06_monkey', 'S2'): (1.0, None), ('jik06_monkey', 'S4'): (None, 3.5), ('jik06_monkey', 'S5'): (None, 4.05)}.get((ep, s['id']))
            if ov:
                a = ov[0] if ov[0] is not None else a
                b = ov[1] if ov[1] is not None else b
            s['use'] = [a, b]
            s['t'] = [round(t, 2), round(t + b - a, 2)]
            t = s['t'][1]
            st = s['t'][0]
            s['sfx'] = {'S1': [[0.0, 'pop', 0.8]], 'S2': [[st, 'tick', 0.6]], 'S3': [[st, 'scratch', 0.9]],
                        'S4': [[st, 'chime', 0.7], [round(s['t'][1] - 0.4, 2), 'coin', 0.8]]}.get(s['id'], [])
        else:
            s['t'] = [round(t, 2), round(t + 3.0, 2)]
            s['sfx'] = [[s['t'][0], 'logo', 0.9]]
            t = s['t'][1]
    e['target_sec'] = round(t, 2)
    e['twist'] = 'S3'
    e['title'] = e['title'] + ' 편집판'
    json.dump(e, open(f'{ep}_edit.json', 'w'), ensure_ascii=False, indent=1)
    print(ep, e['target_sec'], [(s['id'], s['t'], s.get('use')) for s in e['shots']])
