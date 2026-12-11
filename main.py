import glob,os,sys

_T01=bytes(0 if i==35 else 1 for i in range(256))
# Segment table: open cells (. S E) become '1', everything else -- walls and
# the newline ending each row -- becomes '0'. A whole maze segment therefore
# translates in one C call into its bitboard text, and each row's newline
# doubles as the padding wall column that stops horizontal wrap.
_TSEG=bytes(49 if i in (46,83,69) else 48 for i in range(256))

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
    # Bidirectional bitboard BFS, expanding the two sides strictly in turn.
    # Alternation keeps ds/dt within one of each other, so when a fresh
    # frontier first touches the other side's visited set the meeting cell
    # is exactly at the other side's current depth (a shallower meeting
    # would have been caught one expansion earlier) and ds+dt is the exact
    # distance. That drops the per-step bit_count() side choice and the
    # retained layer lists the smaller-frontier version needed.
    fs=1<<s;ft=1<<e;vs=fs;vt=ft;us=op^vs;ut=op^vt
    ds=dt=n=0
    while fs and ft:
        nf=((fs<<1)|(fs>>1)|(fs<<W)|(fs>>W))&us
        ds+=1;n+=1;us^=nf;vs|=nf
        if nf&vt:return ds+dt
        fs=nf
        if not fs:break
        nf=((ft<<1)|(ft>>1)|(ft<<W)|(ft>>W))&ut
        dt+=1;n+=1;ut^=nf;vt|=nf
        if nf&vs:return dt+ds
        ft=nf
        # Corridor maze: frontiers stay tiny while the board is large, so
        # per-cell flat BFS beats shifting a huge int one cell at a time.
        if n==64 and bits>2000 and fs.bit_count()+ft.bit_count()<=6:return None
    return -1

def solve(seg,R,C):
    # seg is the maze's raw bytes: R rows of C cells, each row LF-terminated,
    # so the bitboard stride is C+1 and S/E offsets map straight to bits.
    W=C+1;tot=len(seg)
    op=int(seg.translate(_TSEG),2)
    sb=tot-1-seg.find(b'S');eb=tot-1-seg.find(b'E')
    r=bitb(op,sb,eb,W,op.bit_length())
    return flat(seg.splitlines(),R,C,None) if r is None else r

def main():
    idir=os.environ.get('MAKEFUN_INPUT_DIR');odir=os.environ.get('MAKEFUN_OUTPUT_DIR')
    ins=glob.glob(idir+'/*') if idir else []
    if not ins:
        idir='/input';odir='/output';ins=glob.glob('/input/*')
    if ins:
        data=open(ins[0],'rb').read()
        out=odir+'/'+os.path.splitext(os.path.basename(ins[0]))[0]+'.out'
        os.makedirs(odir,exist_ok=True)
    else:
        data=sys.stdin.buffer.read();out=None
    # Walk the batch by byte offset instead of splitlines(): each maze is a
    # header line plus R*(C+1) segment bytes, sliced out in O(1).
    nl=data.find(b'\n');t=int(data[:nl]);pos=nl+1;ans=[]
    for _ in range(t):
        nl=data.find(b'\n',pos);r,c=map(int,data[pos:nl].split());pos=nl+1
        end=pos+r*(c+1)
        ans.append(str(solve(data[pos:end],r,c)));pos=end
    txt='\n'.join(ans)+'\n'
    if out:
        open(out,'w').write(txt)
    else:
        sys.stdout.write(txt)

if __name__=='__main__':
    main()
