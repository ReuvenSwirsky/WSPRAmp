import sys; sys.path.insert(0,'docs/schematic_tidy')
from sx import *
def nets(fn):
    r=parse(tok(open(fn,encoding='utf-8').read()))
    n=find(r,'nets')[0]; d={}
    for net in find(n,'net'):
        nm=val(find(net,'name')[0][1]); d[nm]=sorted((val(find(nd,'ref')[0][1]),val(find(nd,'pin')[0][1])) for nd in find(net,'node'))
    comps=sorted((val(find(c,'ref')[0][1]),val(find(c,'value')[0][1]),val(find(c,'footprint')[0][1]) if find(c,'footprint') else '') for c in find(find(r,'components')[0],'comp'))
    return d,comps
a,ca=nets('docs/schematic_tidy/net_before.net'); b,cb=nets('docs/schematic_tidy/net_after.net')
print('nets before/after',len(a),len(b),'identical nets:',a==b,'identical components(ref,value,footprint):',ca==cb)
for k in set(a)|set(b):
    if a.get(k)!=b.get(k): print('DIFF',k,a.get(k),b.get(k))
