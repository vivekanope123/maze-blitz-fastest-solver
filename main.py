import glob,os,sys

_T01=bytes(0 if i==35 else 1 for i in range(256))
_T4849=bytes(48 if i==35 else 49 for i in range(256))

def flat(rows,R,C,tab):
    tab=_T01
    W=C+2;T=(R+2)*W;g=bytearray(T);s=-1;e=-1
    for i,row in enumerate(rows):
        b=(i+1)*W+1;g[b:b+C]=row.translate(tab)
        j=row.find(b'S')
        if j>=0:s=b+j
        j=row.find(b'E')
        if j>=0:e=b+j
    if s<0 or e<0:return -1
    mk=bytearray(T);mk[s]=1;mk[e]=2
    ds=[-1]*T;dt=[-1]*T;ds[s]=0;dt[e]=0
    f=[s];bk=[e]
    while f and bk:
        if len(f)<=len(bk):
            n=[]
            for p in f:
                nd=ds[p]+1
                for d in (-1,1,-W,W):
                    q=p+d
                    if not g[q]:continue
                    if mk[q]==2:return nd+dt[q]
                    if not mk[q]:mk[q]=1;ds[q]=nd;n.append(q)
            f=n
        else:
            n=[]
            for p in bk:
                nd=dt[p]+1
                for d in (-1,1,-W,W):
                    q=p+d
                    if not g[q]:continue
                    if mk[q]==1:return nd+ds[q]
                    if not mk[q]:mk[q]=2;dt[q]=nd;n.append(q)
            bk=n
    return -1

def bitb(op,s,e,W,bits):
    fs=1<<s;ft=1<<e;vs=fs;vt=ft;us=op^vs;ut=op^vt
    ds=dt=0;Ls=[fs];Lt=[ft];n=0;cs=ct=1
    while fs and ft:
        if cs<=ct:
            nf=((fs<<1)|(fs>>1)|(fs<<W)|(fs>>W))&us
            ds+=1;n+=1;us^=nf;vs|=nf;cs=nf.bit_count()
            if nf&ft:return ds+dt
            if nf&vt:
                m=nf&vt;k=0
                for L in Lt:
                    if m&L:break
                    k+=1
                return ds+k
            fs=nf;Ls.append(nf)
        else:
            nf=((ft<<1)|(ft>>1)|(ft<<W)|(ft>>W))&ut
            dt+=1;n+=1;ut^=nf;vt|=nf;ct=nf.bit_count()
            if nf&fs:return ds+dt
            if nf&vs:
                m=nf&vs;k=0
                for L in Ls:
                    if m&L:break
                    k+=1
                return dt+k
            ft=nf;Lt.append(nf)
        if n==32 and bits>2000 and cs+ct<=6:return None
    return -1

def solve(rows,R,C,tab):
    W=C+2;tot=(R+2)*W
    parts=[b'0'*W]
    sr=sc=er=ec=-1
    for ri,row in enumerate(rows):
        parts.append(b'0'+row.translate(tab)+b'0')
        j=row.find(b'S')
        if j>=0:sr,sc=ri,j
        j=row.find(b'E')
        if j>=0:er,ec=ri,j
    parts.append(b'0'*W)
    op=int(b''.join(parts),2)
    sb=tot-1-(W+sr*W+1+sc);eb=tot-1-(W+er*W+1+ec)
    r=bitb(op,sb,eb,W,op.bit_length())
    return flat(rows,R,C,tab) if r is None else r

def main():
    idir=os.environ.get('MAKEFUN_INPUT_DIR');odir=os.environ.get('MAKEFUN_OUTPUT_DIR')
    ins=glob.glob(idir+'/*') if idir else []
    if not ins:
        idir='/input';odir='/output';ins=glob.glob('/input/*')
    if ins:
        data=open(ins[0],'rb').read().splitlines()
        out=odir+'/'+os.path.splitext(os.path.basename(ins[0]))[0]+'.out'
        os.makedirs(odir,exist_ok=True)
    else:
        data=sys.stdin.buffer.read().splitlines();out=None
    tab=_T4849
    t=int(data[0]);i=1;ans=[]
    for _ in range(t):
        r,c=map(int,data[i].split());i+=1
        ans.append(str(solve(data[i:i+r],r,c,tab)));i+=r
    txt='\n'.join(ans)+'\n'
    if out:
        open(out,'w').write(txt)
    else:
        sys.stdout.write(txt)

if __name__=='__main__':
    main()
