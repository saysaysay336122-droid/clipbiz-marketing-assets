import json, subprocess, os, time, sys
j = json.load(open('jobs.json'))
work = {'jik02_rabbit': '/home/claude/jik02', 'jik03_pig': '/home/claude/jik03', 'jik04_horse': '/home/claude/jik04', 'jik05_ox': '/home/claude/jik05', 'jik06_monkey': '/home/claude/jik06'}
for rnd in range(int(sys.argv[1]) if len(sys.argv) > 1 else 1):
    left = 0
    for ep, jobs in j.items():
        for sid, job in jobs.items():
            if not sid.startswith('S'):
                continue
            out = f"{work[ep]}/clips/{sid}.mp4"
            if os.path.exists(out) and os.path.getsize(out) > 10000:
                continue
            url = f"https://cdn.aistudio.dropshot.io/public/jobs/prod/{job}/output/output_0.mp4"
            r = subprocess.run(['curl', '-s', '-o', out, '-w', '%{http_code}', url], capture_output=True, text=True).stdout
            if r != '200':
                os.path.exists(out) and os.remove(out)
                left += 1
    print('left', left, flush=True)
    if left == 0:
        break
    time.sleep(20)
