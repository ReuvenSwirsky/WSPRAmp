import re, sys
sys.path.insert(0,'.')
from sx import tok, parse, find, val
def spans(s):
    out=[];d=0;i=0;n=len(s);st=None;instr=False
    while i<n:
        c=s[i]
        if instr:
            if c=='\\': i+=2; continue
            if c=='"': instr=False
        else:
            if c=='"': instr=True
            elif c=='(':
                d+=1
                if d==2: st=i
            elif c==')':
                if d==2: out.append((st,i+1))
                d-=1
        i+=1
    return out
if __name__=='__main__':
    s=open(sys.argv[1],encoding='utf-8',newline='').read()
    refs=sys.argv[2:]
    for a,b in spans(s):
        ch=s[a:b]
        if ch.startswith('(symbol') and 'lib_id' in ch[:200]:
            n=parse(tok(ch)); props=find(n,'property')
            r=val(props[0][2])
            if r in refs:
                print('==',r,find(n,'at')[0][1:4],[x for x in n if isinstance(x,list) and x and x[0]=='mirror'])
                for p in props:
                    e=find(p,'effects')[0]; j=find(e,'justify'); hid=find(e,'hide')
                    print('   ',val(p[1]),repr(val(p[2])),find(p,'at')[0][1:4],'just',j[0][1:] if j else '', 'HIDE' if hid or 'hide' in e else '')
