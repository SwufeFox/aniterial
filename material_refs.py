from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import csv,functools,sys
rows={r['name']:r for r in csv.DictReader(open('material/catalog.csv'))}
@functools.lru_cache
def font(style):
 return ImageFont.truetype(str(next(Path('.work/fonts').glob('MaterialIcons'+style+'-Regular.*'))),480)
def render(n):
 r=rows[n]
 for key,style in zip(list(r)[1:6],['Round','','Outlined','Sharp','TwoTone']):
  if r[key]:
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
