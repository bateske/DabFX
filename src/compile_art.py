from scene import *
from pathlib import Path
from sys import argv
from multiprocessing import Pool
import scipy.io.wavfile as wav
from scipy.signal import butter,sosfiltfilt,resample_poly
def pack(frame):
    return np.packbits(frame.reshape(8,8,128),axis=1,bitorder='little').tobytes()
def hit_pose(k,t,side,view):
    # Five frames of anticipation on player input, then a snap, hold and release.
    a=np.interp(t,[0,1,3,5,10,17,22,29],[.045,.1,.2,.283,.37,.635,.75,.99])
    return scene(k,a,t,side,view,impact=max(0,1-abs(t-6)/5))
def film(t):
    # phase offset: the first frame is a full dab on the beat
    blocks=[(60,0,1,1),(60,3,-1,1),(60,2,1,1),(60,1,-1,1),
            (60,0,-1,2.1),(60,4,1,1),(60,2,-1,1),(60,0,1,1.45),
            (30,0,1,1),(30,0,-1,1),(60,3,1,1),(60,4,-1,1),(60,1,1,1),
            (120,0,-1,2.26),(60,2,1,1),(60,4,-1,1)]
    # duration totals 16 seconds
    q=(t+16)%960
    for n,k,side,zoom in blocks:
        if q<n:break
        q-=n
    a=q/n
    main=.27 if k!=2 else .33
    b=max(0,1-abs(a-main)*7, (1-abs(a-.63)*9 if k==4 else 0))
    if zoom==1:return scene(k,a,t,side,'wide',1,b)
    scale=1+.5*(zoom-1)*(1-cos(min(1,a/.31)*pi))*(1 if a<.66 else .5+.5*cos(pi*(a-.66)/.34))
    return scene(k,a,t,side,'close',scale,b)
def frame(job):
    name,t=job
    if name=='MENU':a=menu((t+16)%240)
    if name=='SHOW':a=film(t)
    if name=='IDLE':a=scene(5,t/60,t,1,'play')
    if name=='HITS' or name=='LIVE':
        a=hit_pose((t//30)%5,t%30,1 if t>=150 else -1,'play' if name=='HITS' else 'wide')
    return pack(a)
def music(path):
    sr,z=wav.read(path)
    z=z[:sr*16].astype(float).mean(axis=1)/32768
    # Trim sub-bass, even out the backbeat and preserve presence on a piezo.
    sig=resample_poly(z,12000,sr)
    sig=sosfiltfilt(butter(2,70,fs=12000,btype='highpass',output='sos'),sig)
    mid=sosfiltfilt(butter(1,500,fs=12000,btype='highpass',output='sos'),sig)
    sig=np.tanh((sig+.72*mid)*2.35)
    sig[:24]*=np.linspace(0,1,24)
    sig[-48:]*=np.linspace(1,0,48)
    buf=np.clip(np.round(128+sig*120),5,250).astype(np.uint8)
    assert len(buf)==960*200
    wav.write('build/mix.wav',12000,np.tile(buf,2))
    return buf.tobytes()
if __name__=='__main__':
    Path('build').mkdir(exist_ok=True)
    jobs=[];offsets=[]
    for name,n in [('MENU',240),('SHOW',960),('IDLE',60),('HITS',300),('LIVE',300)]:
        offsets.append('constexpr uint16_t '+name+'_FRAME='+str(len(jobs))+';')
        jobs.extend([(name,f) for f in range(n)])
    with Pool(5) as pool:
        img=b''.join(pool.imap(frame,jobs,chunksize=12))
    assert len(img)==len(jobs)*1024
    samples=music(argv[1]) if len(argv)>1 else Path("src/beat.pcm").read_bytes()
    assert len(samples)==192000
    dat=img+samples+b'DABFX-01'
    dat+=b'\xff'*(-len(dat)%4096)
    offsets.extend(['constexpr uint32_t MUSIC_OFFSET='+str(len(img))+'UL;',
                    'constexpr uint32_t TAG_OFFSET='+str(len(img)+len(samples))+'UL;',
                    'constexpr uint16_t DATA_PAGE='+str(65536-len(dat)//256)+';'])
    print(*offsets,sep='\n')
    Path('build/assets.h').write_text('\n'.join(offsets)+'\n')
    Path('build/DabFX-data.bin').write_bytes(dat)
