"""画面の文言、表のページ、英訳 / UI strings, table pages, and the Japanese-to-English table."""
import re,pathlib,json
CR='<a href="https://midas-hand.com/">MIDAS Hand</a> (RoMeLa, UCLA)'
UI=dict(
ja=dict(title='MIDAS Hand 左手 A1 組み立て手順書',legend=['右手と同じ印刷部品','左手専用の印刷部品','今動かす部品'],hint='ドラッグで回す・ホイールで拡大',all='1ページで見る',prev='戻る',next='次へ',again='もう一度見る',back='1画面ずつに戻る',
  credit='元の設計と組み立て手順：MIDAS Hand（midas-hand.com）。設計は CERN-OHL-P-2.0、手順の文章は CC BY 4.0。左手 A1 用に変更しています。非公式の派生品です。'),
en=dict(title='MIDAS Hand Left A1 Assembly Guide',legend=['Printed part shared with the right hand','Left-hand-only printed part','Part moving in this step'],hint='Drag to rotate, scroll to zoom',all='View on one page',prev='Back',next='Next',again='Play again',back='Back to step view',
  credit='Original design and assembly procedure: MIDAS Hand (midas-hand.com). Hardware CERN-OHL-P-2.0, procedure text CC BY 4.0. Modified for the left hand A1. Unofficial derivative.',
  js={'おわり':'Done','次へ':'Next','（全体 ':' (overall ','）':')'}))
T=lambda h,rows:'<table><tr>'+''.join(f'<th>{x}</th>' for x in h)+'</tr>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'</table>'
SC=[('M2x6_SHS','M2×6'),('M2x4_PHS','M2×4'),('M1.7x4_CHS','M1.7×4'),('M2x6_FHS','M2×6'),('M1.4x4_SHS','M1.4×4'),('M1.6x16_SHS','M1.6×16'),('M1.5x8_Dowel_Pin','1.5×8 mm'),('MR117','MR117-2RS (7×11×3 mm)'),('Finger_Bearing_ID1.5_OD4_Th2','681XZZ (1.5×4×2 mm)')]
KJ=['キャップねじ（SHS）','なべねじ（PHS）','チーズねじ（CHS）','皿ねじ（FHS）','キャップねじ（SHS）','キャップねじ（SHS）','平行ピン','モーター用ベアリング','リンク用ベアリング']
KE=['Socket head screw (SHS)','Pan head screw (PHS)','Cheese head screw (CHS)','Flat head screw (FHS)','Socket head screw (SHS)','Socket head screw (SHS)','Dowel pin','Actuator bearing','Linkage bearing']
UJ=['掌・指・親指の組み立て','モーターと印刷部品','モーターの側面（付属品）','ホーンの中心（付属品）','触覚センサー','基板','指のリンク','モーター軸の反対側','指のリンク']
UE=['Palm, fingers, thumb','Motors to printed parts','Motor side faces (included with motors)','Horn centre (included with motors)','Tactile sensors','Boards','Finger linkage','Opposite side of each motor axis','Finger linkage']
def parts(c,ja):
    r=[('XM335-T323-T',c['XM335_DUMMY'],'モーター（ホーン付き）' if ja else 'Actuator, with horn'),
     ('PX6AX-GEN3-DP-S2015-Elite',c['20-15-1000_27_1_1_1'],'指の触覚センサー' if ja else 'Finger tactile sensor'),('PX6AX-GEN3-DP-M2826-Omega',c['PRT0001'],'親指の触覚センサー' if ja else 'Thumb tactile sensor'),
     ('DF53_280',4,'触覚センサーのケーブル（280 mm）' if ja else 'Tactile sensor cable, 280 mm'),('Paxini high-speed communication board',1,'触覚の基板一式（上下2枚で使用）' if ja else 'Tactile board set (used as a two-board stack)'),
     ('TTL communication board',1,'公式が公開しているモーター通信基板' if ja else 'Motor communication PCB released by the MIDAS project'),('Dynamixel Starter Kit (U2D2, power hub)',1,'通信と電源' if ja else 'Communication and power'),
     ('X3P cable, 180 mm / 100 mm','-','モーターをつなぐケーブル。公式の部品表と同じ物' if ja else 'Motor cables, same items as the official BOM')]
    a='<p>購入品は右手と同じ型番です。</p>' if ja else '<p>All purchased parts are the same as for the right hand.</p>'
    b='<p>印刷部品は27種52点です。うち20種45点は右手と同じ STL、7種7点が左手専用です。一覧は <code>docs/printed_parts.csv</code>、専用品は <code>cad/left_only_stl/</code> にあります。TPU で刷るのは Palm_TPU_Palm だけです。</p><p>道具：精密ドライバー、六角レンチ（短い L 形を含む）、ピンセット、公式の組立治具 Assy Jig。</p>' if ja else '<p>There are 52 printed parts of 27 types. 45 parts (20 types) use the same STL files as the right hand; 7 parts (7 types) are left-hand only. See <code>docs/printed_parts.csv</code> for the list and <code>cad/left_only_stl/</code> for the left-only files. Only Palm_TPU_Palm is printed in TPU.</p><p>Tools: precision screwdriver, hex keys including a short L-shaped one, tweezers, and the official assembly jig (Assy Jig).</p>'
    return a+T(['型番','数','用途'] if ja else ['Part','Qty','Use'],r)+b
def screws(c,ja):
    r=[(k,s,c[n],u) for (n,s),k,u in zip(SC,KJ if ja else KE,UJ if ja else UE)]
    return T(['種類','寸法','1手の数','使う所'] if ja else ['Type','Size','Per hand','Used for'],r)+('<p>数はCADから数えた値です。予備を用意してください。M2×6 キャップねじは、右手より2本少なくなります。</p>' if ja else '<p>Quantities are counted from the CAD. Have spares ready. The left hand uses two fewer M2×6 socket head screws than the right hand.</p>')
def ids(c,ja):
    n=['親指','人差し指','中指','薬指'] if ja else ['Thumb','Index','Middle','Ring']
    r=[(n[0],0,1,2,3)]+[(n[i+1],4+3*i,5+3*i,6+3*i,'-') for i in range(3)]
    h=['指','指先側','まん中','根元','親指の付け根'] if ja else ['Finger','Distal','Middle','Base','Thumb base (palm)']
    j='''<ol><li>モーターのケースを開け、ケーブルをつなぎます。抜く時は必ずコネクターのつめを押します。</li><li>Dynamixel Wizard で Protocol 2.0、1,000,000 bps にして探します。</li><li>1個ずつつないで ID を書き、通信速度を 4,000,000 bps に変えます。</li><li>角度が180°の時に、ホーンの4つ穴が縦横にそろうことを確かめます。</li></ol><p>IDは指の名前で決めます。左手では、人差し指が右手の薬指の位置に来るので、位置で決めないでください。</p>'''
    e='''<ol><li>Open the motor case and connect the cable. Always press the connector latch when unplugging.</li><li>In Dynamixel Wizard, scan with Protocol 2.0 at 1,000,000 bps.</li><li>Connect one motor at a time, write its ID, then change the baud rate to 4,000,000 bps.</li><li>Check that the four horn holes line up vertically and horizontally at exactly 180°.</li></ol><p>IDs follow the finger name. On the left hand the index finger sits where the right hand has its ring finger, so do not assign IDs by position.</p>'''
    return T(h,r)+(j if ja else e)
def boards(c,ja):
    r=[('USB Type-C のある基板（上）','親指、人差し指、中指の触覚センサー、USB Type-C'),('もう1枚の基板（下）','薬指の触覚センサー、電源')] if ja else [('Board with USB Type-C (upper)','Thumb, index and middle tactile sensors, USB Type-C'),('Other board (lower)','Ring tactile sensor, power')]
    return T(['基板','つなぐ物'] if ja else ['Board','Connections'],r)+('<p>触覚センサーは、口の位置ではなく指の名前でつなぎます。モーターは、指ごとに根元から指先へ X3P ケーブルで順につなぎ、根元のモーターをモーター通信基板につなぎます。</p><p>線の長さと通り道はCADに入っていません。左手の実物では未確認です。</p>' if ja else '<p>Connect tactile sensors by finger name, not by connector position. Motors are daisy-chained with X3P cables from base to tip in each finger, and the base motor connects to the motor communication board.</p><p>Cable lengths and routes are not in the CAD and have not been checked on a physical left hand.</p>')
def first(c,ja):
    return '''<ol><li>電流の上限を下げてから電源を入れます。</li><li>1関節ずつ少しだけ動かし、回る向きを確かめます。ID 2、3、6、9、12 は、関節の向きとモーターの向きが逆です。</li><li>向きが全部合ってから <code>software/left_hand.py</code> でホーミングします。校正は <code>~/.midas_hand/left_config.yaml</code> に入り、右手の設定は変わりません。</li><li>ホーミングの間は、すぐ電源を切れるようにしておきます。</li></ol><p>左手用の設定は、実機ではまだ試していません。</p>''' if ja else '''<ol><li>Lower the current limit before turning the power on.</li><li>Move one joint at a time by a small amount and check its direction. For IDs 2, 3, 6, 9 and 12 the motor turns opposite to the joint.</li><li>Only when every direction is right, run homing with <code>software/left_hand.py</code>. Calibration is saved to <code>~/.midas_hand/left_config.yaml</code>; the right-hand settings are not touched.</li><li>Keep a hand on the power switch during homing.</li></ol><p>The left-hand settings have not been tried on hardware yet.</p>'''
def press(c,ja):
    return '''<ul><li>印刷したら、MR117（外径11 mm）と681X（外径4 mm）のベアリング、1.5×8 mm のピンを1つずつ試しに入れます。</li><li>入らない時は力をかけず、公式の公差ガイド（tolerancing guide）に沿って穴の寸法を直して刷り直します。</li><li>指先のピンは公式の組立治具（Assy Jig）で押します。治具は右手と同じ物で、STL は <code>cad/jig_and_optional_tips_stl/</code> にあります。</li><li>左手専用の Palm_Cover は、手首側を下にして印刷します。</li></ul>''' if ja else '''<ul><li>After printing, test-fit one MR117 bearing (11 mm outer diameter), one 681X bearing (4 mm outer diameter) and one 1.5×8 mm pin.</li><li>If one does not go in, do not force it. Adjust the hole size following the official tolerancing guide and reprint.</li><li>Press the fingertip pins with the official assembly jig (Assy Jig). It is the same jig as for the right hand; the STL files are in <code>cad/jig_and_optional_tips_stl/</code>.</li><li>Print the left-only Palm_Cover with the wrist side down.</li></ul>'''
PAGES={l:{'html_parts':lambda c,j=j:parts(c,j),'html_screws':lambda c,j=j:screws(c,j),'html_press':lambda c,j=j:press(c,j),'html_ids':lambda c,j=j:ids(c,j),'html_boards':lambda c,j=j:boards(c,j),'html_first':lambda c,j=j:first(c,j)} for l,j in(('ja',True),('en',False))}
FN={'人差し指':('index finger','Index finger'),'中指':('middle finger','Middle finger'),'薬指':('ring finger','Ring finger')}
_f=pathlib.Path(__file__).with_name('en.json');EN=json.loads(_f.read_text()) if _f.exists() else {}
def tr(s,miss):
    if s in EN: return EN[s]
    ids=[];k=re.sub(r'ID(\d+)',lambda m:f'#{ids.index(m.group(0)) if m.group(0) in ids else (ids.append(m.group(0)) or len(ids)-1)}',s)
    for x in(k,):
        if x in EN: return re.sub(r'#(\d)',lambda m:ids[int(m.group(1))],EN[x])
    miss.add(k);return s
