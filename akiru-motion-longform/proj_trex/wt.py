import json,re
W=json.load(open('words.json'))
N=[re.sub(r'[^a-z0-9]','',w[2].lower()) for w in W]
_cur=[0]
def T(phrase, end=False, after=None):
    """start (or end) time of the first occurrence of phrase at/after the cursor; advances the cursor."""
    p=[re.sub(r'[^a-z0-9]','',x.lower()) for x in phrase.split()]
    i0=_cur[0] if after is None else next(i for i,w in enumerate(W) if w[0]>=after)
    for i in range(i0,len(N)-len(p)+1):
        if N[i:i+len(p)]==p:
            _cur[0]=i+1
            return W[i+len(p)-1][1] if end else W[i][0]
    raise SystemExit('phrase not found: '+phrase)
