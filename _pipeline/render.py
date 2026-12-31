# Adapted from howseen-ai/claude-motion-design examples/howseen-launch/render.py (MIT)
import asyncio, shutil, subprocess, sys
from pathlib import Path
from playwright.async_api import async_playwright
import os
HERE=Path(os.environ.get('WORK','.')).resolve(); URL=(HERE/os.environ.get('FILM','film.html')).as_uri()
FPS,SUB=30,3; T=float(os.environ.get('T','36')); W=int(os.environ.get('W','1080')); H=int(os.environ.get('H','1920')); SUBDIR=os.environ.get('SUBDIR','sub'); OUTV=os.environ.get('OUTV','out/video.mp4')
async def open_page(p):
    b=await p.chromium.launch(args=['--force-color-profile=srgb','--font-render-hinting=none','--disable-threaded-animation','--run-all-compositor-stages-before-draw'])
    pg=await b.new_page(viewport={'width':W,'height':H})
    msgs=[]; pg.on('pageerror',lambda e:print('PAGEERR',e))
    await pg.goto(URL); await pg.wait_for_function('window.ready===true',timeout=60000); return b,pg
async def shot(pg,t,path,fmt='png'):
    await pg.evaluate(f'window.seek({t})')
    await pg.evaluate('new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
    el=await pg.query_selector('#stage'); await el.screenshot(path=str(path),type=fmt,**({'quality':92} if fmt=='jpeg' else {}))
async def probe(ts):
    out=HERE/'probe'; shutil.rmtree(out,ignore_errors=True); out.mkdir()
    async with async_playwright() as p:
        b,pg=await open_page(p)
        for i,t in enumerate(ts): await shot(pg,t,out/f'p_{i:02d}.png')
        await b.close()
    rows=-(-len(ts)//6)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(out/'p_%02d.png'),'-vf',f'scale=300:-1,tile=6x{rows}:padding=6:color=white','-frames:v','1',str(out/'sheet.png')],check=True)
async def frames(a,z):
    sub=HERE/SUBDIR; sub.mkdir(exist_ok=True)
    offs=[(j-(SUB-1)/2)*0.5/(FPS*SUB) for j in range(SUB)]
    async with async_playwright() as p:
        b,pg=await open_page(p)
        for i in range(a,z):
            for j,o in enumerate(offs): await shot(pg,min(T-1e-3,max(0,i/FPS+o)),sub/f's_{i*SUB+j:06d}.jpg','jpeg')
        await b.close()
def encode():
    (HERE/'out').mkdir(exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(FPS*SUB),'-i',str(HERE/SUBDIR/'s_%06d.jpg'),'-vf',f"tmix=frames={SUB},select='eq(mod(n\\,{SUB})\\,{SUB-1})',setpts=N/{FPS}/TB",'-r',str(FPS),'-c:v','libx264','-crf','16','-pix_fmt','yuv420p',str(HERE/OUTV)],check=True)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='probe': asyncio.run(probe([float(x) for x in sys.argv[2:]]))
    elif c=='frames': asyncio.run(frames(int(sys.argv[2]),int(sys.argv[3])))
    elif c=='encode': encode()
