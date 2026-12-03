import sys; sys.path.insert(0,'docs/schematic_tidy')
from sx import *
def load(fn):
    r=parse(tok(open(fn,encoding='utf-8').read()))
    n=find(r,'nets')[0]; d={}
    for net in find(n,'net'):
        nm=val(find(net,'name')[0][1]); d[nm]=sorted((val(find(nd,'ref')[0][1]),val(find(nd,'pin')[0][1])) for nd in find(net,'node'))
    comps={val(find(c,'ref')[0][1]):(val(find(c,'value')[0][1]),val(find(c,'footprint')[0][1]) if find(c,'footprint') else '') for c in find(find(r,'components')[0],'comp')}
    return d,comps
a,ca=load('docs/thc_caps/net_before.net'); b,cb=load('docs/thc_caps/net_after.net')
print('nets before/after',len(a),len(b),'identical nets:',a==b)
print('same component refs:',set(ca)==set(cb),len(ca))
for r in sorted(ca):
    if ca[r]!=cb[r]: print('CHANGED',r,ca[r],'->',cb[r])
