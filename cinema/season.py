from pathlib import Path
import json
from editions import FICTION_LABEL
root=Path(__file__).parent
sources=dict(row.split() for row in (root/'sources.txt').read_text(encoding='utf8').splitlines())
rows=[line.split('|') for part in (1,21) for line in (root/f'{part}.txt').read_text(encoding='utf8').splitlines()]
SHORTS={}
for i,(title,hook,body,cta,world,item) in enumerate(rows,1):
    label=sources.get(str(i),'لغز' if 8<=(i-1)%20<12 else FICTION_LABEL)
    SHORTS[' '.join((hook,body,cta))]=(i,title,label)
BONUS=json.loads((root/'bonus.json').read_text(encoding='utf8'))
SPECIAL={text:(title,label) for text,(_,title,label) in SHORTS.items()}
SPECIAL.update({text:(title,FICTION_LABEL) for title,text in BONUS})
# Keep first ten days and the original order. Mix in one new short per day, then alternate days.
INSERTS=dict(zip([3*d+1 for d in range(10,50)]+[3*d+1 for d in range(51,372,2)],SPECIAL,strict=True))

LAB=[row.split('|') for row in (root/'workshop.txt').read_text(encoding='utf8').splitlines()]
LAB_LABEL='ورشة سالم | تجربة قصيرة'
def settings(i,r):
    # A permutation of the 10 x 10 grid per apparatus.
    x,y=divmod(r,10)
    a,b=(x+3*y)%10,(2*x+7*y)%10
    if r==0 and i<=6:return [(16,216),(8,25),(54,9),(38,37),(130,1),(3,76)][i-1]
    return [(8+a,148+10*b),(4+a,12+2*b),(12+a*4,5+b),(17+a*3,20+b*3),
            (55+a*7,1+b),(2+a,39+b*4),(1+a,3+b),(30+10*a,155+10*b),
            (10+a,20+b),(42+a*5,90+b*7),(1+a,11+b),(3+a,40+b*11)][i-1]
def episode(i,r):
    row=LAB[i-1].copy()
    if r:
        a,b=settings(i,r)
        challenge=[
        f'جرّب {a} طيّات، والمسافة في الرسم {b} وحدة. وين يبدأ الانحناء؟',
        f'حول كل مركز {a} دوائر. نصف قطر الجيران الكبار {b} وحدة. وين الأكبر؟',
        f'نصف قطر البالون {a} وحدة، وعرض الأنبوب {b}. راقب اتجاه الهواء.',
        f'امتداد الجناح {a} وحدة، وارتفاعه {b}. وين الخط الأطول؟',
        f'مسافة السحب {a} وحدة، وعدد الكرات {b}. كم يرتفع الصندوق؟',
        f'راقب القرص وهو يلف {a} مرّات. عرض السمكة {b} وحدة. متى تندمج الصورتان؟',
        f'في الثانية {a} قطرات، ولمدة {b} ثواني. احسب المجموع قبل سالم.',
        f'درجة الخلفية اليسرى {a}، واليمنى {b}. أي مربع أفتح؟',
        f'للترس الأول {a} أسنان وللثاني {b}. أي واحد يتم دورة أسرع؟',
        f'عرض السكة فوق {a} وحدة، وطول العارضة {b}. هل تتطابق العارضتان؟',
        f'وزن الأول {a} وحدات ووزن الثاني {b}. توقع الطرف اللي ينزل.',
        f'عدد الجزر {a}، وسرعة الشريط {b} وحدة في الثانية. في أي اتجاه يتحرك القارب؟'][i-1]
        row[0]+=f' | تحدي {a} و{b}'
        row[1]=challenge
        if i==7:row[4]=f'إذا ثبت المعدل، يصير المجموع {a*b} قطرة. جرّب تحسبها من جديد مع العداد.'
        if i==5:row[4]=f'ارتفع الصندوق {a} وحدة. البكرة الثابتة تغيّر اتجاه السحب، وكل ما زدنا عدد الكرات زاد الجهد.'
        if i==9:row[4]=f'بعد {b} دورة للأول، يكمل الثاني {a} دورة بالعكس. تقدر تكتشف السبب من عدد الأسنان.'
        if i==11:row[4]=f'الفرق {b-a} وحدات. الصندوق الثاني ينزل، ولما نبدّل مكانه تنزل كفته الجديدة.'
    return row
LAB_TEXT={' '.join(episode(i,r)[1:]):(i,r) for r in range(100) for i in range(1,13)}
SPECIAL.update({text:(episode(*key)[0],LAB_LABEL) for text,key in LAB_TEXT.items()})
def daily(day,topic):
    r,k=divmod(day-1,6)
    index=((6,2,4,8,10,12) if topic=='parable' else (1,3,5,7,9,11))[(k+(r*3 if topic=='moon' else r*2))%6]
    return ' '.join(episode(index,r)[1:]),LAB_LABEL
