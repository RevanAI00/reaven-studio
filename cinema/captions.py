import os
from PIL import ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
fontpath='C:/Windows/Fonts/arialbd.ttf' if os.name=='nt' else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def visual(line):
    return get_display(arabic_reshaper.reshape(line))

# The subtitles already contain shaped glyphs in visual order. Do not run bidi twice.
from functools import lru_cache
@lru_cache(maxsize=128)
def caption_font(line):
    for size in range(76, 29, -2):
        face=ImageFont.truetype(fontpath,size,layout_engine=ImageFont.Layout.BASIC)
        left,_,right,_=face.getbbox(line,stroke_width=6)
        if right-left<=900:
            return face
    raise ValueError('Caption exceeds safe width')

if __name__ == '__main__':
    from PIL import Image, ImageDraw
    import unicodedata
    test = visual('كيف تتصرف حين تصبح')
    assert unicodedata.normalize('NFKC',test) == 'حبصت نيح فرصتت فيك'
    for line in (test, visual('قادرًا على ردّ الإساءة'), visual('الاستمرار والمثابرة')):
        font=caption_font(line)
        assert font.layout_engine == ImageFont.Layout.BASIC
        image=Image.new('L',(1080,220))
        ImageDraw.Draw(image).text((540,110),line,font=font,anchor='mm',fill=255,stroke_width=6)
        x,_,right,_=image.getbbox()
        assert x>=80 and right<=1000
    print('Arabic captions passed')
