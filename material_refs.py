from pathlib import Path
from io import BytesIO
from PIL import Image,ImageDraw,ImageFont
import base64,csv,functools,sys
rows={r['name']:r for r in csv.DictReader(open('material/catalog.csv'))}
@functools.lru_cache
def font(style):
 return ImageFont.truetype(str(next(Path('.work/fonts').glob('MaterialIcons'+style+'-Regular.*'))),480)

@functools.lru_cache(maxsize=1)
def two_tone_samples():
 """Render complete COLR glyphs, including their translucent layers, for visual reference."""
 from playwright.sync_api import sync_playwright
 path=next(Path('.work/fonts').glob('MaterialIconsTwoTone-Regular.*'))
 url='data:font/otf;base64,'+base64.b64encode(path.read_bytes()).decode()
 glyphs={n:chr(int(r['TwoTone'].split('|')[0],16)) for n,r in rows.items()
         if r['TwoTone'] and not any(r[k] for k in ('round','regular','Outlined','Sharp'))}
 # Pillow measures the solid foreground glyph only. Its bounds can clip
 # the much larger background layer of a partially charged battery.
 with sync_playwright() as p:
  browser=p.chromium.launch(channel='chrome',args=['--disable-background-networking'])
  page=browser.new_page()
  data=page.evaluate("""async ([url,glyphs])=>{
    const face=await new FontFace("MaterialReference","url("+url+")").load()
    document.fonts.add(face)
    const canvas=document.createElement("canvas")
    canvas.width=canvas.height=512
    const ctx=canvas.getContext("2d")
    ctx.font="480px MaterialReference"
    const samples={}
    for(const [name,codepoint] of Object.entries(glyphs)){
      ctx.fillStyle="#fff"
      ctx.fillRect(0,0,512,512)
      ctx.fillStyle="#202124"
      ctx.fillText(codepoint,16,496)
      samples[name]=canvas.toDataURL().split(",")[1]
    }
    return samples
  }""",[url,glyphs])
  browser.close()
 return {n:base64.b64decode(v) for n,v in data.items()}

def render(n):
 r=rows[n]
 for key,style in zip(list(r)[1:6],['Round','','Outlined','Sharp','TwoTone']):
  if r[key]:
   if style=='TwoTone':
    return Image.open(BytesIO(two_tone_samples()[n])).convert('RGB')
   f=font(style)
   im=Image.new('RGB',(512,512),'white')
   d=ImageDraw.Draw(im)
   char=chr(int(r[key].split('|')[0],16))
   x,y,a,b=d.textbbox((0,0),char,font=f)
   d.text(((512-a-x)//2,(512-b-y)//2),char,font=f,fill='#202124')
   return im
def prepare(n,folder_name=None):
 folder_name=folder_name or n
 for folder in ['icons','refs']:(Path(folder)/folder_name).mkdir(exist_ok=True)
 render(n).save('refs/'+folder_name+'/source.png')
if __name__=='__main__':
 for n in sys.argv[1:]:prepare(n)
