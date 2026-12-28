from zipfile import ZipFile, ZIP_DEFLATED
from pathlib import Path
from hashlib import sha256
import json
import numpy as np
from PIL import Image
build=Path('build')
package=build/'DabFX.arduboy'
info={
 "schemaVersion":4,
 "title":"Dab FX","version":"1.1","author":"OpenAI Codex","date":"2026-12-27",
 "description":"Dab under the rooftop moon. A starts a 32-second rhythm challenge. Tap Left or Right as each arrow crosses the box. B starts Jam. In Jam, use Left or Right for live dabs, A for slow motion and Up to freeze and step through the animation. Down toggles audio. B goes back. With sound on, hold Up at the title for a speaker test.",
 "genre":"Rhythm","license":"MIT","sourceUrl":"https://github.com/bateske/DabFX","contributors":[],
 "binaries":[{"device":"ArduboyFX","title":"Dab FX","filename":"DabFX.hex","flashdata":"DabFX-data.bin","cartimage":"cart.png"}]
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
with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=9) as z:
    z.writestr('info.json',json.dumps(info,indent=2,ensure_ascii=True))
    for fn in ['DabFX.hex','DabFX-data.bin','cart.png']+[s['filename'] for s in info.get('screenshots',[])]:
        z.write(build/fn,fn)
    z.write('LICENSE','DabFX-LICENSE.txt')
    z.write('deps/Arduboy2-master/LICENSE.txt','Arduboy2-LICENSE.txt')

digest=sha256(package.read_bytes()).hexdigest()
(build/'SHA256SUMS.txt').write_bytes(f'{digest}  {package.name}\n'.encode('ascii'))
