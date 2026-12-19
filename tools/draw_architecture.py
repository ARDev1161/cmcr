"""Generate the architecture poster from an actual 3D point set, stdlib only."""
from html import escape
from math import cos, sin, pi, sqrt
from pathlib import Path

W,H=1600,880
PALETTE=["#68e6ea","#f6b869","#87e1a9","#c69bff"]
N=300
lines=[]
def out(s): lines.append(s)
def text(x,y,s,size=18,color="#eaf1ff",weight=400,anchor="start",space=0):
    out(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" letter-spacing="{space}">{escape(s)}</text>')
def rect(x,y,w,h,fill,edge="none",r=14):
    out(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{edge}"/>')
def path(d,color="#708cb5",width=1.6,dash=False,arrow=False):
    opts=(' stroke-dasharray="6 6"' if dash else '')+(' marker-end="url(#arrow)"' if arrow else '')
    out(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{width}"{opts}/>')
def card(x,y,num,title,desc,color):
    rect(x,y,271,68,"#101e32","#263c55",12)
    rect(x+13,y+13,38,42,"#1a2c44",r=8)
    text(x+32,y+39,num,15,color,700,"middle")
    text(x+63,y+26,title,17,"#f3f7ff",700)
    text(x+63,y+49,desc,13,"#a2b4cd")

def dot(a,b):return sum(x*y for x,y in zip(a,b))
def rot(v):
    x,y,z=v; ay=-.40; ax=.32
    u=x*cos(ay)+z*sin(ay); w=-x*sin(ay)+z*cos(ay)
    return u,y*cos(ax)-w*sin(ax),y*sin(ax)+w*cos(ax)
def point(i):
    z=1-2*(i+.5)/N; q=sqrt(1-z*z);a=i*pi*(3-sqrt(5))
    return (q*cos(a),q*sin(a),z)

out(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="arch-title arch-desc">')
out('<title id="arch-title">CMCR — архитектура непрерывного резервуара</title><desc id="arch-desc">Четыре потока через планируемые порты, граф на поверхности сферы, затем выходные считыватели. Реализован только фиксированный шаг ядра и локальные связи.</desc>')
out('''<defs>
 <radialGradient id="ambient" cx="50%" cy="49%" r="70%"><stop stop-color="#142e48"/><stop offset="100%" stop-color="#091321"/></radialGradient>
 <radialGradient id="shell" cx="32%" cy="26%" r="77%"><stop stop-color="#265777"/><stop offset="65%" stop-color="#16364d"/><stop offset="100%" stop-color="#102338"/></radialGradient>
 <radialGradient id="glow"><stop stop-color="#147396" stop-opacity=".32"/><stop offset="100%" stop-color="#147396" stop-opacity="0"/></radialGradient>
 <pattern id="dots" width="23" height="23" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".65" fill="#7dabc2" opacity=".16"/></pattern>
 <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#8aa6c7"/></marker>
 </defs>''')
out(f'<rect width="{W}" height="{H}" fill="url(#ambient)"/><rect width="{W}" height="{H}" fill="url(#dots)"/>')
out('<g font-family="DejaVu Sans, sans-serif">')
text(54,62,"CMCR",45,"#f2f7ff",700)
text(56,105,"Архитектура непрерывного резервуара",23)
text(56,139,"Цифровой граф на поверхности сферы · концепт M0-A",15,"#a4bdcf")
rect(1194,43,350,58,"#112936","#2a636b")
text(1214,69,"ГОТОВО · CPU-ЯДРО",15,"#7ce6d5",700,space=1)
text(1214,90,"Остальной контур — проект",13,"#a9cbd0")
path("M 55 166 H 1545","#36516b",1)
text(56,206,"ВХОДНЫЕ ПОТОКИ",15,"#b9cce0",700,space=1.6)
text(1273,206,"ВЫХОДЫ · ПОСЛЕ M0",15,"#b9cce0",700,space=1.3)
text(800,204,"ОБЩЕЕ СОСТОЯНИЕ  x(t)",16,"#9ee5ec",700,"middle",1.0)
in_cards=[("01","Зрение","Кадры → признаки"),("02","Слух","Аудио → признаки"),("03","Проприоцепция","Поза, IMU и состояние"),("04","Текст","Редкие события")]
out_cards=[("01","Экран","Состояние / визуальный ответ"),("02","Динамики","Звук / речь"),("03","Приводы","Только за пределами M0"),("04","Чат","Текстовый ответ")]
for i,y in enumerate((234,332,430,528)):
    card(55,y,*in_cards[i],PALETTE[i])
    card(1273,y,*out_cards[i],"#b8c5e2")
    ym=y+34
    path(f"M 326 {ym} H 350 V 397 H 374",PALETTE[i],1.5,True)
    path(f"M 1212 397 H 1246 V {ym} H 1270","#7894ba",1.5,True,True)
rect(374,345,165,105,"#162942","#496384",12)
text(456,373,"Метки времени",16,"#e6f1ff",700,"middle")
text(456,396,"Ввод и порты",15,"#bfd7ee",400,"middle")
text(456,422,"ПЛАН M0",11,"#8fabcd",700,"middle",.9)
rect(1051,345,161,105,"#162942","#496384",12)
text(1131,373,"Считывание",16,"#e6f1ff",700,"middle")
text(1131,396,"из общего x(t)",14,"#bfd7ee",400,"middle")
text(1131,422,"ПЛАН M0",11,"#8fabcd",700,"middle",.9)
path("M 539 397 H 588","#86abc7",2,True,True)
path("M 1011 397 H 1049","#86abc7",2,True,True)

cx,cy,r=800,431,205
out(f'<circle cx="{cx}" cy="{cy}" r="277" fill="url(#glow)"/>')
out(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#shell)" stroke="#4d8b9f" stroke-width="1.45"/>')
p=[point(i) for i in range(N)]; v=[rot(q) for q in p]
ports=[tuple(c/sqrt(3) for c in v) for v in [(1,1,1),(-1,-1,1),(1,-1,-1),(-1,1,-1)]]
assert all(abs(dot(x,y)+1/3)<1e-12 for i,x in enumerate(ports) for y in ports[i+1:])
def proj(q):x,y,z=q;s=(1+.085*z);return (cx+r*x*s,cy-r*y*s)
def line3(a,b,col,op,w):
    x,y=proj(a); xx,yy=proj(b)
    out(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{xx:.2f}" y2="{yy:.2f}" stroke="{col}" stroke-opacity="{op:.2f}" stroke-width="{w}"/>')
links=set()
for i in range(N):
    for j in sorted((j for j in range(N) if j!=i),key=lambda j:-dot(p[i],p[j]))[:4]:
        links.add(tuple(sorted((i,j))))
for i,j in sorted(links,key=lambda e:(v[e[0]][2]+v[e[1]][2],e)):
    z=(v[i][2]+v[j][2])*.5
    line3(v[i],v[j],"#94d5e6" if z>=0 else "#92bada",.19+.36*z if z>=0 else .095,.9 if z>=0 else .55)
for i in sorted(range(N),key=lambda i:v[i][2]):
    dep=v[i][2]; x,y=proj(v[i])
    ds=[dot(p[i],t) for t in ports]
    zone=ds.index(max(ds))
    hot=max(ds)>.88
    col=PALETTE[zone] if hot else ("#d8f3ff" if dep>=0 else "#88adc5")
    op=(.86+.11*dep if hot else .48+.46*dep) if dep>=0 else (.46 if hot else .20)
    size=(3.3+1.15*max(0,dep)) if hot else (1.3+1.13*max(0,dep))
    out(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{size:.2f}" fill="{col}" opacity="{op:.2f}"/>')
text(cx,660,"Четыре центра портов — вершины тетраэдра, угол между ними 109,47°.",14,"#b3cedd",400,"middle")
text(cx,683,"Работает ядро состояния; входные и выходные порты пока не подключены.",13,"#9ab6ca",400,"middle")
path("M 55 712 H 1545","#36516b",1)
for x,w,title,d1,d2 in [
    (55,470,"01   ТАКТ СИМУЛЯЦИИ","Шаг 10 мс в модельном времени.","Молчание не обнуляет состояние."),
    (565,470,"02   ДВА МАСШТАБА ПРОВЕРКИ","4 096 узлов · 60 000 шагов; 16 384 · 1 000.","Один синтетический импульс, затем тишина."),
    (1075,470,"03   СЛЕДУЮЩИЙ ЭТАП","Причинное подключение синтетических потоков.","Диагностическое считывание, без робота.")
]:
    rect(x,738,w,103,"#0f2133","#284459",13)
    text(x+17,766,title,14,"#84d5d5",700,space=.55)
    text(x+17,794,d1,14)
    text(x+17,818,d2,12,"#a9bfd1")
out("</g></svg>")
dest=Path(__file__).resolve().parents[1]/"docs/cmcr-architecture-3d.svg"
dest.write_text("\n".join(lines)+"\n",encoding="utf-8")

# One separated input/output pair; repeat per modality in a real experiment.
lines.clear()
out('<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="730" viewBox="0 0 1600 730" role="img" aria-labelledby="ports-title">')
out('<title id="ports-title">CMCR — две раскладки входов и выходов</title>')
out('''<defs>
 <radialGradient id="shell" cx="32%" cy="26%" r="77%"><stop stop-color="#28587a"/><stop offset="100%" stop-color="#0c2131"/></radialGradient>
 <marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="#8aa6c7"/></marker></defs>''')
out('<rect width="1600" height="730" fill="#0c1929"/><g font-family="DejaVu Sans, sans-serif">')
text(54,67,"CMCR / Где ставить ввод и считывание",33,"#f3f8ff",700)
text(56,103,"Одна из четырёх групп показана крупно. Её центр — одна из вершин тетраэдра.",17,"#b6ccdb")
for x,title,subtitle in [(55,"A   Ввод в пятне, считывание кольцом","Первый кандидат · один полюс и зазор между узлами"),
                         (815,"B   Считывание на противоположной стороне","Контроль · диаметрально противоположные центры пятен")]:
    rect(x,135,730,463,"#122339","#2e4561",16)
    text(x+26,174,title,22,"#e6f6ff",700)
    text(x+26,202,subtitle,14,"#a8c7db")
def paint_pair(cx, ring):
    cy=390;r=151
    out(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#shell)" stroke="#427388" stroke-width="1.5"/>')
    tilt = 0.0 if ring else -1.2661
    vv=[(x*cos(tilt)+z*sin(tilt), y, -x*sin(tilt)+z*cos(tilt)) for x,y,z in p]
    def P(q):return cx+r*q[0],cy-r*q[1]
    for i,j in sorted(links,key=lambda e:(vv[e[0]][2]+vv[e[1]][2],e)):
        q0,q1=vv[i],vv[j];x,y=P(q0);xx,yy=P(q1)
        opacity=.43 if q0[2]+q1[2]>0 else .095
        out(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{xx:.2f}" y2="{yy:.2f}" stroke="#96c9e2" stroke-opacity="{opacity}" stroke-width=".75"/>')
    ordered=sorted(range(N),key=lambda i:-p[i][2])
    inlet=set(ordered[:11])
    # Same number of diagnostic readout taps in either case.
    outlet=set(ordered[27:27+18]) if ring else set(ordered[-18:])
    for i in sorted(range(N),key=lambda i:vv[i][2]):
        z=vv[i][2];x,y=P(vv[i]);col="#9bc5dd";op=.24 if z<0 else .57
        if i in inlet: col=PALETTE[0];op=.98
        if i in outlet: col=PALETTE[1];op=.93 if z>=0 else .62
        s=4.2 if i in inlet or i in outlet else 1.7
        out(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{s}" fill="{col}" opacity="{op}"/>')
    if ring:
        path(f"M {cx-171} 342 H {cx-93}",PALETTE[1],1.2,True)
        text(cx-228,330,"Кольцо",14,PALETTE[1],700)
        path(f"M {cx+47} 396 H {cx+167}",PALETTE[0],1.2,True)
        text(cx+177,401,"Ввод",14,PALETTE[0],700)
    else:
        text(cx-226,400,"Ввод",14,PALETTE[0],700)
        text(cx+167,400,"Считывание",14,PALETTE[1],700)
        path(f"M {cx-174} 395 H {cx-142}",PALETTE[0],1.2,True)
        path(f"M {cx+141} 395 H {cx+163}",PALETTE[1],1.2,True)
paint_pair(420,True)
paint_pair(1180,False)
text(420,572,"Ввод и считывание не используют одни и те же узлы.",15,"#c4d7e7",400,"middle")
text(1180,572,"Дальние узлы показаны через полупрозрачную сетку.",15,"#c4d7e7",400,"middle")
rect(55,619,1490,80,"#14293b","#30506a",13)
text(77,648,"СРАВНИТЬ ПРИ ОДИНАКОВЫХ УСЛОВИЯХ",14,"#86dedf",700,space=.7)
text(77,675,"Те же входы, число узлов считывания, граф и усиление. Измерить задержку, затухание и восстановление сигнала после паузы.",15,"#deeefa")
out("</g></svg>")
dest.with_name("cmcr-port-layouts.svg").write_text("\n".join(lines)+"\n",encoding="utf-8")
