import pandas as pd, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.formula import ArrayFormula
from openpyxl.chart import BarChart, LineChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.utils import get_column_letter as L
exec(open('prep.py').read())
OUT=sys.argv[1]
EXPORT_DATE=pd.Timestamp('2026-04-06',tz='Europe/Moscow')
p=p.sort_values('date').reset_index(drop=True)
WD=['Пн','Вт','Ср','Чт','Пт','Сб','Вс']
F='Arial'
H=Font(name=F,bold=True,color='FFFFFF'); HF=PatternFill('solid',fgColor='1F4E78')
B=Font(name=F); BB=Font(name=F,bold=True); T=Font(name=F,bold=True,size=14); G=Font(name=F,color='008000'); NOTE=Font(name=F,italic=True,color='595959',size=9)
thin=Side(style='thin',color='BFBFBF'); BOX=Border(left=thin,right=thin,top=thin,bottom=thin)
wb=Workbook()
def hdr(ws,row,names,widths=None):
    for i,n in enumerate(names,1):
        c=ws.cell(row,i,n); c.font=H; c.fill=HF; c.alignment=Alignment(wrap_text=True,vertical='center',horizontal='center'); c.border=BOX
    if widths:
        for i,w in enumerate(widths,1): ws.column_dimensions[L(i)].width=w
def style(ws,r1,r2,c1,c2):
    for r in range(r1,r2+1):
        for c in range(c1,c2+1):
            cell=ws.cell(r,c); cell.border=BOX
            col=cell.font.color.rgb if (cell.font.color is not None and isinstance(cell.font.color.rgb,str)) else None
            cell.font=Font(name=F,bold=cell.font.bold,color=col)
def chartfix(ch,axes=True):
    ch.roundedCorners=False
    if ch.legend is not None: ch.legend.overlay=False
    if axes: ch.x_axis.delete=False; ch.y_axis.delete=False
# ---------- Посты
wsP=wb.active; wsP.title='Посты'
cols=['№','Дата и время (МСК)','Месяц','День недели','Час','Рубрика','Формат','Фото/видео, шт','Длина текста, симв.','Эмодзи-рамка','Ссылка «Подробнее на сайте»','Просмотры','Реакции','Репосты','Комментарии','Вовлечённость (ER)','Учитывать в просмотрах','Май 2025 (режим трансляции сбора)','ID первого сообщения','Начало текста']
hdr(wsP,1,cols,[5,17,9,7,6,30,22,9,10,9,11,11,9,9,9,11,11,12,10,70])
N=len(p); last=N+1
for i,r in p.iterrows():
    row=i+2
    fresh=(EXPORT_DATE-r.date).days<7
    clean=re.sub(r'\s+',' ',re.sub(r'\*\*|__','',r.text)).strip()
    vals=[i+1,r.date.tz_localize(None).to_pydatetime(),r.date.strftime('%Y-%m'),WD[r.date.weekday()],r.date.hour,r['cat'],r['format'],int(r.media),int(r.textlen),
          'Да' if r.emojiframe else 'Нет','Да' if r.sitelink else 'Нет',int(r.views),int(r.react),int(r.fwd),None if pd.isna(r.com) else int(r.com),
          f'=IFERROR((M{row}+N{row}+IF(O{row}="",0,O{row}))/L{row},0)','Нет' if fresh else 'Да',
          'Да' if (r.date.year==2025 and r.date.month==5) else 'Нет',int(r.first_id),clean[:200] or '(без текста)']
    for j,v in enumerate(vals,1):
        c=wsP.cell(row,j,v); c.font=B
    wsP.cell(row,2).number_format='dd.mm.yyyy hh:mm'; wsP.cell(row,16).number_format='0.0%'
    for j in (12,13,14): wsP.cell(row,j).number_format='#,##0'
wsP.freeze_panes='C2'; wsP.auto_filter.ref=f'A1:{L(len(cols))}{last}'
P=lambda col: f"'Посты'!${col}$2:${col}${last}"
OK=f'({P("Q")}="Да")'
def med(cond): return f'=IFERROR(MEDIAN(IF({cond}*{OK},{P("L")})),0)'
def grp(ws,start,keys,keycol,title,extra_first=None):
    """metric table for groups by column keycol of Посты"""
    hdr(ws,start,[title,'Публикаций','Медиана просмотров','Средние просмотры','Реакций на пост (сред.)','Репостов на пост (сред.)','ER (реакции+репосты+комм. / просмотры)'])
    for k,key in enumerate(keys):
        r=start+1+k; a=f'$A{r}'
        ws.cell(r,1,key)
        ws.cell(r,2,f'=COUNTIFS({P(keycol)},{a})')
        ws[f'C{r}']=ArrayFormula(f'C{r}',med(f'({P(keycol)}={a})'))
        ws.cell(r,4,f'=IFERROR(AVERAGEIFS({P("L")},{P(keycol)},{a},{P("Q")},"Да"),0)')
        ws.cell(r,5,f'=IFERROR(AVERAGEIFS({P("M")},{P(keycol)},{a}),0)')
        ws.cell(r,6,f'=IFERROR(AVERAGEIFS({P("N")},{P(keycol)},{a}),0)')
        ws.cell(r,7,f'=IFERROR((SUMIFS({P("M")},{P(keycol)},{a},{P("Q")},"Да")+SUMIFS({P("N")},{P(keycol)},{a},{P("Q")},"Да")+SUMIFS({P("O")},{P(keycol)},{a},{P("Q")},"Да"))/SUMIFS({P("L")},{P(keycol)},{a},{P("Q")},"Да"),0)')
        for c,f in zip('BCDEFG',['0','#,##0','#,##0','0.0','0.0','0.0%']): ws[f'{c}{r}'].number_format=f
    end=start+len(keys)
    style(ws,start+1,end,1,7)
    for c,w in zip('ABCDEFG',[34,12,14,14,14,14,18]): ws.column_dimensions[c].width=max(ws.column_dimensions[c].width or 0,w)
    return end
def bar(ws,anchor,title,cats_ref,data_ref,ytitle,horiz=False,w=18,h=8,color='2E75B6'):
    ch=BarChart(); ch.type='bar' if horiz else 'col'; ch.title=title; ch.y_axis.title=ytitle
    ch.add_data(data_ref,titles_from_data=True); ch.set_categories(cats_ref); ch.legend=None
    ch.series[0].graphicalProperties.solidFill=color; ch.width=w; ch.height=h
    ch.dataLabels=DataLabelList(); ch.dataLabels.showVal=True
    if horiz: ch.x_axis.scaling.orientation='maxMin'
    chartfix(ch); ws.add_chart(ch,anchor); return ch
def note(ws,cell,text):
    ws[cell]=text; ws[cell].font=NOTE; ws[cell].alignment=Alignment(wrap_text=False)
# ---------- Месяцы
wsM=wb.create_sheet('По месяцам'); wsM['A1']='Динамика по месяцам'; wsM['A1'].font=T
months=[m for m in sorted(p.date.dt.strftime('%Y-%m').unique()) if m!='2026-04']
endM=grp(wsM,3,months,'C','Месяц')
hdr(wsM,3,['Месяц','Публикаций','Медиана просмотров','Средние просмотры','Реакций на пост (сред.)','Репостов на пост (сред.)','ER (реакции+репосты+комм. / просмотры)','Сообщений в выгрузке'])
for k,m in enumerate(months):
    r=4+k; wsM.cell(r,8,int((df.date.dt.strftime('%Y-%m')==m).sum())).font=Font(name=F,color='0000FF'); wsM.cell(r,8).border=BOX
wsM.column_dimensions['H'].width=14
r=endM+2
wsM.cell(r,1,'Связь «сколько постов в месяц» ↔ «медиана просмотров» (корреляция)').font=BB
wsM.cell(r,3,f'=CORREL(B4:B{endM},C4:C{endM})').number_format='0.00'
wsM.cell(r+1,1,'То же без мая 2025').font=BB
wsM.cell(r+1,3,f'=CORREL(B4:B{endM-11 if False else 6},C4:C6)')  # placeholder, replaced below
# correlation without May: use two blocks via helper columns
wsM.cell(3,10,'Без мая 2025: публикаций').font=H; wsM.cell(3,10).fill=HF; wsM.cell(3,11,'Без мая 2025: медиана').font=H; wsM.cell(3,11).fill=HF
for k,m in enumerate(months):
    rr=4+k
    wsM.cell(rr,10,f'=IF(A{rr}="2025-05","",B{rr})'); wsM.cell(rr,11,f'=IF(A{rr}="2025-05","",C{rr})'); wsM.cell(rr,11).number_format='#,##0'
wsM.column_dimensions['J'].width=14; wsM.column_dimensions['K'].width=14
wsM.cell(r+1,3,f'=CORREL(J4:J{endM},K4:K{endM})').number_format='0.00'
note(wsM,f'A{r+3}','Апрель 2026 в таблицу не включён: там одна публикация, вышедшая в день выгрузки, её просмотры ещё не набрались.')
note(wsM,f'A{r+4}','Синие числа — подсчёт сообщений прямо из CSV (альбом из 10 фото = 10 сообщений). «Публикация» = сообщения, вышедшие с разницей не более 10 секунд (один альбом).')
ch=BarChart(); ch.title='Публикаций в месяц и медиана просмотров'; ch.y_axis.title='Публикаций'
ch.add_data(Reference(wsM,min_col=2,min_row=3,max_row=endM),titles_from_data=True); ch.set_categories(Reference(wsM,min_col=1,min_row=4,max_row=endM))
ch.series[0].graphicalProperties.solidFill='BDD7EE'
ln=LineChart(); ln.add_data(Reference(wsM,min_col=3,min_row=3,max_row=endM),titles_from_data=True); ln.y_axis.axId=200; ln.y_axis.title='Медиана просмотров'
ln.y_axis.crosses='max'; ln.series[0].graphicalProperties.line.solidFill='C00000'; ln.series[0].graphicalProperties.line.width=28000; ln.y_axis.delete=False; ln.y_axis.majorGridlines=None
ch+=ln; ch.width=26; ch.height=11; chartfix(ch); ch.legend.position='b'
wsM.add_chart(ch,f'A{r+6}')
ch2=LineChart(); ch2.title='Реакций и репостов на пост (в среднем)'
ch2.add_data(Reference(wsM,min_col=5,max_col=6,min_row=3,max_row=endM),titles_from_data=True); ch2.set_categories(Reference(wsM,min_col=1,min_row=4,max_row=endM))
ch2.width=26; ch2.height=9; chartfix(ch2); ch2.legend.position='b'
wsM.add_chart(ch2,f'A{r+29}')
corr_cell=f"'По месяцам'!C{r}"; corr_nomay=f"'По месяцам'!C{r+1}"
# ---------- Рубрики
wsC=wb.create_sheet('Рубрики'); wsC['A1']='Темы публикаций'; wsC['A1'].font=T
q=p[p.date<'2026-03-30']
catorder=list(q.groupby('cat').views.median().sort_values(ascending=False).index)
endC=grp(wsC,3,catorder,'F','Рубрика')
note(wsC,f'A{endC+2}','Рубрика определена по ключевым словам в тексте (список — на листе «Методика»). Порядок — по медиане просмотров. Рубрики с 2–3 постами статистически ненадёжны.')
bar(wsC,f'A{endC+4}','Медиана просмотров по рубрикам',Reference(wsC,min_col=1,min_row=4,max_row=endC),Reference(wsC,min_col=3,min_row=3,max_row=endC),'Просмотров',horiz=True,w=22,h=10)
bar(wsC,f'I{endC+4}','Сколько публикаций в каждой рубрике',Reference(wsC,min_col=1,min_row=4,max_row=endC),Reference(wsC,min_col=2,min_row=3,max_row=endC),'Публикаций',horiz=True,w=20,h=10,color='70AD47')
bar(wsC,f'A{endC+25}','Репостов на пост по рубрикам',Reference(wsC,min_col=1,min_row=4,max_row=endC),Reference(wsC,min_col=6,min_row=3,max_row=endC),'Репостов',horiz=True,w=22,h=10,color='ED7D31')
# ---------- Формат
wsF=wb.create_sheet('Формат и оформление'); wsF['A1']='Формат постов и стиль оформления'; wsF['A1'].font=T
fm=['Только текст','Альбом с текстом','Текст + 1 фото/видео','Альбом без текста','1 фото/видео без текста']
e1=grp(wsF,3,fm,'G','Формат')
e2=grp(wsF,e1+3,['Да','Нет'],'J','Эмодзи-рамка (ряды ❤️🔺🌀 в начале поста)')
e3=grp(wsF,e2+3,['Да','Нет'],'R','Пост вышел в мае 2025 (сбор «Наследники Победы»)')
# cross: emoji frame outside May
r0=e3+3
hdr(wsF,r0,['Проверка: эмодзи-рамка вне мая 2025','Публикаций','Медиана просмотров'])
for k,key in enumerate(['Да','Нет']):
    rr=r0+1+k; wsF.cell(rr,1,key)
    wsF.cell(rr,2,f'=COUNTIFS({P("J")},A{rr},{P("R")},"Нет")')
    wsF[f'C{rr}']=ArrayFormula(f'C{rr}',f'=IFERROR(MEDIAN(IF(({P("J")}=A{rr})*({P("R")}="Нет")*{OK},{P("L")})),"нет таких постов")'); wsF[f'C{rr}'].number_format='#,##0'
style(wsF,r0+1,r0+2,1,3)
note(wsF,f'A{r0+4}','Эмодзи-рамки, ночные посты и поток альбомов встречаются почти только в мае 2025. Поэтому по этим данным нельзя сказать, что именно «уронило» просмотры: все три фактора действовали одновременно.')
note(wsF,f'A{r0+5}','«Только текст» — сообщения без вложенного фото/видео; у них, как правило, превью ссылки на сайт.')
bar(wsF,'I3','Медиана просмотров по формату',Reference(wsF,min_col=1,min_row=4,max_row=e1),Reference(wsF,min_col=3,min_row=3,max_row=e1),'Просмотров',horiz=True,w=18,h=8)
bar(wsF,'I20','Реакций на пост по формату',Reference(wsF,min_col=1,min_row=4,max_row=e1),Reference(wsF,min_col=5,min_row=3,max_row=e1),'Реакций',horiz=True,w=18,h=8,color='ED7D31')
bar(wsF,'I37','Медиана просмотров: май 2025 против остальных месяцев',Reference(wsF,min_col=1,min_row=e2+4,max_row=e3),Reference(wsF,min_col=3,min_row=e2+3,max_row=e3),'Просмотров',w=18,h=8,color='C00000')
# ---------- Время
wsT=wb.create_sheet('День и время'); wsT['A1']='Когда выходят посты и как это влияет на просмотры'; wsT['A1'].font=T
eW=grp(wsT,3,WD,'D','День недели')
hours=sorted(p.date.dt.hour.unique())
eH=grp(wsT,eW+3,[int(h) for h in hours],'E','Час (МСК)')
r0=eH+3
hdr(wsT,r0,['Время выхода','Публикаций (все)','Медиана (все)','Публикаций (без мая 2025)','Медиана (без мая 2025)'])
for k,(lab,cond) in enumerate([('Днём 08:00–18:59',f'({P("E")}>=8)*({P("E")}<=18)'),('Вечером и ночью 19:00–07:59',f'(({P("E")}>=19)+({P("E")}<8))')]):
    rr=r0+1+k; wsT.cell(rr,1,lab)
    wsT.cell(rr,2,f'=SUMPRODUCT({cond}*1)')
    wsT[f'C{rr}']=ArrayFormula(f'C{rr}',f'=IFERROR(MEDIAN(IF({cond}*{OK},{P("L")})),0)')
    wsT.cell(rr,4,f'=SUMPRODUCT({cond}*({P("R")}="Нет"))')
    wsT[f'E{rr}']=ArrayFormula(f'E{rr}',f'=IFERROR(MEDIAN(IF({cond}*{OK}*({P("R")}="Нет"),{P("L")})),0)')
    for c in 'CE': wsT[f'{c}{rr}'].number_format='#,##0'
style(wsT,r0+1,r0+2,1,5)
dn_row=r0+1
note(wsT,f'A{r0+4}','Вывод по времени зависит от мая 2025: без него разница между днём и вечером исчезает. Время публикации отдельно от «режима трансляции» не влияет.')
bar(wsT,'I3','Публикаций по дням недели',Reference(wsT,min_col=1,min_row=4,max_row=eW),Reference(wsT,min_col=2,min_row=3,max_row=eW),'Публикаций',w=16,h=7,color='70AD47')
bar(wsT,'I18','ER по дням недели',Reference(wsT,min_col=1,min_row=4,max_row=eW),Reference(wsT,min_col=7,min_row=3,max_row=eW),'ER',w=16,h=7,color='ED7D31')
bar(wsT,'I33','Публикаций по часам (МСК)',Reference(wsT,min_col=1,min_row=eW+4,max_row=eH),Reference(wsT,min_col=2,min_row=eW+3,max_row=eH),'Публикаций',w=22,h=8,color='70AD47')
bar(wsT,'I50','Медиана просмотров по часу выхода',Reference(wsT,min_col=1,min_row=eW+4,max_row=eH),Reference(wsT,min_col=3,min_row=eW+3,max_row=eH),'Просмотров',w=22,h=8)
# ---------- Реакции
wsR=wb.create_sheet('Реакции'); wsR['A1']='Какие реакции ставят'; wsR['A1'].font=T
names={':red_heart:':'❤️ сердце',':fire:':'🔥 огонь',':thumbs_up:':'👍 лайк',':clapping_hands:':'👏 аплодисменты',':party_popper:':'🎉 хлопушка',':trophy:':'🏆 кубок','\U0001fae1':'🫡 салют',':smiling_face_with_hearts:':'🥰 влюблённый',':star-struck:':'🤩 восторг',':folded_hands:':'🙏 спасибо'}
hdr(wsR,3,['Реакция','Количество','Доля'],[22,12,10])
rs=pd.read_pickle(f'{S}/data/react.pkl'); top=rs.head(9); other=rs.iloc[9:].sum()
items=[(names.get(k,k),int(v)) for k,v in top.items()]+[('Остальные',int(other))]
for k,(n,v) in enumerate(items):
    rr=4+k; wsR.cell(rr,1,n); c=wsR.cell(rr,2,v); c.font=Font(name=F,color='0000FF')
    wsR.cell(rr,3,f'=B{rr}/$B${4+len(items)}').number_format='0.0%'
eR=4+len(items); wsR.cell(eR,1,'Всего').font=BB; wsR.cell(eR,2,f'=SUM(B4:B{eR-1})').font=BB
wsR.cell(eR+1,1,'Проверка: сумма столбца «Реакции» листа «Посты»'); wsR.cell(eR+1,2,f"=SUM({P('M')})")
style(wsR,4,eR+1,1,3)
note(wsR,f'A{eR+3}','Синие числа подсчитаны прямо из столбца reactions CSV (сумма по всем сообщениям).')
pie=PieChart(); pie.title='Структура реакций'; pie.add_data(Reference(wsR,min_col=2,min_row=3,max_row=eR-1),titles_from_data=True)
pie.set_categories(Reference(wsR,min_col=1,min_row=4,max_row=eR-1)); pie.dataLabels=DataLabelList(); pie.dataLabels.showPercent=True
pie.width=16; pie.height=10; chartfix(pie,axes=False); pie.legend.position='r'; wsR.add_chart(pie,'E3')
# engagement summary
hdr(wsR,eR+6,['Показатель вовлечённости','Значение'])
summ=[('Публикаций всего',f"=COUNT({P('L')})",'0'),
 ('Публикаций, где есть хотя бы 1 комментарий',f"=COUNTIF({P('O')},\">0\")",'0'),
 ('Комментариев за весь период',f"=SUM({P('O')})",'0'),
 ('Публикаций без единой реакции',f"=COUNTIF({P('M')},0)",'0'),
 ('Средний ER (реакции+репосты+комм. / просмотры)',f"=(SUM({P('M')})+SUM({P('N')})+SUM({P('O')}))/SUM({P('L')})",'0.0%'),
 ('Доля ❤️ среди всех реакций',f'=C4','0.0%')]
for k,(a,f,nf) in enumerate(summ):
    rr=eR+7+k; wsR.cell(rr,1,a); wsR.cell(rr,2,f).number_format=nf
style(wsR,eR+7,eR+6+len(summ),1,2); wsR.column_dimensions['A'].width=48
eng0=eR+7
# ---------- Топ
wsTop=wb.create_sheet('Топ постов'); wsTop['A1']='Самые заметные публикации'; wsTop['A1'].font=T
r=3
def toplist(title,key,r):
    wsTop.cell(r,1,title).font=BB; r+=1
    hdr(wsTop,r,['Место','Дата','Рубрика','Просмотры','Реакции','Репосты','Во сколько раз выше медианы просмотров','Начало текста'],[7,17,30,11,9,9,14,90])
    idx=p[p.date<'2026-03-30'].sort_values(key,ascending=False).head(10).index
    for k,i in enumerate(idx):
        rr=r+1+k; pr=i+2
        wsTop.cell(rr,1,k+1)
        for col,src in zip('BCDEFH','BFLMNT'):
            c=wsTop[f'{col}{rr}']; c.value=f"='Посты'!{src}{pr}"; c.font=G
        wsTop[f'B{rr}'].number_format='dd.mm.yyyy hh:mm'; wsTop[f'D{rr}'].number_format='#,##0'
        wsTop[f'G{rr}']=f"=D{rr}/'Выводы'!$C$8"; wsTop[f'G{rr}'].number_format='0.0"×"'
    style(wsTop,r+1,r+10,1,8); return r+12
r=toplist('Топ-10 по просмотрам','views',r)
r=toplist('Топ-10 по реакциям','react',r)
r=toplist('Топ-10 по репостам','fwd',r)
note(wsTop,f'A{r}','Зелёные ячейки — ссылки на строки листа «Посты». Пост от 06.04.2026 исключён (ещё набирает просмотры).')
# ---------- Методика
wsX=wb.create_sheet('Методика'); wsX['A1']='Как считалось'; wsX['A1'].font=T; wsX.column_dimensions['A'].width=30; wsX.column_dimensions['B'].width=120
rows=[('Источник','Messages_МосУ_МВД_России_имени_В_Я_Кикотя.csv — выгрузка сообщений Telegram-канала t.me/mosumvdofficial (2324 сообщения, 13.02.2025 – 06.04.2026). Предоставлен пользователем.'),
('Публикация','Альбом в Telegram выгружается как несколько сообщений. Сообщения, вышедшие с разницей ≤10 секунд, склеены в одну публикацию: просмотры и репосты — максимум по альбому, реакции — сумма, комментарии — максимум. Получилось 407 публикаций.'),
('Время','Переведено из UTC в московское (UTC+3).'),
('Подписчики','2829 — значение channel_members_count на момент выгрузки (одно для всех строк). Историю роста подписчиков файл не содержит.'),
('Просмотры','Просмотры в Telegram копятся несколько дней. Пост за 06.04.2026 (день выгрузки) исключён из расчёта просмотров (столбец «Учитывать» = «Нет»). Посты марта 2026 могли ещё немного добрать.'),
('Медиана','Основная мера просмотров — медиана, потому что один пост (встреча выпускников, 22 681 просмотр) сильно завышает среднее.'),
('ER','(реакции + репосты + комментарии) / просмотры.'),
('Эмодзи-рамка','В тексте есть ряды повторяющихся эмодзи (❤️❤️❤️, 🔺🔺, 🌀🌀, ♦️♦️, 🌠🌠, 💘💘, 🟠🟠, 🔴🔴).'),
('Рубрики','Первая подходящая по порядку:')]
for n,rx in cats: rows.append(('  '+n,rx.replace('|',', ')))
rows+=[('  Без текста (только медиа)','В публикации нет текста.'),('  Прочее','Не подошла ни одна рубрика.'),
('Ограничения','Рубрики по ключевым словам — приблизительная разметка. Май 2025 смешивает несколько факторов сразу (много постов, ночное время, эмодзи-рамки), их влияние по отдельности не разделить. Причины всплесков (например, внешние репосты) в файле не видны — это предположения.')]
for k,(a,b) in enumerate(rows):
    wsX.cell(3+k,1,a).font=BB; c=wsX.cell(3+k,2,b); c.font=B; c.alignment=Alignment(wrap_text=True,vertical='top')
# ---------- Выводы (first)
wsV=wb.create_sheet('Выводы',0); wsV['A1']='Анализ Telegram-канала МосУ МВД России имени В.Я. Кикотя (13.02.2025 – 06.04.2026)'; wsV['A1'].font=T
wsV.column_dimensions['A'].width=4; wsV.column_dimensions['B'].width=58; wsV.column_dimensions['C'].width=16; wsV.column_dimensions['D'].width=70; wsV.column_dimensions['E'].width=22
wsV['B3']='Ключевые цифры'; wsV['B3'].font=BB
kp=[('Подписчиков на момент выгрузки',f"='Посты'!$A$1*0+2829",'#,##0'),
    ('Сообщений в выгрузке (строк в CSV)','=2324','#,##0'),
    ('Публикаций (альбом = 1 публикация)',f"=COUNT({P('L')})",'#,##0'),
    ('Публикаций в месяц (в среднем, фев 2025 – мар 2026)',f"=SUM('По месяцам'!B4:B{endM})/COUNTA('По месяцам'!A4:A{endM})",'0.0'),
    ('Медиана просмотров на публикацию',med('1'),'#,##0'),
    ('Медиана просмотров / подписчики',"=C8/C4",'0%'),
    ('Средний ER',f"='Реакции'!B{eng0+4}",'0.0%')]
for k,(a,f,nf) in enumerate(kp):
    rr=4+k; wsV.cell(rr,2,a).font=B
    if f.startswith('=IFERROR(MEDIAN'): wsV[f'C{rr}']=ArrayFormula(f'C{rr}',f)
    else: wsV[f'C{rr}']=f
    wsV[f'C{rr}'].number_format=nf; wsV[f'C{rr}'].font=BB
wsV['C4']=2829; wsV['C4'].font=Font(name=F,bold=True,color='0000FF'); wsV['C4'].number_format='#,##0'
style(wsV,4,10,2,3)
hdr_r=12
for i,n in enumerate(['№','Вывод','Цифра-доказательство','Что именно показывает цифра','Где смотреть'],1):
    c=wsV.cell(hdr_r,i,n); c.font=H; c.fill=HF; c.border=BOX; c.alignment=Alignment(wrap_text=True,vertical='center')
mi=lambda m: 4+months.index(m)
ci=lambda c: 4+catorder.index(c)
V=[]
V.append(('Аудитория канала выросла: медиана просмотров поднялась примерно втрое — с февраля 2025 до пика осенью-зимой 2025/26.',
          f"='По месяцам'!C{mi('2025-11')}/'По месяцам'!C{mi('2025-02')}",'0.0"×"',"Медиана просмотров в ноябре 2025 к февралю 2025",'По месяцам — график'))
V.append(('С февраля 2026 охват снижается: медиана просмотров в марте 2026 заметно ниже пика (часть разницы — посты ещё добирают просмотры).',
          f"='По месяцам'!C{mi('2026-03')}/'По месяцам'!C{mi('2025-11')}-1",'+0%;-0%',"Изменение медианы: март 2026 к ноябрю 2025",'По месяцам'))
V.append(('Больше постов ≠ больше просмотров. В мае 2025 (сбор «Наследники Победы») канал выпустил рекордное число публикаций, но медиана просмотров стала минимальной за всё время.',
          f"='По месяцам'!C{mi('2025-05')}",'#,##0',"Медиана просмотров в мае 2025 (публикаций в месяц — максимум, см. «По месяцам»)",'По месяцам, Формат и оформление'))
V.append(('В месяцы, когда постов больше, каждый пост смотрят хуже. Связь сохраняется и без мая 2025, но месяцев всего 14, поэтому это тенденция, а не строгий закон.',
          f"={corr_cell}",'0.00',"Корреляция числа публикаций в месяц и медианы просмотров (от −1 до 1; без мая 2025 — на листе «По месяцам»)",'По месяцам'))
V.append(('Лучше всего смотрят посты для абитуриентов и выпускников (день открытых дверей, зачисление, выпуск, первокурсники).',
          f"='Рубрики'!C{ci('Абитуриентам и выпускникам')}",'#,##0',"Медиана просмотров рубрики «Абитуриентам и выпускникам»",'Рубрики'))
V.append(('Хуже всего — серийная фото-хроника кадетского сбора: много однотипных постов, мало просмотров и почти нет репостов.',
          f"='Рубрики'!C{ci('Сбор «Наследники Победы» (кадеты)')}",'#,##0',"Медиана просмотров рубрики «Сбор «Наследники Победы»»",'Рубрики'))
V.append(('Спорт — самая частая тема, но по просмотрам и репостам она средняя: количество спортивных новостей не даёт охвата.',
          f"='Рубрики'!B{ci('Спорт')}/'Выводы'!C6",'0%',"Доля спортивных публикаций от всех",'Рубрики'))
V.append(('Короткие текстовые посты со ссылкой собирают больше реакций, чем альбомы: лишние фото не повышают отклик.',
          f"='Формат и оформление'!E4/'Формат и оформление'!E5",'0.0"×"',"Во сколько раз реакций на «только текст» больше, чем на «альбом с текстом»",'Формат и оформление'))
V.append(('Оформление «эмодзи-рамками», ночные посты и поток альбомов использовались только в мае 2025 и совпали с провалом просмотров. Вне мая рамок нет — по этим данным их отдельный вред не доказать.',
          f"='Формат и оформление'!C{e1+4}/'Формат и оформление'!C{e1+5}",'0%',"Медиана просмотров постов с рамкой относительно постов без рамки",'Формат и оформление'))
V.append(('Время выхода само по себе почти не влияет: днём и вечером посты смотрят одинаково, если не считать май 2025. Основное окно публикаций — 17:00.',
          f"='День и время'!E{dn_row+1}/'День и время'!E{dn_row}",'0%',"Медиана вечерних/ночных постов к дневным (без мая 2025)",'День и время'))
V.append(('Аудитория пассивная: комментариев почти нет, вовлечённость около 2%, а реакции — в основном «сердце».',
          f"='Реакции'!B{eng0+2}",'0',"Комментариев за 14 месяцев на 400+ публикаций",'Реакции'))
V.append(('Канал работает как зеркало сайта: у большинства постов одинаковая подпись «Подробнее читайте на сайте» и один и тот же набор хэштегов.',
          f"=COUNTIF({P('K')},\"Да\")/C6",'0%',"Доля публикаций со ссылкой «Подробнее на сайте»",'Посты (фильтр по столбцу K)'))
V.append(('Самый просматриваемый пост — приглашение на встречу выпускников (29.08.2025): охват в ~15 раз выше обычного. Вероятно, его разослали по внешним чатам — такие темы способны расширять аудиторию.',
          f"='Топ постов'!G5",'0.0"×"',"Во сколько раз просмотры поста выше медианы",'Топ постов'))
for k,(a,f,nf,d,w) in enumerate(V):
    rr=hdr_r+1+k
    wsV.cell(rr,1,k+1); wsV.cell(rr,2,a); wsV[f'C{rr}']=f; wsV[f'C{rr}'].number_format=nf; wsV[f'C{rr}'].font=Font(name=F,bold=True,color='008000')
    wsV.cell(rr,4,d); wsV.cell(rr,5,w)
    for c in range(1,6):
        cell=wsV.cell(rr,c); cell.border=BOX; cell.alignment=Alignment(wrap_text=True,vertical='top',horizontal='center' if c in (1,3) else 'left')
        if c!=3: cell.font=B
end=hdr_r+len(V)
wsV.cell(end+2,2,'Рекомендации').font=BB
recs=['Делать меньше, но сильнее: вместо 5–10 альбомов с одного события — один пост-итог с лучшими фото.',
      'Чаще давать темы для абитуриентов и выпускников — они набирают больше всего просмотров и репостов.',
      'Писать собственный текст вместо шаблона «Подробнее на сайте» и добавлять повод для комментариев (вопрос, опрос).',
      'Отказаться от «эмодзи-рамок» и ночных публикаций — хуже от этого точно не станет, а пост выглядит аккуратнее.']
for k,t in enumerate(recs):
    c=wsV.cell(end+3+k,2,f'{k+1}. {t}'); c.font=B
    wsV.merge_cells(start_row=end+3+k,start_column=2,end_row=end+3+k,end_column=4)
note(wsV,f'B{end+8}','Зелёные цифры — формулы, считаются из листа «Посты»; если поменять данные там, выводы пересчитаются. Допущения — на листе «Методика».')
for ws in wb.worksheets:
    ws.sheet_view.showGridLines = ws.title in ('Посты',)
wsV['C5']=2324; wsV['C5'].font=Font(name=F,bold=True,color='0000FF'); wsV['C5'].number_format='#,##0'
wb.save(OUT); print('saved',OUT)
