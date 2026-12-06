import json,sys,subprocess
ids={l.split()[0]:l.split()[1:] for l in open('igfb8_done.txt') if l.strip()}
exec(open('mkinfo9.py').read().split('for c in sys.argv')[0])
for c in sys.argv[1:]:
    r,s=info(c); i,u=ids[c]
    print('##',c,r['blog'],i,u); print(s)
