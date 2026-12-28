"""Render a contact sheet and motion samples for the parent to review. Writes only to .work."""
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright
import os
import sys
from verify import check

def review(names):
    root = Path('.work').resolve()
    stage = root / 'redo'
    for name in names:
        assert name.isidentifier() or name.replace('_','').isalnum()
    previous = Path.cwd()
    try:
        os.chdir(stage)
        for name in names:
            check(name)
    finally:
        os.chdir(previous)
    times = (0, 100, 150, 230, 300, 390, 470, 590, 700, 820, 1200)
    film = Image.new('RGB', (len(times)*84, len(names)*84), 'white')
    art = Image.new('RGB', (780, len(names)*144), 'white')
    with sync_playwright() as p:
        browser = p.chromium.launch(channel='chrome')
        page = browser.new_page(viewport={'width':168,'height':168})
        page.route('**/*', lambda route: route.continue_() if route.request.url.startswith('file:') else route.abort())
        for row, name in enumerate(names):
            folder = stage/'icons'/name
            for i, file in enumerate([stage/'refs'/name/'source.png',folder/'concept.png',folder/'parts.png',folder/'icon.png',folder/'icon.png']):
                im = Image.open(file).convert('RGBA')
                im.thumbnail((24,24) if i==4 else (176,132), Image.Resampling.LANCZOS)
                art.paste(im,(i*184+(184-im.width)//2 if i<4 else 744,144*row+(144-im.height)//2),im)
            page.mouse.move(167,167)
            page.goto((folder/'icon.svg').as_uri())
            page.evaluate("""document.documentElement.setAttribute('width',168);
                document.documentElement.setAttribute('height',168);
                document.getAnimations().forEach(a=>a.pause())""")
            for col,t in enumerate(times):
                page.evaluate('t=>document.getAnimations().forEach(a=>a.currentTime=t)',t)
                frame = Image.open(BytesIO(page.screenshot(omit_background=True))).convert('RGBA')
                bounds = frame.getbbox()
                if bounds and (min(bounds[:2])==0 or max(bounds[2:])==168):
                    print('Check edges:',name,t,bounds)
                frame = frame.resize((84,84),Image.Resampling.LANCZOS)
                film.paste(frame,(84*col,84*row),frame)
        browser.close()
    art.save(root/'inspect.png')
    film.save(root/'frames.png')

if __name__=='__main__':
    review(sys.argv[1:])
