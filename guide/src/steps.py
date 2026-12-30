"""組み立て手順のデータ。部品番号はCADの部品表（公式STEPの並び）と同じ。"""
import numpy as np
X,Y,Z=np.eye(3)
def make(C):
    """C: dict(name=id->部品名, grp=id->まとまり, fam=指ごとの対応, head=id->ねじ頭の向き, th=親指の軸)"""
    ch=[];sc=[]
    def chap(t): ch.append(t)
    def page(t,html): sc.append(dict(ch=len(ch)-1,t=t,html=html))
    def act(t,d,vis,acts,az,el,w='',ck=(),lab=(),fit=None,see=(),wire=()):
        out=[];at=0.
        for a in acts:
            a=dict(a);a.setdefault('dur',1.1);a['at']=at;at+=a['dur']*.8+(.12*(len(a['p'])-1) if a.get('screw') else 0);out.append(a)
        sc.append(dict(ch=len(ch)-1,t=t,d=d,w=w,vis=[v for v in dict.fromkeys(vis) if v not in {p for a in acts for p in a['p']}],act=out,az=az,el=el,ck=list(ck),lab=list(lab),fit=fit,see=list(see),wire=list(wire)))
    mv=lambda p,d,L=45:dict(p=list(p) if isinstance(p,(list,tuple)) else [p],d=[float(v) for v in np.array(d)*L])
    scr=lambda *p:dict(p=list(p),screw=1,d=[[float(v) for v in C['head'][i]*22] for i in p],dur=.9)
    # ---------------------------------------------------------------- 準備
    chap('はじめに')
    act('完成の姿','MIDAS Hand 左手 A1 を、1画面に1動作で組みます。青は右手と同じ印刷部品、紫は左手専用の印刷部品、橙は今動かす部品です。',C['all'],[],250,52,
        w='CADの寸法どおりに動く図です。左手の実物はまだ製作していません。実物と違う所があれば、そこで止めて確かめてください。')
    page('そろえる物',C['html_parts'])
    page('ねじ・ピン・ベアリング',C['html_screws'])
    page('圧入する前に',C['html_press'])
    page('モーター13個のIDを決める',C['html_ids'])
    F=C['fam']; nm={'index':'人差し指','middle':'中指','ring':'薬指'}; base={'index':4,'middle':7,'ring':10}
    horn=[F[f][k] for f in F for k in('hA','hB','hC')]+C['T']['horns']
    act('ホーンを180°で取り付ける','モーターの角度をちょうど180°にしてから、ホーンを付属の M2×6 皿ねじ（FHS）1本で止めます。13個とも同じです。',C['servos']+C['cases'],[scr(*horn)],250,30,
        ck=['13個とも、ホーンを付けた状態で180°になっている','モーターにIDを書いたシールを貼った'],w='ホーンの形はモーターのCADに含まれています。4つ穴が縦横にそろう向きで付けます。')
    # ---------------------------------------------------------------- 指
    for f in('index','middle','ring'):
        q=F[f];b=base[f];A,B_,D=f'ID{b+2}',f'ID{b+1}',f'ID{b}';chap(nm[f]); c=q['x']
        g=lambda *k:[i for n in k for i in(q[n] if isinstance(q[n],list) else [q[n]])]
        note={'index':'左手の人差し指は、右手の薬指と同じ位置に付きます。モジュール自体は右手の指と同じ物です。','middle':'','ring':'左手の薬指は、右手の人差し指と同じ位置に付きます。'}[f]
        act(f'{B_} に MCPロールホーンを付ける',f'{B_}（曲げ）のモーターの端に Finger_MCP_Roll_Horn を当て、M2×4 なべねじ2本で止めます。',g('sB','hB'),[mv(q['rh'],-Y),scr(*q['s_rh_B'])],300,25,w=note)
        act(f'{A} をつなぐ',f'{A}（左右の開き）のモーターを上から置いてホーンを Roll_Horn に合わせ、下から M2×4 なべねじ4本で止めます。モーターは180°のままにします。',g('sB','hB','rh','s_rh_B','hA','cA'),[mv(g('sA')+g('hA','cA'),q['dA']),scr(*q['s_rh_A'])],300,-28,ck=['180°の時に、2つのモーターがまっすぐ並ぶ'])
        act('ベアリングを受け側に入れる','MR117 ベアリング1個を Finger_MCP_Roll_Bearing_Holder の丸いくぼみに、奥で止まるまで押し込みます。',g('rb'),[mv(q['b_rb'],q['db_rb'],25)],300,-25)
        act('受け側をかぶせる',f'ベアリングを {A} の軸に合わせてかぶせ、M2×4 なべねじ3本で {B_} に、M2×6 キャップねじ2本で Roll_Horn に止めます。',g('sA','hA','cA','sB','hB','rh','s_rh_B','s_rh_A'),[mv(g('rb','b_rb'),Z),scr(*q['s_rb_B']),scr(*q['s_rb_rh'])],300,35,w='かぶせる前に、ケーブルを Roll_Horn と受け側の決まった溝に通します。挟まないこと。')
        act('ケーブルをしまってケースを閉じる',f'{A} と {B_} を X3P ケーブルでつなぎます。余った分は {B_} のケースの中に収め、モーターのケースねじで閉じます。',g('sA','hA','cA','sB','hB','rh','s_rh_B','s_rh_A','rb','b_rb','s_rb_B','s_rb_rh'),[],300,35,
            wire=[dict(p=[q['pA'],q['pB']],c='#d91a1f')],w='赤い点線はつなぐ順番です。実際の通り道と長さはCADに無いので、実物で合わせます。',ck=['ケーブルを挟んでいない','指を開いても閉じても、ケーブルが突っ張らない'])
        done=g('sA','hA','cA','sB','hB','rh','s_rh_B','s_rh_A','rb','b_rb','s_rb_B','s_rb_rh')
        act(f'{D} に Servo_Horn を付ける',f'{D}（指先の曲げ）のモーターの側面に Servo_Horn を当て、付属の M1.7×4 ねじ2本で止めます。',g('sC','hC'),[mv(q['sh'],X),scr(*q['s_sh_C'])],325,20,w='もともと付いているケースねじを2本外し、その穴を使って止めます。')
        act('もう一方の受けにベアリングを入れる','MR117 ベアリング1個を Servo_Bearing_Holder のくぼみに押し込みます。',g('sbh'),[mv(q['b_sbh'],q['db_sbh'],25)],q['az_sbh'],15)
        act(f'{B_} につなぐ',f'Servo_Horn を {B_} のホーンに合わせ、M2×4 なべねじ4本で止めます。',done+g('hC','s_sh_C'),[mv(g('sC','hC','sh','s_sh_C'),Y),scr(*q['s_sh_B'])],325,20,ck=[f'{B_} が180°の時に、指がまっすぐになっている'])
        act('反対側を受ける',f'ベアリングの付いた Servo_Bearing_Holder を反対側から {B_} の軸にはめ、M1.7×4 ねじ2本で {D} に止めます。',done+g('sC','hC','sh','s_sh_C','s_sh_B'),[mv(g('sbh','b_sbh'),-X),scr(*q['s_sbh_C'])],215,20,ck=['指を手で曲げて、引っかからない',f'{B_} と {D} を X3P ケーブルでつなぎ、余りを {B_} の中に収めた'])
        done2=done+g('sC','hC','sh','s_sh_C','s_sh_B','sbh','b_sbh','s_sbh_C')
        act('リンクの根元に小さいベアリングを入れる','681X ベアリング2個を Finger_DIP_Linkage_Base の穴に、左右から1個ずつ入れます。',g('lb'),[mv(q['b_lb'][0],X,18),mv(q['b_lb'][1],-X,18)],320,10)
        act('リンクをピンでつなぐ','Finger_DIP_Linkage を合わせて治具に置き、1.5×8 mm ピン1本を中央まで押します。',g('lb','b_lb'),[mv(q['ln'],Y,35),mv(q['p_lb'],X,28)],320,10,w='治具のふたをのせて1本目を押し、次に別のピンを押し棒にして中央まで入れます。押し棒のピンは抜きます。',ck=['リンクが軽く動く'])
        act('指先に小さいベアリングを入れる','681X ベアリング4個を Finger_DIP に入れます。上の2個は横板用で外側から、下の2個はリンク用で溝の内側から入れます。',g('dip'),[mv(q['b_dip'][0],X,18),mv(q['b_dip'][1],-X,18),dict(p=[q['b_dip'][2]],d=[-4.2,0,0],v=[0,-22,0],dur=1.4),dict(p=[q['b_dip'][3]],d=[4.2,0,0],v=[0,-22,0],dur=1.4)],320,-10,see=g('dip'))
        act('リンクと指先をつなぐ','リンクの先を Finger_DIP の溝に入れて治具に置き、左右から 1.5×8 mm ピンを1本ずつ押します。',g('ln','lb','b_lb','p_lb'),[mv(g('dip','b_dip'),Y,40),mv(q['p_dip'][0],X,30),mv(q['p_dip'][1],-X,30)],320,-10,w='片側を押したら治具ごと裏返し、反対側から2本目を押します。',ck=['指先が軽く動く'])
        act('横板にピンを入れる','2枚の横板（Finger_Side_Phlange_Horn と Bearing_Holder）に、1.5×8 mm ピンを外側から1本ずつ押します。',g('ph','pb'),[mv(q['p_ph'],X,28),mv(q['p_pb'],-X,28)],320,15)
        act('横板にベアリングを入れる','MR117 ベアリング1個を Finger_Side_Phlange_Bearing_Holder の丸いくぼみに押し込みます。',g('pb','p_pb'),[mv(q['b_pb'],q['db_pb'],25)],q['az_pb'],15)
        link=g('lb','b_lb','ln','p_lb','dip','b_dip','p_dip')
        act(f'指先を {D} に付ける',f'リンクの根元を {D} の上に置き、M2×4 なべねじ4本で止めます。',done2,[mv(link,Z),scr(*q['s_lb'])],300,30)
        act('ホーン側の横板を付ける',f'ピンを指先のベアリングに差し込みながら横板を {D} のホーンに合わせ、M2×4 なべねじ4本で止めます。',done2+link+g('s_lb'),[mv(g('ph','p_ph'),X),scr(*q['s_ph'])],325,20,ck=[f'{D} は180°のまま、指がまっすぐ'])
        act('反対側の横板を付ける','ベアリング側の横板を反対から合わせ、2枚の横板を M2×6 キャップねじ1本でつなぎます。',done2+link+g('s_lb','ph','p_ph','s_ph'),[mv(g('pb','p_pb','b_pb'),-X),scr(*q['s_side'])],215,15,ck=['指先を手で曲げ伸ばしして、引っかからない'])
        fin=done2+link+g('s_lb','ph','p_ph','s_ph','pb','p_pb','b_pb','s_side')
        act('触覚センサーを付ける','DF53 ケーブルをセンサー（PX6AX-GEN3-DP-S2015-Elite）に差し、指先の通り道に通してから、M1.4×4 キャップねじ4本で止めます。',fin,[mv(q['sen'],-Z,30),scr(*q['s_sen'])],300,-18,fit=g('dip','sen','ph'))
        act('触覚ケーブルを押さえる','指先の窓に Finger_Wire_Fixture を入れ、M2×4 なべねじ1本でケーブルを押さえます。',fin+g('sen','s_sen'),[mv(q['wf'],Z,25),scr(*q['s_wf'])],300,40)
        act('触覚ケーブルを根元まで通す','横板のフックに押し込み、リンクの根元と MCP の部品をいったん緩めて、内側の溝に通します。通したら締め直します。',fin+g('sen','s_sen','wf','s_wf'),[],240,35,wire=[dict(p=q['tac'],c='#1a47e6')],w='青い点線は公式の通し方を表した模式図です。長さは実物で合わせます。',ck=['指を最後まで曲げ伸ばししても、ケーブルが突っ張らない','緩めたねじを全部締め直した'])
    # ---------------------------------------------------------------- 親指
    chap('親指');T=C['T'];t=lambda *k:[i for n in k for i in(T[n] if isinstance(T[n],list) else [T[n]])];U,V,W=C['th']  # U=ホーン側, V=指先側, W=背中側
    azh,elh=C['view'](U*1+W*.8-V*.3);azb,elb=C['view'](-U*1+W*.7);azw,elw=C['view'](W+U*.4-V*.3)
    act('ID0 に指先を付ける','Thumb_DIP_1 を ID0 のホーンに合わせ、M2×4 なべねじ4本で止めます。',t('s0','h0'),[mv(T['d1'],V),scr(*T['s_d1'])],azh,elh,w='左手では、親指の先の部品は右手と同じ物を裏返して使います。図と同じ面が上に来るように置いてください。',ck=['ID0 が180°の時に、指先がまっすぐ'])
    act('ベアリングを入れる','MR117 ベアリング1個を Thumb_DIP_2 のくぼみに押し込みます。',t('d2'),[mv(T['b_d2'],T['db_d2'],25)],*C['view'](T['db_d2']+W*.4))
    act('反対側を受ける','Thumb_DIP_2 を反対側から軸にはめ、M2×6 キャップねじ2本で Thumb_DIP_1 に止めます。',t('s0','h0','d1','s_d1'),[mv(t('d2','b_d2'),-U),scr(*T['s_d2'])],azb,elb)
    act('ID0 に Servo_Horn を付ける','ID0 の根元側に Servo_Horn を当て、M1.7×4 ねじ2本で止めます。',t('s0','h0','d1','s_d1','d2','b_d2','s_d2'),[mv(T['sh'],U),scr(*T['s_sh0'])],azh,elh)
    act('Servo_Bearing_Holder にベアリングを入れる','MR117 ベアリング1個を押し込みます。',t('sbh'),[mv(T['b_sbh'],T['db_sbh'],25)],*C['view'](T['db_sbh']+W*.4))
    tip=t('s0','h0','d1','s_d1','d2','b_d2','s_d2','sh','s_sh0')
    act('ID1 につなぐ','Servo_Horn を ID1 のホーンに合わせ、M2×4 なべねじ4本で止めます。',t('s1','h1'),[mv(tip,V),scr(*T['s_sh1'])],azh,elh,ck=['ID1 が180°の時に、2つのモーターがまっすぐ並ぶ'])
    tip+=t('s1','h1','s_sh1')
    act('反対側を受ける','Servo_Bearing_Holder を反対側からはめ、M1.7×4 ねじ2本で ID0 に止めます。',tip,[mv(t('sbh','b_sbh'),-U),scr(*T['s_sbh'])],azb,elb)
    tip+=t('sbh','b_sbh','s_sbh')
    act('ID0 と ID1 の配線','X3P ケーブルでつなぎ、余りを ID0 のケースの中に収めて閉じます。',tip,[],azw,elw,wire=[dict(p=T['w01'],c='#d91a1f')],w='赤い点線はつなぐ順番です。左手では ID0・ID1 が裏返るので、コネクターの向きと長さを必ず実物で確かめてください。',ck=['ケーブルを挟んでいない','親指を曲げ伸ばししても突っ張らない'])
    act('CMC固定具を付ける','左手専用の Thumb_CMC_Fixture を ID1 の根元に合わせ、M1.7×4 ねじ4本と M2×4 なべねじ3本で止めます。',tip,[mv(T['fx'],T['dfx']),scr(*T['s_fx1b']),scr(*T['s_fx1'])],*C['view'](-V*.8+W*.6+U*.3),w='先に ID1 から来るケーブルを、固定具の配線穴に通しておきます。',see=t('fx'))
    tip+=t('fx','s_fx1b','s_fx1')
    act('ID2 を付ける','ID2 を固定具に入れ、M1.7×4 ねじ4本と M2×4 なべねじ2本で止めます。',tip,[mv(t('s2','h2'),T['d2s']),scr(*T['s_fx2b']),scr(*T['s_fx2'])],*C['view'](-V*.8+W*.8),ck=['ID1 と ID2 の間のケーブルを約25 mm 残し、余りを ID2 の中に収めた'])
    tip+=t('s2','h2','s_fx2b','s_fx2')
    act('根元の軸受けにベアリングを入れる','左手専用の Thumb_CMC_Joint_Bearing_Holder に MR117 ベアリング2個を入れます。向きの違うくぼみが2か所あります。',t('cb'),[mv(T['b_cb'][0],T['db_cb'][0],25),mv(T['b_cb'][1],T['db_cb'][1],25)],*C['view'](T['db_cb'][0]+T['db_cb'][1]+X*.2),see=t('cb'))
    act('ID3 に根元のホーンを付ける','左手専用の Thumb_CMC_Joint_Servo_Horn を ID3 のホーンに合わせ、M2×4 なべねじ4本で止めます。',t('s3','h3'),[mv(T['ch'],T['dch']),scr(*T['s_ch3'])],*C['view'](T['dch']+Z*.6+X*.4),ck=['ID3 は180°'])
    act('ID2 を根元に付ける','ID2 のホーンを根元のホーンに合わせ、下から M2×4 なべねじ4本で止めます。',t('s3','h3','ch','s_ch3'),[mv(tip,T['dtip'],55),scr(*T['s_ch2'])],*C['view'](-Z*.7-Y*.6+X*.4),ck=['ID2 は180°','ID2 と ID3 の間のケーブルの余りを ID3 の中に収めた'])
    tip+=t('s3','h3','ch','s_ch3','s_ch2')
    act('根元の軸受けをかぶせる','ベアリングを ID2 と ID3 の軸に合わせてはめ、M2×6 キャップねじ4本で根元のホーンに止めます。',tip,[mv(t('cb','b_cb'),T['dcb']),scr(*T['s_cb'])],*C['view'](Z*.9+Y*.5+X*.3),w='CADの計算では、まっすぐ動かすと軸の縁にわずかに当たります。根元のホーンのねじを少し緩め、傾けて両方の軸にはめてから締め直します。右手と左右対称の形です。左手の実物では未確認です。',ck=['親指の4つの関節が、手で軽く動く'])
    tip+=t('cb','b_cb','s_cb')
    act('触覚センサーを付ける','DF53 ケーブルを親指用センサー（PX6AX-GEN3-DP-M2826-Omega）に差し、通り道に通してから M1.4×4 キャップねじ3本で止めます。',tip,[mv(T['sen'],T['dsen'],30),scr(*T['s_sen'])],*C['view'](W+V*.6))
    tip+=t('sen','s_sen')
    act('指先でケーブルを押さえる','Thumb_Wire_Fixture_1 を M2×4 なべねじ1本で止めます。',tip,[mv(T['w1'],W,25),scr(*T['s_w1'])],azw,elw)
    tip+=t('w1','s_w1')
    act('配線ガイドを付ける','Thumb_Wire_Fixture_2 を ID0 と ID1 に1個ずつ、M2×4 なべねじ2本ずつで止めます。',tip,[mv(T['w2'],W,25),scr(*T['s_w2'])],azw,elw)
    tip+=t('w2','s_w2')
    act('根元のガイドを付ける','Thumb_Wire_Fixture_3 を軸受けの上に置き、M2×4 なべねじ2本で止めます。',tip,[mv(T['w3'],Z,25),scr(*T['s_w3'])],*C['view'](Z+Y*.5+X*.2))
    tip+=t('w3','s_w3')
    act('触覚ケーブルの余りを確かめる','ガイドにケーブルを通し、親指を最後まで動かして長さを決めます。',tip,[],azw,elw,wire=[dict(p=T['tac'],c='#1a47e6')],w='青い点線は通す順番の模式図です。長さは実物で合わせます。',ck=['4つの関節を最後まで動かしても、突っ張らない'])
    # ---------------------------------------------------------------- 掌
    chap('掌と基板');P=C['P'];p=lambda *k:[i for n in k for i in(P[n] if isinstance(P[n],list) else [P[n]])]
    hand=p('bot')
    for f in('middle','index','ring'):
        L=C['finger_all'][f]
        act(f'{nm[f]}を掌に付ける',f'左手専用の Palm_Bottom に{nm[f]}を上から入れ、手首側から M2×6 キャップねじ4本で止めます。',hand,[mv(L,Z,60),scr(*P['s_'+f])],250,42,w={'middle':'4本のうち2本は、まっすぐのドライバーが手首側の壁に当たります。L形の短い六角レンチで締めてください。','index':'4本のうち1本は、まっすぐのドライバーが壁に当たります。L形の短い六角レンチで締めてください。','ring':'4本のうち1本は、まっすぐのドライバーが壁に当たります。L形の短い六角レンチで締めてください。'}[f],fit=p('bot')+C['F_base'][f],ck=['人差し指が親指の側にある'] if f=='index' else [])
        hand=hand+L+P['s_'+f]
    act('親指を掌に付ける','親指を上から入れ、ID3 を M2×6 キャップねじ2本で掌の壁に止めます。',hand,[mv(tip,Z,60),scr(*P['s_th'])],215,45,fit=p('bot')+t('s3','ch'),w='右手はここが4本ですが、左手は2本です。ID3 を裏返して使うため、壁側に来るねじ穴が2つしかないからです。残りは Palm_Top の4本で止めます。2本とも L形の短い六角レンチを使います。',ck=['壁側のねじ穴が本当に2つか、モーターの実物で確かめた'])
    hand+=tip+P['s_th']
    act('親指の触覚ケーブルを掌で押さえる','Thumb_Wire_Fixture_4 を M2×4 なべねじ2本で止めます。1本締めて親指を動かし、余りを確かめてから2本目を締めます。',hand,[mv(P['w4'],-X,25),scr(*P['s_w4'])],175,40,fit=p('w4')+t('s3'))
    hand+=p('w4','s_w4')
    act('基板を2枚重ねる','下の基板に PCB_Fixture をのせ、USB Type-C のある基板を重ねます。',p('cb'),[mv(P['pcbf'],Z,25),mv(P['tb'],Z,40)],240,35,w='基板は右手と同じ重ね方です。左右反転した並びにはなりません。')
    page('基板につなぐ線',C['html_boards'])
    act('基板を掌に入れる','掌の四隅のガイドに合わせて入れます。USB Type-C の口は手首側に向けます。M1.6×16 キャップねじ4本で止めます。',hand,[mv(p('cb','pcbf','tb'),Z,55),scr(*P['s_pcb'])],250,50,fit=p('bot'),ck=['触覚ケーブル4本を、名前どおりの口に差した','USB Type-C ケーブルが抜き差しできる'])
    hand+=p('cb','pcbf','tb','s_pcb')
    act('Palm_Top を付ける','左手専用の Palm_Top をのせ、M2×6 キャップねじ9本で止めます。親指の根元の4本は ID3 に直接入ります。',hand,[mv(P['top'],Z),scr(*P['s_top'])],245,48,fit=p('bot','top'),w='人差し指と親指のモーターの線を挟みやすい場所です。のせる前に線を内側へ寄せます。',ck=['線を挟んでいない'])
    hand+=p('top','s_top')
    act('指の触覚ケーブルを押さえる','Palm_Wire_Fixture を M2×4 なべねじ2本で止めます。',hand,[mv(P['pwf'],Z,25),scr(*P['s_pwf'])],250,45,fit=p('top'),ck=['指3本を最後まで曲げ伸ばししても、触覚ケーブルが突っ張らない'])
    hand+=p('pwf','s_pwf')
    act('Palm_Cover を付ける','左手専用の Palm_Cover をかぶせ、M2×6 キャップねじ5本で止めます。',hand,[mv(P['cov'],Z),scr(*P['s_cov'])],245,45,fit=p('bot','cov'),w='触覚ケーブルを溝に入れてからかぶせます。')
    hand+=p('cov','s_cov')
    act('電源ハブを置く','U2D2 電源ハブに主ケーブルを差し、四角いスペーサー（U2D2_Mounting_Lock）3個と M2×6 キャップねじ3本で止めます。',hand,[mv(P['hub'],Z,45),mv(P['lock'],Z,25),scr(*P['s_hub'])],245,48,fit=p('cov','hub'),see=p('hub'),ck=['主ケーブルを差した','電源の線の極性を確かめた'],w='電源はまだ入れません。')
    hand+=p('lock','hub','s_hub')
    act('ふたを閉じる','Palm_Cover_Cap を上から押してはめます。ねじは使いません。',hand,[mv(P['cap'],Z,40)],245,40,fit=p('cov','hub'),ck=['線を挟んでいない'])
    hand+=p('cap')
    act('掌のやわらかい板を付ける','左手専用の Palm_TPU_Palm（TPU）を掌側から当て、M2×6 キャップねじ6本で止めます。',hand,[mv(P['tpu'],-Z),scr(*P['s_tpu'])],290,-40,fit=p('bot','tpu'),w='ねじの頭が表面とそろった所で止めます。締めすぎると板がつぶれます。')
    hand+=p('tpu','s_tpu')
    chap('動作の確認')
    act('組み上がり','電源を入れる前に、全部の関節を手で動かします。',hand,[],250,52,ck=['13関節とも引っかからない','ケーブルが外に出ていない','ねじの余りが部品表と合っている'])
    page('初めて電源を入れる',C['html_first'])
    return ch,sc,hand
