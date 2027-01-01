"""Generate an unpublished Arabic short. Never accepts executable model output."""
import os, sys, json, urllib.request, subprocess, datetime, re
from pathlib import Path
from random import SystemRandom
here = Path(__file__).resolve().parent
themes = {
    'journey': ('https://quran.com/al-kahf/60', 'يتأمل سالم في قصة موسى عليه السلام وعزمه على بلوغ مجمع البحرين ولو طال سفره، ثم طلبه أن يتعلم ممن لقيه. الكهف ٦٠ إلى ٦٦. لا تجسد نبيا ولا تنسب إليه حوارا.'),
    'moon': ('https://science.nasa.gov/moon/moon-phases/', 'يرى سالم القمر في طريقه. القمر لا يصنع ضوءه بل يعكس ضوء الشمس. نرى أجزاء مختلفة من نصفه المضاء خلال دورانه حول الأرض.'),
    'parable': ('', 'قصة تحفيزية خيالية عن سالم وفانوسه في طريق جبلي قبيل الفجر. العبرة: '),
}
morals = ['الصبر','الاستمرار','التعلم من التعثر','مواجهة الخوف','طلب المساعدة','قيمة الوقت','التواضع','تغيير العادات','الامتنان','التأني']
def script(topic):
    source, brief = themes[topic]
    if topic == 'parable':
        brief += SystemRandom().choice(morals)
    prompt = ('اكتب تعليقاً صوتياً عربياً من خمسين إلى ستين كلمة فقط. بفصحى سهلة مناسبة للإلقاء. '
              'سالم مسافر معاصر يحمل فانوسا من الليل حتى الشروق. ابدأ بسؤال واختم بعبرة. '
              'دون عناوين أو تعليمات أو اقتباسات أو أحاديث أو تفاصيل تاريخية أو علمية إضافية. '
              'التزم حصرا بهذه المادة: ' + brief + ' تنويع الأسلوب رقم ' + str(datetime.date.today()))
    data = json.dumps({'contents':[{'parts':[{'text':prompt}]}]}).encode()
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent',
        data=data, headers={'Content-Type':'application/json','x-goog-api-key':os.environ['GEMINI_API_KEY']})
    with urllib.request.urlopen(req, timeout=55) as resp:
        result = json.load(resp)['candidates'][0]
    if result.get('finishReason') != 'STOP':
        raise ValueError('Incomplete generation')
    text = ' '.join(p['text'] for p in result['content']['parts'] if 'text' in p and not p.get('thought')).strip()
    if not 41 <= len(text.split()) <= 70 or len(re.findall('[ء-ي]',text))<100 or re.search(r'[#*<>\[\]{}]|https?://',text):
        raise ValueError('Invalid narration')
    return text, source
if __name__ == '__main__':
    topic = sys.argv[1]
    from library import selection,extras
    if topic=='demo':
        text,source=(here/'demo.txt').read_text(encoding='utf8').strip(),''
    else:
        text,source=selection(topic)
        if topic!='world' and os.getenv('GEMINI_API_KEY'):
            try:
                text,source=script(topic)
            except Exception:
                print('Using curated script after generation failure')
    flag=Path('garden.flag')
    if text==extras['parable'][0]:
        flag.touch()
    elif flag.exists():
        flag.unlink()
    Path('review.txt').write_text(text+'\n'+source+'\nللمراجعة فقط',encoding='utf8')
    os.environ.pop('GEMINI_API_KEY',None)
    if topic=='world':
        import asyncio
        from library import START,publishing_day
        from world import selected
        from world_voice import talk
        from world_render import make
        day=(publishing_day()-START).days
        if selected(day)!=(text,source):raise RuntimeError('Publishing day changed')
        asyncio.run(asyncio.wait_for(talk(day),timeout=450))
        make(day)
        sys.exit(0)
    from narration import narrate
    narrate(text)
    from season import SHORTS,LAB_TEXT
    if text in LAB_TEXT:
        from workshop import make
        make(*LAB_TEXT[text])
        sys.exit(0)
    if text in SHORTS:
        from vertical import encode
        encode(SHORTS[text][0])
        sys.exit(0)
    subprocess.run([sys.executable,str(here/'render.py')],check=True)
    from outro import append_outro
    append_outro()
