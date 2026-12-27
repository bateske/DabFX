from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
import json
import numpy as np
from PIL import Image
build=Path('build')
name="DabFX"
# (device key, firmware). The FX comes first: some tools only read the first binary.
# "ArduboyMini" is the key for both the FX-C and the Mini, which share their wiring.
firmware=[("ArduboyFX","DabFX-FX.hex","Dab FX"),("ArduboyMini","DabFX-Mini.hex","Dab FX (FX-C and Mini)")]
info={
 "schemaVersion":4,
 "title":"Dab FX","version":"1.0","author":"OpenAI Codex","date":"2026-12-27",
 "description":"Dab under the rooftop moon. A starts a 32-second rhythm challenge. Tap Left or Right as each arrow crosses the box. B starts Jam. In Jam, use Left or Right for live dabs, A for slow motion and Up to freeze and step through the animation. Down toggles audio. B goes back.",
 "genre":"Rhythm","license":"MIT","sourceUrl":"https://github.com/bateske/DabFX","contributors":[],
 "binaries":[{"device":device,"title":title,"filename":fn,"flashdata":"DabFX-data.bin","cartimage":"cart.png"} for device,fn,title in firmware]
}
def still(fn,rom=0,real=None):
    if real is None:
        data=(build/'DabFX-data.bin').read_bytes()
        pixels=np.unpackbits(np.frombuffer(data,dtype='uint8',count=1024,offset=1024*rom).reshape(8,1,128),axis=1,bitorder='little').reshape(64,128)
        im=Image.fromarray(pixels*255)
    else:im=Image.open(real)
    im.convert('1',dither=Image.Dither.NONE).save(build/fn)
still('cart.png',0)
if (Path("src/stills/title.pgm")).exists():
    for fn in ['title','play','jam']:
        still(fn+'.png',real=Path("src/stills")/(fn+".pgm"))
    info['screenshots']=[{'filename':f+'.png','title':f.title()} for f in ['title','play','jam']]
    still("cart.png",real=Path("src/stills/title.pgm"))
def package(out,binaries):
    with ZipFile(build/out,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
        z.writestr('info.json',json.dumps(dict(info,binaries=binaries),indent=2,ensure_ascii=True))
        for fn in [b['filename'] for b in binaries]+['DabFX-data.bin','cart.png']+[s['filename'] for s in info.get('screenshots',[])]:
            z.write(build/fn,fn)
        z.write('deps/Arduboy2-master/LICENSE.txt','Arduboy2-LICENSE.txt')
package('DabFX.arduboy',info['binaries'])
# Arduboy Web Tools installs the first binary of a package whatever the board, so the
# FX-C and Mini also get a package with only theirs.
package('DabFX-FXC-Mini.arduboy',[b for b in info['binaries'] if b['device']=='ArduboyMini'])
