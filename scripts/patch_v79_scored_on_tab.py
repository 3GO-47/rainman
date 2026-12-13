"""v79 — F2 Matchups > Scored On: the v78 "who has scored on this defense" tables for every game of the week on one page.
One block per game (kickoff order): the home defense (what the visitors face) beside the visiting defense. Each table is
the Game View table unchanged — columns = that defense's games so far (week over opponent), rows = QB (rushing TD) · RB1 ·
RB2 · WR1 · WR2 · WR3 · WR4+ · TE1 · TE2 with the player the offense puts there this week, green where the slot scored
(the count when 2+), games-scored / games at the end, every cell opens that slot's lines for the game. Follows the global
bar: week (only weeks before it), slate, game, team and position. Built in the browser from the game logs. Game View is
untouched (scoredOn only gains an optional row list). Rerunnable.
Usage: python3 scripts/patch_v79_scored_on_tab.py [path-to-html]   (default scripts/dashboard_template.html)"""
import os, sys
if len(sys.argv) > 1:
    P = sys.argv[1]
else:
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    P = 'scripts/dashboard_template.html'
s = open(P, encoding='utf-8').read()
if '/* v79 */' in s:
    print('v79 already applied'); sys.exit(0)
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:110])
    s = s.replace(old, new)
# the tab: F2 Matchups, right after Game View
rep("c:'test',sub:'gameview'},", """c:'test',sub:'gameview'},
   {id:'scoredon',label:'Scored On',desc:'every game this week on one page: which position slots have scored on each defense, week by week \\u2014 a green mark where the slot got in the end zone',c:'test',sub:'scoredon'},""")
rep('<div id="gameview" hidden></div>', '<div id="gameview" hidden></div><div id="scoredon" hidden></div>')
rep("'labgrid','gameview','tdgridTest'", "'labgrid','gameview','scoredon','tdgridTest'")
rep("['test',gameView],", "['test',gameView],['test',scoredOnView],")
# Game View's table builder takes an optional row list (the position filter); three-argument calls are unchanged
rep("function scoredOn(def,off,wk){", "function scoredOn(def,off,wk,rows){")
rep("const body=SC_ROWS.map(g=>{let k=0;const u=mine(g);", "const body=(rows||SC_ROWS).map(g=>{let k=0;const u=mine(g);")
rep("function gameView(){", r"""/* v79 */function scoredOnView(){
  const el=$('#scoredon'),memo={};
  const side=(def,off,wk,rows)=>{const k=[wk,def,off,rows.join()].join('|');
    return memo[k]||(memo[k]=`<div class="sos"><h4>${tcell(def)} defense <span class="mini">what ${off} faces</span></h4>${scoredOn(def,off,wk,rows)}</div>`)};
  function render(){
    const wk=G.week,gs=GAMES(wk).filter(g=>inF(g[GM.vis])||inF(g[GM.home]));
    const rows=SC_ROWS.filter(g=>inP(posOf(g)));
    if(!gs.length||!rows.length){el.innerHTML=`<p class="note">${gs.length?'no offensive slot in that position filter':'no games in this filter'}</p>`;return}
    const cnt={};J.logs.forEach(l=>{if(l[LOG.season]===LAST_SE&&l[LOG.week]<wk)(cnt[l[LOG.opp]]=cnt[l[LOG.opp]]||new Set()).add(l[LOG.week])});
    let n=0;gs.forEach(g=>[g[GM.vis],g[GM.home]].forEach(t=>{n=Math.max(n,cnt[t]?cnt[t].size:0)}));
    el.innerHTML=`<div class="sog" style="--sow:${Math.max(880,2*(208+20*n)+34)}px">${gs.map(g=>{const v=g[GM.vis],h=g[GM.home];
      return `<div class="panel sogame"><div class="sohd"><b>${tcell(v)} <span class="dim">@</span> ${tcell(h)}</b><span class="mini">${kickLbl(g)}</span></div><div class="sopair">${side(h,v,wk,rows)}${side(v,h,wk,rows)}</div></div>`}).join('')}</div>`;
    el.querySelectorAll('.plink[data-p]').forEach(p=>p.onclick=()=>playerPop(p.dataset.p));
    if(typeof logoize==='function')logoize(el)}
  render();RR.push(render)}
function gameView(){""")
rep("const BOOT=[", r"""INTRO.scoredon={what:'Who has scored on each defense, week by week — every game on the slate.',how:['one block per game, kickoff order: the home defense (what the visitors face) beside the visiting defense','columns = that defense\'s games so far, week over opponent · rows = QB (rushing) · RB1 · RB2 · WR1 · WR2 · WR3 · WR4+ · TE1 · TE2, with the player the offense puts there this week','green = that slot scored a rushing or receiving touchdown (a number = two or more) · TD = games scored / games played · click a cell for the stat lines · week, slate, game, team and position filters apply']};
Object.assign(NOTES,{scoredon:['v79','new tab: the Game View tables of who has scored on each defense, for every game of the week on one page']});
const BOOT=[""")
rep("</style>", """/* v79 */.sog{display:grid;grid-template-columns:repeat(auto-fill,minmax(var(--sow,880px),1fr));gap:10px;align-items:start}
.sog .sogame{margin:0;padding:8px 10px;overflow:hidden}.sohd{display:flex;align-items:baseline;gap:12px;flex-wrap:wrap;margin-bottom:7px;font:700 13px var(--mono)}.sohd .mini{font-weight:400}
.sopair{display:grid;grid-template-columns:1fr 1fr;gap:10px;align-items:start}.sos{min-width:0}.sos h4{margin:0 0 2px;font:600 9.5px var(--mono);letter-spacing:1.4px;text-transform:uppercase;color:var(--dim)}
@media(min-width:701px){#scoredon table.sct col:first-child{width:170px!important}#scoredon table.sct col:last-child{width:38px!important}}
@media(max-width:1100px){.sog{grid-template-columns:1fr}}@media(max-width:700px){.sopair{grid-template-columns:1fr}}
</style>""")
open(P, 'w', encoding='utf-8').write(s); print('v79 applied to', P)
