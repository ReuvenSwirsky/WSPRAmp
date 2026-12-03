import re,sys
def tok(s):
    i=0;n=len(s);out=[]
    while i<n:
        c=s[i]
        if c in '() \t\r\n':
            if c in '()': out.append(c)
            i+=1
        elif c=='"':
            j=i+1;b=[]
            while s[j]!='"':
                if s[j]=='\\': b.append(s[j:j+2]); j+=2
                else: b.append(s[j]); j+=1
            out.append(('S',''.join(b))); i=j+1
        else:
            j=i
            while s[j] not in '() \t\r\n"': j+=1
            out.append(s[i:j]); i=j
    return out
def parse(t):
    st=[[]]
    for x in t:
        if x=='(': st.append([])
        elif x==')': a=st.pop(); st[-1].append(a)
        else: st[-1].append(x)
    return st[0][0]
def find(n,k): return [c for c in n if isinstance(c,list) and c and c[0]==k]
def val(x): return x[1] if isinstance(x,tuple) else x
if __name__=='__main__':
    s=open(sys.argv[1],encoding='utf-8').read()
    r=parse(tok(s))
    for c in r:
        if not isinstance(c,list) or not c: continue
        k=c[0]
        if k=='symbol':
            at=find(c,'at')[0]; props={val(p[1]):val(p[2]) for p in find(c,'property')}
            lid=val(find(c,'lib_id')[0][1])
            print('SYM',props.get('Reference'),props.get('Value'),lid,'at',at[1:4],'refpos',[ (p[0]) for p in []])
        elif k in('label','global_label','hierarchical_label'):
            print(k.upper(),val(c[1]),find(c,'at')[0][1:4])
        elif k=='wire':
            p=find(find(c,'pts')[0],'xy'); print('WIRE',[tuple(map(float,q[1:3])) for q in p])
        elif k=='junction': print('JUNC',find(c,'at')[0][1:3])
        elif k in('text','text_box'):
            print(k.upper(),repr(val(c[1])[:60]),find(c,'at')[0][1:4] if find(c,'at') else '', find(c,'size')[0][1:3] if find(c,'size') else '')
        elif k=='no_connect': print('NC',find(c,'at')[0][1:3])
