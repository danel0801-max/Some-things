import pandas as pd, re, ast, sys
S='/private/tmp/claude-501/s/059715008886/scratchpad'
df=pd.read_csv(f'{S}/data/msgs.csv',sep=';',encoding='utf-8-sig')
df['date']=pd.to_datetime(df['date']).dt.tz_convert('Europe/Moscow')
df=df.sort_values(['date','message_id'])
df['pid']=(df.date.diff().dt.total_seconds().fillna(999)>10).cumsum()
df['is_media']=df.message=='MediaMessage'
def txt(s): return ' '.join(x for x in s if x!='MediaMessage')
p=df.groupby('pid').agg(date=('date','min'),items=('message_id','size'),media=('is_media','sum'),
  views=('views','max'),react=('reactions_total','sum'),fwd=('forwards','max'),com=('comments','max'),
  forwarded=('forwarded','max'),text=('message',txt),first_id=('message_id','min')).reset_index(drop=True)
p['textlen']=p.text.str.len()
def fmt(r):
    if r.media==0: return 'Только текст'
    if r.media==1: return 'Текст + 1 фото/видео' if r.textlen else '1 фото/видео без текста'
    return 'Альбом с текстом' if r.textlen else 'Альбом без текста'
p['format']=p.apply(fmt,axis=1)
cats=[('Праздники и поздравления',r'поздравля|торжественные мероприятия, посвящ|летию|летием|утренник|с днём|с днем|новым \d* ?год|праздник|с 8 марта|с международным'),
 ('Абитуриентам и выпускникам',r'открытых дверей|учебно-воспитательн|учебный-воспитательн|зачислен|торжественный выпуск|курсанты 1|абитуриент|поступ|выпускник|первокурс|присяг|приемн|приёмн'),
 ('Сбор «Наследники Победы» (кадеты)',r'наследники победы|суворов|кадет|военно-спортивн|смотр|викторин|сборе'),
 ('Спорт',r'спорт|бокс|чемпионат|первенств|кубок|турнир|соревнован|самбо|борьб|дзюдо|стрельб|гто|марафон|забег'),
 ('Патриотика и память',r'побед|ветеран|мужества|памят|отечествен|героя|героев|сво\b|блокад'),
 ('Наука и учёба',r'конференц|правов|теоретик|чтения|конгресс|круглом столе|интеллектуальн|криминалист|науч|учен|олимпиад|семинар|круглый стол|занят|лекци|форум|диссерт'),
 ('Культура и творчество',r'фестивал|концерт|творч|щит и лира|конкурс|выставк|театр|музе'),
 ('Официальные мероприятия',r'министр|колокольцев|заместител|лебедев|совет|визит|делегац|совещан|кубышко|начальник'),
]
def cat(t):
    if not t.strip(): return 'Без текста (только медиа)'
    tl=t.lower()
    for n,rx in cats:
        if re.search(rx,tl): return n
    return 'Прочее'
p['cat']=p.text.map(cat)
p['emojiframe']=p.text.str.contains('❤️❤️❤️|🔺🔺|🌀🌀|♦️♦️|🌠🌠|💘💘|🟠🟠|🔴🔴')
p['sitelink']=p.text.str.contains('Подробнее')
rc={}
for s in df.reactions.dropna():
    for k,v in ast.literal_eval(s).items(): rc[k]=rc.get(k,0)+v
p.to_pickle(f'{S}/data/posts.pkl'); pd.Series(rc).sort_values(ascending=False).to_pickle(f'{S}/data/react.pkl')
if len(sys.argv)>1 and sys.argv[1]=='x':
    pd.set_option('display.width',250)
    q=p[p.date<'2026-03-30']
    print(len(p),len(q))
    for c in ['cat','format','emojiframe','sitelink','forwarded']:
        print(q.groupby(c).agg(n=('views','size'),med=('views','median'),react=('react','mean'),fwd=('fwd','mean')).round(1))
    q=q.assign(wd=q.date.dt.dayofweek,h=q.date.dt.hour,er=(q.react+q.fwd)/q.views)
    print(q.groupby('wd').agg(n=('views','size'),med=('views','median'),er=('er','mean')).round(3))
    print(q.groupby('h').agg(n=('views','size'),med=('views','median')).T)
    print(pd.Series(rc).sort_values(ascending=False).head(10))
    print(q.com.notna().groupby(q.date.dt.strftime('%Y-%m')).sum())
    print(q[q.cat=='Прочее'].text.str[:100].head(25).to_string())
    print(q.views.median(), q.react.median(), (q.react+q.fwd).sum()/q.views.sum())
    print(q.textlen.corr(q.views), q.media.corr(q.views))
