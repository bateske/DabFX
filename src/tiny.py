"""Pack a second, reduced animation in program memory for HEX-only players."""
from compile_art import *
def encode(data):
    # zero runs and literal runs, bounded to 128. 0 terminates a sprite.
    out=bytearray()
    i=0
    while i<len(data):
        if data[i:i+2]==b'\x00\x00':
            j=i+2
            while j<len(data) and data[j]==0 and j<i+127:j+=1
            out.append(j-i);i=j
        else:
            j=i+1
            while j<len(data) and data[j:j+2]!=b'\x00\x00' and j<i+128:j+=1
            out.append(127+j-i);out+=data[i:j];i=j
    return out+b'\x00'
def defs(name,data,typ='uint8_t'):
    lines=[','.join(str(c) for c in data[i:i+24]) for i in range(0,len(data),24)]
    return 'static const '+typ+' '+name+'[] PROGMEM={\n'+',\n'.join(lines)+'\n};\n'
def tiny():
    base=sky(64,25,24.7,49,0)
    base[:,64:]=base[:,63::-1]
    bg=pack(base)[:896]
    # blank reserved for the keycaps
    mark=pack(logo)
    data=bytearray()
    ofs=[]
    for move in [0,1,2,3,4]:
        for t in [0,.07,.115,.15,.18,.207,.24,.278,.365,.49,.599,.665,.743,.831,.91]:
            sil=ink(pose(move,t),65+0j,.83)
            outline=grow(binary_fill_holes(sil),2)
            frame=(base|outline)&~sil
            sprite=pack(frame^base)
            ofs.append(len(data))
            data.extend(encode(b''.join(sprite[i+32:i+96] for i in range(0,896,128))))
    title=b''.join(mark[i:i+60] for i in range(0,640,128))
    buf=(build/'DabFX-data.bin').read_bytes()[1860*1024:]
    a=np.frombuffer(buf[:600]+buf[6100:6700],dtype='uint8').astype(float).reshape(2,-1)
    a[:,:24]=(a[:,:24]-128)*np.linspace(0,1,24)+128
    a[:,-100:]=(a[:,-100:]-128)*np.linspace(1,0,100)+128
    hit=a.astype(np.uint8).tobytes()
    out=defs('skyline',bg)+defs('wordmark',title)+defs('animData',data)+defs('indices',ofs,'uint16_t')+defs('cue',hit)
    print('Fallback byte total:',len(bg)+len(title)+len(data)+len(ofs)*2+len(hit))
    (build/'lite.h').write_text(out)
if __name__=='__main__':
    build=Path('build')
    tiny()
