"""v80 — (1) Scored On gains a touchdowns / yards switch: the same week-by-week grid with the yards each slot gained on that
defense (QB passing, RB rushing, WR / TE receiving), coloured in five bands. A slot's bands are the 20 / 40 / 60 / 80 %
marks of every game by that slot league-wide this season (before the week picked), rounded to 5 yards.
(2) F2 Matchups > Patterns: the grids boiled down for this week's matchups — four short lists (on a streak, giving up 2+ /
big games, just opened up, shut down), each row a defense x slot with the player who draws it, its last 10 games as a
strip, the pattern in words, and the full grid behind a click. Switches: touchdowns / yards, slots / positions,
last 3 / 5 / 7 / 10. Built in the browser from the game logs; follows week, slate, game, team and position filters.
Game View and scoredOn() are untouched. Rerunnable.
Usage: python3 scripts/patch_v80_patterns_yards.py [path-to-html]   (default scripts/dashboard_template.html)"""
import os, sys
if len(sys.argv) > 1:
    P = sys.argv[1]
else:
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    P = 'scripts/dashboard_template.html'
s = open(P, encoding='utf-8').read()
if '/* v80 */' in s:
    print('v80 already applied'); sys.exit(0)
assert '/* v79 */' in s, 'apply v79 first'
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:110])
    s = s.replace(old, new)
rep("c:'test',sub:'scoredon'},", """c:'test',sub:'scoredon'},
   {id:'tdpat',label:'Patterns',desc:'the Scored On grids boiled down: which defenses keep giving touchdowns or yards to a spot, which just opened up and which are shut \\u2014 with the player who draws each this week',c:'test',sub:'tdpat'},""")
rep('<div id="scoredon" hidden></div>', '<div id="scoredon" hidden></div><div id="tdpat" hidden></div>')
rep("'gameview','scoredon','tdgridTest'", "'gameview','scoredon','tdpat','tdgridTest'")
rep("['test',scoredOnView],", "['test',scoredOnView],['test',patView],")
a = s.index("/* v79 */function scoredOnView(){"); b = s.index("function gameView(){")
assert a < b
NEW = r"""/* v79 *//* v80 */const YD_STAT=k=>k[0]==='Q'?LOG.py:k[0]==='R'?LOG.ry:LOG.recy,YD_LBL=k=>k[0]==='Q'?'pass yds':k[0]==='R'?'rush yds':'rec yds';
const SO_WANT={QB:'QB1',RB1:'RB1',RB2:'RB2',WR1:'WR1',WR2:'WR2',WR3:'WR3','WR4+':'WR4',TE1:'TE1',TE2:'TE2'};
const soMine=(off,g)=>{const u=UNIVERSE.filter(x=>x.team===off&&x.inj!==-1);return u.find(x=>x.slot===SO_WANT[g])||u.find(x=>x.grp===g)};
/* per defense, per game before the week: touchdowns (rush + rec) and yards (QB pass · RB rush · WR / TE rec) by slot or by
   position, plus each key's league-wide band marks (20 / 40 / 60 / 80 % of every game by that key, rounded to 5 yards) */
const SO_DATA={};
function soData(wk,pm){const ck=wk+'|'+(pm?1:0);if(SO_DATA[ck])return SO_DATA[ck];
  const by={};J.logs.forEach(l=>{if(l[LOG.season]!==LAST_SE||l[LOG.week]>=wk)return;const g=SLOTG(l[LOG.slot]);if(!g)return;const k=pm?posOf(g):g;
    const D=by[l[LOG.opp]]=by[l[LOG.opp]]||{},w=D[l[LOG.week]]=D[l[LOG.week]]||{opp:l[LOG.team],td:{},yd:{},who:{}};
    const n=(+l[LOG.rtd]||0)+(+l[LOG.rectd]||0);if(n){w.td[k]=(w.td[k]||0)+n;(w.who[k]=w.who[k]||[]).push(pshort(l[LOG.player])+(n>1?' ×'+n:''))}
    w.yd[k]=(w.yd[k]||0)+(+l[YD_STAT(k)]||0)});
  const edges={};(pm?['QB','RB','WR','TE']:SC_ROWS).forEach(k=>{const v=[];Object.values(by).forEach(D=>Object.values(D).forEach(w=>v.push(w.yd[k]||0)));v.sort((x,y)=>x-y);
    edges[k]=v.length>=20?[.2,.4,.6,.8].map(q=>5*Math.round(v[Math.floor(q*(v.length-1))]/5)):null});
  return SO_DATA[ck]={by,edges}}
const ydBand=(v,e)=>e?1+e.filter(x=>v>=x).length:3;      // 1 = bottom band … 5 = top band of that key's games league-wide
const ydTip=(k,e)=>e?`${k} ${YD_LBL(k)} bands: under ${e[0]} · ${e[0]}+ · ${e[1]}+ · ${e[2]}+ · ${e[3]}+`:'';
const YB_LEG=`<span class="ybleg" title="colour = where that game sits among every game by that slot this season · hover a slot for its yard marks"><span class="mini">low</span>${[1,2,3,4,5].map(b=>`<i class="yb${b}"></i>`).join('')}<span class="mini">high</span></span>`;
function yardsOn(def,off,wk,rows){
  const {by,edges}=soData(wk,false),D=by[def];
  if(!D)return '<p class="note">no games against this defense before this week</p>';
  const wks=Object.keys(D).map(Number).sort((a,b)=>a-b);
  const pop=(g,w)=>()=>{const st=YD_STAT(g),q=g==='QB',L=J.logs.filter(l=>l[LOG.season]===LAST_SE&&l[LOG.opp]===def&&l[LOG.week]===w&&SLOTG(l[LOG.slot])===g).sort((a,b)=>(+b[st]||0)-(+a[st]||0));
    return {title:`${def} defense · ${g} · week ${w} vs ${D[w].opp}`,sub:`${D[w].yd[g]||0} ${YD_LBL(g)}`,
      sections:[{h:'that slot in the game',cols:q?[{l:'player',g:false},{l:'slot',g:false},'att','pass yds','pass TD','rush','rush yds','rush TD','PPR']:[{l:'player',g:false},{l:'slot',g:false},'rush','rush yds','rush TD','tgt','rec','rec yds','rec TD','PPR'],
        rows:L.map(l=>q?[pn(l[LOG.player],l[LOG.team],true),l[LOG.slot],+l[LOG.patt]||0,+l[LOG.py]||0,+l[LOG.ptd]||0,+l[LOG.ra]||0,+l[LOG.ry]||0,+l[LOG.rtd]||0,+l[LOG.fppr]||0]
          :[pn(l[LOG.player],l[LOG.team],true),l[LOG.slot],+l[LOG.ra]||0,+l[LOG.ry]||0,+l[LOG.rtd]||0,+l[LOG.tgt]||0,+l[LOG.rec]||0,+l[LOG.recy]||0,+l[LOG.rectd]||0,+l[LOG.fppr]||0]),
        note:L.length?'':'nobody logged a touch in that slot'}]}};
  const body=(rows||SC_ROWS).map(g=>{const u=soMine(off,g),e=edges[g];let sum=0;
    const cells=wks.map(w=>{const v=D[w].yd[g]||0;sum+=v;
      return `<td class="yb${ydBand(v,e)}" data-v="${v}" data-th="${thReg(pop(g,w))}" title="week ${w} vs ${D[w].opp}: ${v} ${YD_LBL(g)} from the ${g}">${v}</td>`}).join('');
    const avg=sum/wks.length;
    return `<tr><td class="lb" title="${ydTip(g,e)}"><span class="scw">${slotchip(g)}</span>${u?`<span class="plink" data-p="${esc(u.player)}" title="${esc(u.player)} · ${off} ${esc(u.slot)} this week">${esc(pshort(u.player))}</span>`:'<span class="dim">—</span>'}</td>${cells}<td class="tot yb${ydBand(avg,e)}" data-v="${avg.toFixed(1)}" title="${def} allows the ${g} ${avg.toFixed(1)} ${YD_LBL(g)} a game over ${wks.length} games">${avg.toFixed(0)}</td></tr>`}).join('');
  return `<table class="sct ydt"><colgroup><col style="width:206px">${wks.map(()=>'<col>').join('')}<col style="width:42px"></colgroup>
    <thead><tr><th class="lb">slot · ${off} this week</th>${wks.map(w=>`<th title="week ${w} vs ${D[w].opp}"><b>${w}</b><i>${D[w].opp}</i></th>`).join('')}<th title="yards a game">AVG</th></tr></thead><tbody>${body}</tbody></table>`}
function scoredOnView(){
  const el=$('#scoredon'),memo={},st={m:'td'};
  const side=(def,off,wk,rows)=>{const k=[st.m,wk,def,off,rows.join()].join('|');
    return memo[k]||(memo[k]=`<div class="sos"><h4>${tcell(def)} defense <span class="mini">what ${off} faces</span></h4>${(st.m==='yd'?yardsOn:scoredOn)(def,off,wk,rows)}</div>`)};
  function render(){
    const wk=G.week,gs=GAMES(wk).filter(g=>inF(g[GM.vis])||inF(g[GM.home]));
    const rows=SC_ROWS.filter(g=>inP(posOf(g)));
    const ctl=`<div class="controls"><span class="seg" id="soM">${[['td','touchdowns'],['yd','yards']].map(([v,t])=>`<button data-v="${v}" class="${st.m===v?'on':''}">${t}</button>`).join('')}</span>${st.m==='yd'?YB_LEG:''}</div>`;
    const wire=()=>el.querySelectorAll('#soM button').forEach(b=>b.onclick=()=>{st.m=b.dataset.v;render()});
    if(!gs.length||!rows.length){el.innerHTML=ctl+`<p class="note">${gs.length?'no offensive slot in that position filter':'no games in this filter'}</p>`;wire();return}
    const cnt={};J.logs.forEach(l=>{if(l[LOG.season]===LAST_SE&&l[LOG.week]<wk)(cnt[l[LOG.opp]]=cnt[l[LOG.opp]]||new Set()).add(l[LOG.week])});
    let n=0;gs.forEach(g=>[g[GM.vis],g[GM.home]].forEach(t=>{n=Math.max(n,cnt[t]?cnt[t].size:0)}));
    el.innerHTML=ctl+`<div class="sog" style="--sow:${Math.max(880,2*(208+20*n)+34)}px">${gs.map(g=>{const v=g[GM.vis],h=g[GM.home];
      return `<div class="panel sogame"><div class="sohd"><b>${tcell(v)} <span class="dim">@</span> ${tcell(h)}</b><span class="mini">${kickLbl(g)}</span></div><div class="sopair">${side(h,v,wk,rows)}${side(v,h,wk,rows)}</div></div>`}).join('')}</div>`;
    wire();el.querySelectorAll('.plink[data-p]').forEach(p=>p.onclick=()=>playerPop(p.dataset.p));
    if(typeof logoize==='function')logoize(el)}
  render();RR.push(render)}
/* Patterns: every defense x slot (or position) on this week's slate, read for a pattern over its recent games */
function patView(){
  const el=$('#tdpat'),st={m:'td',g:'slot',n:5,more:{}};
  const PRIME={slot:new Set(['QB','RB1','WR1','WR2','TE1']),pos:new Set(['QB','RB','WR','TE'])};
  const sum=a=>a.reduce((x,y)=>x+y,0),gr=a=>`background:rgba(46,204,113,${(.1+.5*Math.max(0,Math.min(1,a))).toFixed(2)})`,rd=a=>`background:rgba(231,76,60,${(.1+.45*Math.max(0,Math.min(1,a))).toFixed(2)})`;
  function render(){
    const wk=G.week,N=st.n,pm=st.g==='pos',yd=st.m==='yd',{by,edges}=soData(wk,pm);
    const keys=(pm?['QB','RB','WR','TE']:SC_ROWS).filter(k=>inP(posOf(k))),rows=[];
    GAMES(wk).filter(g=>inF(g[GM.vis])||inF(g[GM.home])).forEach(g=>[[g[GM.home],g[GM.vis]],[g[GM.vis],g[GM.home]]].forEach(([def,off])=>{
      const D=by[def];if(!D)return;const wks=Object.keys(D).map(Number).sort((a,b)=>a-b);
      keys.forEach(k=>{const e=edges[k];if(yd&&(!e||e[2]<20))return;const T=yd?{a:e[2],b:e[3],lo:e[2]}:{a:1,b:2,lo:1};
        const s=wks.map(w=>(yd?D[w].yd[k]:D[w].td[k])||0),n=s.length;if(n<3)return;
        let streak=0;while(streak<n&&s[n-1-streak]>=T.a)streak++;
        let dry=0;while(dry<n&&s[n-1-dry]<T.lo)dry++;
        const W=s.slice(-N),P=s.slice(0,Math.max(0,n-N));
        rows.push({def,off,k,wks,s,n,D,T,e,streak,dry,nw:W.length,np:P.length,k1:W.filter(x=>x>=T.a).length,k2:W.filter(x=>x>=T.b).length,kp:P.filter(x=>x>=T.a).length,
          aw:sum(W)/W.length,ap:P.length?sum(P)/P.length:0,ks:s.filter(x=>x>=T.a).length,avg:sum(s)/n})})}));
    const need2=yd?(N<=3?2:N<=5?3:N<=7?4:5):(N<=3?1:N<=5?2:3),dryN=Math.max(N,4),up=r=>r.k1/r.nw-r.kp/r.np,ratio=r=>r.aw/Math.max(1,r.ap);
    const PAN=[
     {id:'streak',t:'On a streak',sub:yd?'a strong game from that spot in 3 or more straight':'a touchdown to that spot in 3 or more straight games',hd:'streak',
      ok:r=>r.streak>=3,srt:(a,b)=>b.streak-a.streak||b.aw-a.aw,val:r=>[r.streak,`<b>${r.streak}</b> straight${yd?` at ${r.T.a}+`:''}`,gr(r.streak/8)]},
     {id:'multi',t:yd?'Giving up big games':'Giving up 2+',sub:yd?`a top-band game ${need2} or more times in the last ${N}`:`two or more touchdowns in a game, ${need2} or more times in the last ${N}`,hd:yd?'big games':'2+ games',
      ok:r=>r.k2>=need2,srt:(a,b)=>b.k2/b.nw-a.k2/a.nw||b.aw-a.aw,val:r=>[r.k2/r.nw,`${yd?r.T.b+'+':'2+'} in <b>${r.k2}</b> of ${r.nw}`,gr(r.k2/r.nw)]},
     {id:'open',t:'Just opened up',sub:`giving it up over the last ${N}, was not before`,hd:'now · before',
      ok:r=>r.np>=3&&(yd?(r.aw>=r.T.a&&r.ap<r.T.a&&r.aw-r.ap>=15&&r.aw>=1.4*r.ap):(r.k1>=2&&up(r)>=.4)),
      srt:(a,b)=>yd?ratio(b)-ratio(a):(up(b)-up(a)||b.aw-a.aw),
      val:r=>yd?[r.aw-r.ap,`<b>${r.aw.toFixed(0)}</b> a game <span class="mini">was ${r.ap.toFixed(0)}</span>`,gr(ratio(r)-1)]:[up(r),`<b>${r.k1}</b> of ${r.nw} <span class="mini">was ${r.kp} of ${r.np}</span>`,gr(up(r))]},
     {id:'shut',t:'Shut down',sub:yd?`no strong game from that spot in the last ${dryN} or more`:`no touchdown to that spot in the last ${dryN} or more`,hd:'dry spell',
      ok:r=>PRIME[st.g].has(r.k)&&(yd?r.aw<r.e[1]:r.k!=='QB')&&r.dry>=dryN,srt:(a,b)=>b.dry-a.dry||a.aw-b.aw,
      val:r=>[r.dry,`${yd?'under '+r.T.lo:'<b>0</b>'} in last <b>${r.dry}</b>`,rd(r.dry/10)]}];
    const strip=r=>{const L=r.wks.slice(-10);return `<span class="tpst${yd?' yd':''}">${L.map((w,i)=>{const v=r.s[r.n-L.length+i],o=i<L.length-N?' o':'';
      return yd?`<i class="yb${ydBand(v,r.e)}${o}" title="week ${w} vs ${r.D[w].opp}: ${v} ${YD_LBL(r.k)}">${v}</i>`
        :`<i class="${v>1?'t2':v?'t1':''}${o}" title="week ${w} vs ${r.D[w].opp}: ${v?esc((r.D[w].who[r.k]||[]).join(', ')):'no touchdown'}">${v>1?v:''}</i>`}).join('')}</span>`};
    const who=r=>{if(pm)return tcell(r.off);const u=soMine(r.off,r.k);return u?pn(u.player,r.off,true):`${tcell(r.off)} <span class="dim">—</span>`};
    const pop=r=>()=>({title:`${r.def} defense · ${r.k}${pm?'s':''} · what ${r.off} faces in week ${wk}`,sub:yd?`${r.avg.toFixed(0)} ${YD_LBL(r.k)} a game over ${r.n} games`:`scored in ${r.ks} of ${r.n} games`,
      sections:[{h:'every game this season',html:(yd?yardsOn:scoredOn)(r.def,r.off,wk,pm?SC_ROWS.filter(g=>posOf(g)===r.k):undefined)}]});
    const panel=p=>{const R=rows.filter(p.ok).sort(p.srt),all=st.more[p.id],S=all?R:R.slice(0,10);
      return `<div class="panel tpp"><h4>${p.t} <span class="mini">${p.sub}</span>${R.length>10?`<button class="tpm" data-m="${p.id}">${all?'top 10':'all '+R.length}</button>`:''}</h4>${R.length?`<table class="tpt${yd?' yd':''}"><thead><tr><th>defense</th><th>${pm?'position':'slot'} · this week</th><th>last 10 games</th><th>${p.hd}</th><th>${yd?'avg':'season'}</th></tr></thead><tbody>${S.map(r=>{const [v,h,c]=p.val(r);
        return `<tr data-th="${thReg(pop(r))}"><td>${tcell(r.def)}</td><td class="tpw"><span class="scw">${slotchip(r.k)}</span>${who(r)}</td><td data-v="${r.aw.toFixed(2)}">${strip(r)}</td><td class="tpx" data-v="${v}" style="${c}">${h}</td>${yd?`<td class="tps yb${ydBand(r.avg,r.e)}" data-v="${r.avg.toFixed(1)}" title="${ydTip(r.k,r.e)}">${r.avg.toFixed(0)}</td>`:`<td class="tps" data-v="${(r.ks/r.n).toFixed(3)}" style="${gr(r.ks/r.n)}">${r.ks}/${r.n}</td>`}</tr>`}).join('')}</tbody></table>`:'<p class="note">nothing fits this week</p>'}</div>`};
    const seg=(id,cur,opts)=>`<span class="seg" id="${id}">${opts.map(([v,t])=>`<button data-v="${v}" class="${String(cur)===String(v)?'on':''}">${t}</button>`).join('')}</span>`;
    el.innerHTML=`<div class="controls">${seg('tpM',st.m,[['td','touchdowns'],['yd','yards']])}${seg('tpG',st.g,[['slot','slots'],['pos','positions']])}${seg('tpN',st.n,[3,5,7,10].map(v=>[v,'last '+v]))}${yd?YB_LEG:''}</div>
      ${rows.length?`<div class="tpg">${PAN.map(panel).join('')}</div>`:'<p class="note">not enough games yet for a pattern in this filter</p>'}`;
    el.querySelectorAll('#tpM button').forEach(b=>b.onclick=()=>{st.m=b.dataset.v;render()});
    el.querySelectorAll('#tpG button').forEach(b=>b.onclick=()=>{st.g=b.dataset.v;render()});
    el.querySelectorAll('#tpN button').forEach(b=>b.onclick=()=>{st.n=+b.dataset.v;render()});
    el.querySelectorAll('.tpm').forEach(b=>b.onclick=e=>{e.stopPropagation();st.more[b.dataset.m]=!st.more[b.dataset.m];render()});
    el.querySelectorAll('.plink[data-p],.pp[data-p]').forEach(p=>p.onclick=()=>playerPop(p.dataset.p));
    if(typeof logoize==='function')logoize(el)}
  render();RR.push(render)}
"""
s = s[:a] + NEW + s[b:]
rep("const BOOT=[", r"""INTRO.scoredon={what:'What each defense has given up to every slot, week by week — every game on the slate.',how:['one block per game, kickoff order: the home defense (what the visitors face) beside the visiting defense · columns = that defense\'s games so far, week over opponent · rows = QB · RB1 · RB2 · WR1 · WR2 · WR3 · WR4+ · TE1 · TE2, with the player the offense puts there this week','touchdowns: green = that slot scored a rushing or receiving touchdown (a number = two or more) · TD = games scored / games played','yards: QB passing, RB rushing, WR / TE receiving · green = a top-band game for that slot league-wide, red = a bottom-band one · hover a slot for its yard marks · click any cell for the stat lines']};
INTRO.tdpat={what:'The Scored On grids, boiled down to the patterns — and who draws each one this week.',how:['every row is one defense against one spot, with the player who lines up there this week · the strip is its last 10 games, newest on the right; faded squares fall outside the window picked','touchdowns: green = scored, bright green with a number = two or more · yards: green = a top-band game for that spot league-wide, red = a bottom-band one','click a row for the full week-by-week grid behind it · slots or whole positions · last 3 / 5 / 7 / 10 games']};
Object.assign(NOTES,{scoredon:['v80','touchdowns / yards switch: the same week-by-week grid in yards, coloured in five bands per slot'],tdpat:['v80','new tab: the Scored On grids read for patterns — streaks, 2+ touchdown or big-yardage games, defenses that just opened up and ones that are shut, for touchdowns or yards']});
const BOOT=[""")
rep("</style>", """/* v80 */.yb5{background:#27ae60;color:#04130a}.yb4{background:rgba(39,174,96,.42)}.yb3{background:rgba(255,255,255,.06)}.yb2{background:rgba(231,76,60,.24)}.yb1{background:rgba(231,76,60,.5)}
table.sct.ydt td{font-size:10px;letter-spacing:-.3px}table.sct.ydt td.lb{font-size:11.5px;letter-spacing:0}
.ybleg{display:inline-flex;align-items:center;gap:2px}.ybleg i{width:16px;height:12px;display:inline-block}.ybleg .mini{margin:0 4px}
.tpg{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:start}.tpg .tpp{margin:0;padding:8px 10px}
.tpp h4{margin:0 0 6px;font:700 12px var(--mono);letter-spacing:.06em;text-transform:uppercase;display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}.tpp h4 .mini{font-weight:400;text-transform:none;letter-spacing:0}
.tpm{margin-left:auto;background:var(--panel);border:1px solid var(--edge2);border-radius:4px;padding:2px 8px;font:600 10px var(--mono);color:var(--dim);cursor:pointer}
table.tpt{width:100%;border-collapse:collapse;table-layout:fixed}table.tpt th{font:600 9.5px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--dim);text-align:left;padding:2px 6px;white-space:nowrap;overflow:hidden}
table.tpt td{padding:2px 6px;height:25px;border-top:1px solid var(--edge);font:500 11.5px var(--mono);white-space:nowrap;text-align:left;overflow:hidden;text-overflow:ellipsis}table.tpt tr[data-th]{cursor:pointer}table.tpt tbody tr:hover td{box-shadow:inset 0 0 0 99px rgba(255,255,255,.035)}
table.tpt th:nth-child(1){width:60px}table.tpt th:nth-child(3){width:190px}table.tpt.yd th:nth-child(3){width:232px}table.tpt th:nth-child(4){width:154px}table.tpt th:nth-child(5){width:52px}
table.tpt th:nth-child(n+4),table.tpt td.tpx,table.tpt td.tps{text-align:center}table.tpt td.tps{font-weight:700}table.tpt td.tpx b{font-weight:800}table.tpt td.tpx .mini{color:inherit;opacity:.72}.tpw .scw{display:inline-block;width:46px}
.tpst{display:inline-flex;gap:2px;justify-content:flex-end;width:178px;vertical-align:middle}.tpst i{width:16px;height:16px;box-sizing:border-box;border:1px solid var(--edge);font:700 10px/14px var(--mono);font-style:normal;text-align:center;color:#04130a}
.tpst i.t1{background:#27ae60;border-color:#27ae60}.tpst i.t2{background:#6dffa8;border-color:#6dffa8}.tpst i.o{opacity:.38}
.tpst.yd{width:218px}.tpst.yd i{width:20px;font:700 9px/14px var(--mono);letter-spacing:-.5px;color:var(--txt);border-color:transparent}.tpst.yd i.yb5{color:#04130a}
@media(max-width:1100px){.tpg{grid-template-columns:1fr}}
@media(max-width:700px){.tpst i.o{display:none}.tpst,.tpst.yd{width:auto}table.tpt{table-layout:auto}table.tpt th{width:auto!important}table.tpt td,table.tpt th{padding:2px 3px}.tpw .scw{width:40px}}
</style>""")
open(P, 'w', encoding='utf-8').write(s); print('v80 applied to', P)
