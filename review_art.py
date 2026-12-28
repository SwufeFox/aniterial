"""Render a contact sheet and motion samples for the parent to review. Writes only to .work."""
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright
import sys
from verify import check

def review(names):
    root = Path('.work').resolve()
    stage = root / 'redo'
    for name in names:
        assert name.isidentifier() or name.replace('_','').isalnum()
    times = (0, 100, 150, 230, 300, 390, 470, 590, 700, 820, 1200)
    film = Image.new('RGB', (len(times)*84, len(names)*84), 'white')
    art = Image.new('RGB', (900, len(names)*144), 'white')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome', args=['--disable-background-networking'])
        for name in names:
            check(name, browser, stage)
        page = browser.new_page(viewport={'width':168,'height':168})
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file:') else route.abort())
        for row, name in enumerate(names):
            folder = stage/'icons'/name
            refs = stage/'refs'/name
            cells = [(refs/'source.png', 84, 152, 132),
                     (folder/'concept.png', 252, 158, 132),
                     (folder/'parts.png', 441, 196, 132),
                     (refs/'official.png', 613, 100, 100),
                     (folder/'icon.png', 767, 150, 132),
                     (folder/'icon.png', 876, 24, 24)]
            for file,center,w,h in cells:
                with Image.open(file) as original:
                    if file.name == 'icon.png':
                        assert original.size == (512,512) and 'A' in original.getbands(), name
                        bounds = original.getbbox()
                        assert bounds and min(bounds[:2])>0 and max(bounds[2:])<512, (name,bounds)
                    im = original.convert('RGBA')
                im.thumbnail((w,h), Image.Resampling.LANCZOS)
                art.paste(im,(center-im.width//2,144*row+(144-im.height)//2),im)
            page.mouse.move(-20,-20)
            page.goto((folder/'icon.svg').as_uri())
            page.evaluate("""document.documentElement.setAttribute('width',168);
                document.documentElement.setAttribute('height',168);
                document.getAnimations().forEach(a=>a.pause())""")
            for t in sorted(set(times).union(range(0,801,20))):
                page.evaluate('t=>document.getAnimations().forEach(a=>a.currentTime=t)',t)
                frame = Image.open(BytesIO(page.screenshot(omit_background=True))).convert('RGBA')
                bounds = frame.getbbox()
                if bounds and (min(bounds[:2])==0 or max(bounds[2:])==168):
                    print('Check edges:',name,t,bounds)
                if t not in times:
                    continue
                col = times.index(t)
                frame = frame.resize((84,84),Image.Resampling.LANCZOS)
                film.paste(frame,(84*col,84*row),frame)
        browser.close()
    art.save(root/'inspect.png')
    film.save(root/'frames.png')

if __name__=='__main__':
    review(sys.argv[1:])
