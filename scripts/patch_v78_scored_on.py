"""v78 — Game View: under each matchup's card, one table per defense showing which position slots have scored on it, week by
week. Columns = the defense's games so far this season (week number over the opponent), rows = QB · RB1 · RB2 · WR1 · WR2 ·
WR3 · WR4+ · TE1 · TE2 with the player the offense puts in that slot this week, a green mark where that slot scored a rushing
or receiving touchdown (the count when 2+), and games-scored / games at the end. Every cell opens that slot's lines for the
game. Built in the browser from the game logs; follows the week selector (only weeks before the selected one). No new tab.
Rerunnable."""
import os, sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
P = 'scripts/dashboard_template.html'
s = open(P, encoding='utf-8').read()
if '/* v78 */' in s:
    print('v78 already applied'); sys.exit(0)
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:110])
    s = s.replace(old, new)
rep("function gameView(){", r"""/* v78 */const SC_ROWS=['QB','RB1','RB2','WR1','WR2','WR3','WR4+','TE1','TE2'];
function scoredOn(def,off,wk){
  const by={};                                             // week -> {opp, g:{slot group:[log rows]}}
  J.logs.forEach(l=>{if(l[LOG.season]!==LAST_SE||l[LOG.opp]!==def||l[LOG.week]>=wk)return;const g=SLOTG(l[LOG.slot]);if(!g)return;
    const w=by[l[LOG.week]]=by[l[LOG.week]]||{opp:l[LOG.team],g:{}};(w.g[g]=w.g[g]||[]).push(l)});
  const wks=Object.keys(by).map(Number).sort((a,b)=>a-b);
  if(!wks.length)return '<p class="note">no games against this defense before this week</p>';
  const td=l=>(+l[LOG.rtd]||0)+(+l[LOG.rectd]||0);
  const want={QB:'QB1',RB1:'RB1',RB2:'RB2',WR1:'WR1',WR2:'WR2',WR3:'WR3','WR4+':'WR4',TE1:'TE1',TE2:'TE2'};
  const mine=g=>{const u=UNIVERSE.filter(x=>x.team===off&&x.inj!==-1);return u.find(x=>x.slot===want[g])||u.find(x=>x.grp===g)};
  const pop=(g,w)=>()=>{const L=(by[w].g[g]||[]).slice().sort((a,b)=>td(b)-td(a)||(+b[LOG.fppr]||0)-(+a[LOG.fppr]||0));
    return {title:`${def} defense · ${g} · week ${w} vs ${by[w].opp}`,sub:L.some(td)?'scored':'did not score',
      sections:[{h:'that slot in the game',cols:[{l:'player',g:false},{l:'slot',g:false},'rush','rush yds','rush TD','tgt','rec','rec yds','rec TD','PPR'],
        rows:L.map(l=>[pn(l[LOG.player],l[LOG.team],true),l[LOG.slot],+l[LOG.ra]||0,+l[LOG.ry]||0,+l[LOG.rtd]||0,+l[LOG.tgt]||0,+l[LOG.rec]||0,+l[LOG.recy]||0,+l[LOG.rectd]||0,+l[LOG.fppr]||0]),
        note:L.length?'':'nobody logged a touch in that slot'}]}};
  const body=SC_ROWS.map(g=>{let k=0;const u=mine(g);
    const cells=wks.map(w=>{const L=by[w].g[g]||[],n=L.reduce((a,l)=>a+td(l),0);if(n)k++;
      const who=L.filter(td).map(l=>pshort(l[LOG.player])+(td(l)>1?' ×'+td(l):'')).join(', ');
      return `<td class="${n?'y':'n0'}" data-v="${n}" data-th="${thReg(pop(g,w))}" title="week ${w} vs ${by[w].opp}: ${n?esc(who):'no touchdown from the '+g}">${n>1?n:n?'✓':''}</td>`}).join('');
    const r=k/wks.length;
    return `<tr><td class="lb"><span class="scw">${slotchip(g)}</span>${u?`<span class="plink" data-p="${esc(u.player)}" title="${esc(u.player)} · ${off} ${esc(u.slot)} this week">${esc(pshort(u.player))}</span>`:'<span class="dim">—</span>'}</td>${cells}<td class="tot" data-v="${r}" style="background:rgba(46,204,113,${(.06+.55*r).toFixed(2)})" title="the ${g} scored in ${k} of ${wks.length} games against ${def}">${k}/${wks.length}</td></tr>`}).join('');
  return `<table class="sct"><colgroup><col style="width:206px">${wks.map(()=>'<col>').join('')}<col style="width:42px"></colgroup>
    <thead><tr><th class="lb">slot · ${off} this week</th>${wks.map(w=>`<th title="week ${w} vs ${by[w].opp}"><b>${w}</b><i>${by[w].opp}</i></th>`).join('')}<th title="games in which that slot scored">TD</th></tr></thead><tbody>${body}</tbody></table>`}
function gameView(){""")
rep("""      (GV.card?GV.card(g,D):'<p class="note">the Matchups card is unavailable</p>')
""", """      (GV.card?GV.card(g,D):'<p class="note">the Matchups card is unavailable</p>')
     +`<div class="gv2 gvsc">
         <div class="panel"><h4>${tcell(home)} defense <span class="mini">who has scored on it, week by week &middot; what ${vis} faces</span></h4>${scoredOn(home,vis,wk)}</div>
         <div class="panel"><h4>${tcell(vis)} defense <span class="mini">who has scored on it, week by week &middot; what ${home} faces</span></h4>${scoredOn(vis,home,wk)}</div></div>`
""")
rep("</style>", """/* v78 */table.sct{width:100%;border-collapse:collapse;table-layout:fixed;margin-top:4px}
table.sct th,table.sct td{padding:0;text-align:center;border:1px solid var(--edge);height:21px;font:700 10.5px var(--mono);overflow:hidden}
table.sct th{color:var(--dim);font-weight:600;padding:2px 0;line-height:1.15;cursor:default}table.sct th b{display:block;font-size:10.5px;color:inherit}table.sct th i{display:block;font-style:normal;font-size:8.5px;letter-spacing:-.3px;opacity:.85}
table.sct th.lb,table.sct td.lb{text-align:left;padding:0 6px;white-space:nowrap;text-overflow:ellipsis;font:500 11.5px var(--mono)}table.sct th.lb{font:600 9.5px var(--ui,inherit);text-transform:uppercase;letter-spacing:.03em}
table.sct td.y{background:#27ae60;color:#04130a}table.sct td[data-th]{cursor:pointer}table.sct td[data-th]:hover{outline:1px solid #6b7280;outline-offset:-1px}table.sct td.tot{font-weight:700}
table.sct .scw{display:inline-block;width:46px}
.gvsc{margin:10px 0}@media(max-width:1250px){.gv2.gvsc{grid-template-columns:1fr}}
@media(max-width:700px){table.sct col:first-child{width:132px!important}table.sct col:last-child{width:30px!important}table.sct th i{display:none}table.sct td.lb{font-size:9.5px;padding:0 3px}table.sct .scw{width:36px}table.sct th.lb{font-size:0}}
</style>""")
open(P, 'w', encoding='utf-8').write(s); print('v78 applied')
