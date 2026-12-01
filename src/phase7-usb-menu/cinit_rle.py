"""cinit RLE24 decoder with per-byte source tracking (MS-60B+ 1.20 layout: table c029a4c0, 21 records).
cin.py IMG addr len : show RAM bytes, and for each the stream offset (image file offset) if literal"""
import sys,struct
def sections(d):
    p=4; out=[]
    while p<len(d):
        op=struct.unpack_from('<I',d,p)[0]; p+=4
        if op==0x5853590d: n=struct.unpack_from('<I',d,p)[0]>>16; p+=4+4*n
        elif op==0x58535901:
            a,s=struct.unpack_from('<II',d,p); p+=8; out.append((a,s,p)); p+=(s+3)&~3
        elif op==0x58535906: return out
    return out
def mkoff(secs):
    def off(addr):
        for a,s,o in secs:
            if a<=addr<a+s: return o+addr-a
    return off
def rle24(d,p):
    out=bytearray(); src=[]
    delim=d[p]; p+=1
    while True:
        q=p; ch=d[p]; p+=1
        if ch!=delim: out.append(ch); src.append(q); continue
        n=d[p]; p+=1
        if n==0:
            n=(d[p]<<8)|d[p+1]; p+=2
            if n==0: return bytes(out),src,delim,p
            if n<=0xff: n=(n<<16)|(d[p]<<8)|d[p+1]; p+=2
            ch=d[p]; p+=1
        elif n<4: ch=delim
        else: ch=d[p]; p+=1
        out+=bytes([ch])*n; src+=[None]*n
def records(d,table=0xc029a4c0,n=21):
    secs=sections(d); off=mkoff(secs); recs=[]
    for i in range(n):
        l,r=struct.unpack_from('<II',d,off(table+8*i))
        o=off(l); data,src,delim,end=rle24(d,o+1)
        recs.append(dict(load=r,data=data,src=src,delim=delim,start=o,end=end,handler=d[o]))
    return recs
def ram(recs,addr,n):
    for R in recs:
        if R['load']<=addr and addr+n<=R['load']+len(R['data']):
            i=addr-R['load']; return R,R['data'][i:i+n],R['src'][i:i+n]
    return None,None,None
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); a=int(sys.argv[2],16); n=int(sys.argv[3],0)
    R,b,s=ram(records(d),a,n)
    print('record load %08x delim %02x'%(R['load'],R['delim']))
    for i in range(n): print('%08x %02x %s'%(a+i,b[i],'%x'%s[i] if s[i] is not None else 'RUN'))
