"""English reports, machine-readable tables and manuscript linked to a sealed run."""
from base import *
import html,subprocess,math
from fractions import Fraction as F
from collections import Counter
from statistics import median
esc=html.escape
STYLE="""body{font:16px/1.55 Segoe UI,Arial,sans-serif;color:#162d46;max-width:1140px;padding:32px;margin:auto;background:#f9fbfd}h1{font-size:30px}header{background:#103858;color:white;padding:18px 25px;border-left:7px solid #18a493}table{font:14px/1.5 Segoe UI,sans-serif;border-collapse:collapse;background:white;width:100%;font-variant-numeric:tabular-nums}th,td{padding:6px;text-align:right;border-bottom:1px solid #dce6ea}th{text-align:right;background:#e5eff4;position:sticky;top:0}tr:nth-child(even){background:#eff5f7}td:first-child,th:first-child{text-align:left}section{overflow:auto}figure{margin:24px 0;background:white;padding:12px}img{max-width:100%;width:780px}a{color:#135987}p{max-width:920px}figcaption{font-size:14px}"""
def tx(s):
    return ''.join({'_':r'\_','%':r'\%','#':r'\#','&':r'\&','>':r'$>$','<':r'$<$','^':r'\textasciicircum{}','~':r'\textasciitilde{}'}.get(c,c) for c in str(s))
def fmt(v):
    if v is None:return 'NA'
    if isinstance(v,float):return f'{v:.3f}'
    return str(v)
def tabhtml(rows):
    return '<section><table><thead><tr>'+''.join('<th>'+esc(k)+'</th>' for k in rows[0])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(fmt(x))+'</td>' for x in t.values())+'</tr>' for t in rows)+'</tbody></table></section>'
def tables(y,a,m,refs,lib):
    r=a['report'];cfg=m['host']
    T1=[dict(Cohort=q,Planned=r[q]['total'],Paired=r[q]['paired'],Gap=r[q]['gap'],Tie=r[q]['tie'],Smaller=r[q]['smaller_storage'],Shift=r[q]['changed']) for q in ('control','replication','extension','stress')]
    T2=[dict(Case=v['case'],K=v['K'],T=v['T'],m=v['m'],Energy=v['mean_energy'],G=v['W_G'],U=v['W_U'],Gap=v['delta'],Pct=float(F(v['percent_exact'])) if v['percent_exact'] else None,Status='exact' if v['status']=='EXACT_ENUM' else ('no G' if v['status']=='INFEASIBLE_G' else 'partial')) for v in a['energy']]
    T3=[dict(Case=v['case'],F=v['family'],S=v['s_min'],MinW=v['w_at_s_min'],MaxW=v['w_at_s_max'],Ties=v['ties_s'],Common=v['intersection'],Gap=v['delta_sw'],Scope='all' if v['scope']=='all' else 'visited') for v in a['ties']]
    T4=[dict(n=v['n'],r=v['r'],d=v['d'],Masks=v['masks'],Direct=v['direct'],Bound=v['matched'],Conflict=v['disagreement'],Pred=v['t_pred'],Check=v['t_bound_witness']) for v in a['eta']]
    T5=[dict(Case=f"e{v['n']}_{v['k']}",Cost=v['measure'].split('_')[0],Pairs=v['pairs'],**{h:float(F(v[k])) if v[k]!='NA' else None for k,h in [('G','G'),('U','U'),('G_minus_U','Diff'),('lo','Low'),('hi','High')]}) for v in a['paired']]
    T6=[dict(ID=v['id'],Source=v['work'],Year=v['year'],Location=v['locator'],Focus=v['comparison']) for v in refs]
    spec=[('Design and paired coverage','Smaller counts decreases in serialized bytes. Shift counts changed coordinate distributions. '+str(cfg['cores'])+' logical CPU cores. See the protocol and machine record for limits.',T1),
        ('Exact energy and width comparisons','Case codes give n and k. Energy is per symbol. G and U are minimum widths. Gap equals G minus U. Pct uses G as denominator. NA means uncertified.',T2),
        ('Minimizers of total states','MinW and MaxW describe width among S minimizers. Common counts simultaneous minima. Visited rows are provisional.',T3),
        ('Threshold coverage and cut tests','Bound denotes a lower-bound and witness match, distinct from direct enumeration. Pred and Check refer to the cut threshold at m = rp. NA indicates an excluded domain.',T4),
        ('Paired serial timing measurements','Nanoseconds per word for rank and unrank or per build. Diff is median paired G minus U. Low and High are descriptive 95 percent paired bootstrap endpoints. NA indicates too few trials.',T5),
        ('Related work and comparison scope','Source locators are preliminary. Full access notes and links are provided in directory 16. International priority remains open.',T6)]
    ledger=[];assets=[]
    for i,(title,desc,rows) in enumerate(spec,1):
        tag='T%02d'%i;scope='main' if i<=2 else 'supplement';base=y[8]/scope/tag
        src=['01_RAW_DATA/energy.csv','01_RAW_DATA/energy.csv','01_RAW_DATA/ties.csv','01_RAW_DATA/eta.csv','07_STATISTICS/paired.csv','16_LITERATURE/literature.csv'][i-1]
        table(base.with_suffix('.csv'),rows);keys=list(rows[0])
        shown=[[fmt(a) for a in row.values()] for row in rows]
        aligns='l'+'r'*(len(keys)-1)
        if i==6:aligns='lp{31mm}rp{29mm}p{54mm}'
        hdr=' & '.join(map(tx,keys))+r' \\'
        ss=[r'\begingroup\footnotesize\setlength{\tabcolsep}{3pt}',r'\begin{longtable}{'+aligns+'}',r'\caption{'+tx(title)+r'}\label{tab:'+tag+r'}\\',r'\toprule',hdr,r'\midrule\endfirsthead',r'\toprule',hdr,r'\midrule\endhead',r'\bottomrule\endfoot']
        ss+=[' & '.join(map(tx,row))+r' \\' for row in shown]
        ss+=[r'\end{longtable}',tx(desc),r'\par\endgroup']
        put(base.with_suffix('.tex'),'\n'.join(ss)+'\n')
        put(base.with_suffix('.html'),'<meta charset="utf-8"><style>'+STYLE+'</style><h2>'+esc(title)+'</h2><p>'+esc(desc)+'</p>'+tabhtml(rows))
        put(y[8]/'source'/(tag+'.md'),title+'\n\n'+desc+'\n\nInput file: '+src+'\n')
        for j,row in enumerate(rows,1):
            for k,v in row.items():ledger.append(dict(table=tag,row=j,field=k,value=fmt(v),source=src,key=str(list(row.values())[:3]),unit_and_definition=tag+'.md',generator='publication.tables',precision='3 decimals for real values'))
        if lib:
            import openpyxl
            from openpyxl.styles import PatternFill,Font,Alignment
            wb=openpyxl.Workbook();ws=wb.active;ws.title=tag
            ws.append(keys)
            for row in rows:
                ws.append([str(v) if isinstance(v,int) and len(str(v))>15 else v if v is not None else 'NA' for v in row.values()])
            ws.freeze_panes='B2';ws.auto_filter.ref=ws.dimensions
            for column in ws.columns:
                ws.column_dimensions[column[0].column_letter].width=min(47,max(11,max(len(str(c.value)) for c in column)+3))
                for cell in column:
                    if cell.row==1:cell.font=Font(color='FFFFFF',bold=True);cell.fill=PatternFill('solid',fgColor='154566')
                    elif cell.row%2==0:cell.fill=PatternFill('solid',fgColor='EBF4F7')
                    if isinstance(cell.value,float):cell.number_format='0.000'
            info=wb.create_sheet('Notes');info.append([title]);info.append([desc]);info.append([src]);wb.save(base.with_suffix('.xlsx'))
            chk=openpyxl.load_workbook(base.with_suffix('.xlsx'),read_only=True);check(chk.active.max_row==len(rows)+1,'XLSX row count');chk.close()
        check(len(read(base.with_suffix('.csv')))==len(rows),'table size')
        assets.append(dict(id=tag,title=title,caption=desc,source=src,file=scope+'/'+tag+'.tex',digest=sha(base.with_suffix('.tex')),visual_review='PENDING'))
    table(y[20]/'claim_ledger.csv',ledger)
    return assets,spec
def paragraphs(a,m):
    r=a['report'];e=r['extension'];q=r['replication'];L=r['legacy'];z=r['stress']
    smoke=m['mode']=='SMOKE'
    intro='This is a software smoke test. It cannot support a scientific conclusion.' if smoke else (
      f"The frozen extension included {e['total']} cases. Among {e['paired']} exact pairs, {e['gap']} had a strictly smaller optimal peak width under free selection and {e['tie']} tied. "
      f"The separate replication cohort contained {q['paired']} exact pairs with {q['gap']} strict gaps. These finite counts do not estimate a population frequency.")
    return [('Abstract',intro),
    ('Introduction','This appendix replays the V8 design. The historical extension label refers to previously studied cases. A fixed energy boundary can be completed in different ways while preserving code size and mean energy. We ask whether keeping whole groups can require more deterministic states at the busiest cut.'),
    ('Related work','The branch selection example of Gultekin and Willems (2019) targets the path count. Lafferty and Vardy (1999) discuss a binary fixed-code representation. See T06 and the literature log for the limits of these comparisons. Worldwide priority has not been established.'),
    ('Model and objectives','The amplitudes are 1, 3, 5 and 7. A code contains all words below the energy threshold and a fixed number from the threshold shell. Group membership is indexed by the final non-unit position and amplitude. Active states correspond to distinct nonempty continuation sets at each internal cut. We minimize maximum width and separately minimize the sum of internal widths.'),
    ('Methods and mathematical checks','A lexicographic partition enumerates selected words or their complements. Flipping one word updates one residual per cut. Histogram counts are reconciled against binomial coefficients. Each selected witness is decoded from its serialized table. Independent external-weight bounds for the equal-deviation model are documented in the proof supplement. This model uses a distinct cost function.'),
    ('Complexity and protocol','For D boundary words and m selections there are binomial(D,m) free codes. The exhaustive search is combinatorial. The stress cohort is capped at 50,000 free choices per case. All widths use a fixed coordinate order. Timings are paired, exclude warm-ups and describe this machine only.'),
    ('Results',f"Replication. {q['gap']} strict gaps and {q['tie']} ties in {q['paired']} pairs. Serialized bytes fell in {q['smaller_storage']} pairs and coordinate marginals changed in {q['changed']}. Extension. {e['gap']} strict gaps in {e['paired']} exact pairs. The stress set has {z['total']} cases. Its partial searches are excluded from the V8 replay decision. There are {r['delta_sw_positive']} positive objective gaps across all fully enumerated families, including controls."),
    ('Theory checks',f"The run examined {r['threshold_masks']} cut sets. There were {r['disagreements']} discrepancies in first-size checks, {r['rp_open']} unresolved fixed-size checks and {r['t_unresolved']} family-level cut predictions unresolved or different. Counts based on matching bounds and constructions depend on the first-event argument. They are not exhaustive trials. The separate dynamic program produced {r['dp_rows']} rows."),
    ('Secondary benchmarks',f"The measured reference comparison gave {L['bct'].get('WIN',0)} BCT wins, {L['bct'].get('LOSS',0)} losses and {L['bct'].get('NO_F1',0)} BCT-only cases. Quality and speed are separate medians. The REL120 speed ratio was {float(F(L['rel']['speed'])):.5f}. See directories 06, 07, 10 and 11 for paired budgets and coverage."),
    ('Discussion and limitations','Free selection includes all feasible whole-group choices. A strict gap demonstrates that the restriction has a cost on that case. Width is not a surrogate for measured speed or channel performance. The study is conditional on its input grid, ordering and hardware. Original Band-ESS and QESS performance was not measured.'),
    ('Conclusion',intro if smoke else 'V8 replay decision on previously studied cases is '+r['decision']+'. Any stronger statement requires separate evidence. See the supplementary records for open cases and negative outcomes.'),
    ('Availability and declarations','The sealed run includes raw data, certificates and replay scripts. Public deposition, authorship, competing interests, funding, ethics review and the exact AI disclosure are pending author confirmation. This working draft requires independent review.')]
def render(y,a,m):
    for k in [8,9]:
        for s in ['main','supplement','source']:(y[k]/s).mkdir(exist_ok=True,parents=True)
    for k,file in [(3,'claims.md'),(4,'proofs.md'),(5,'prior_art.md'),(16,'literature.csv'),(19,'journal.md'),(20,'review.md')]:
        shutil.copy2(ROOT/'docs'/file,y[k]/file)
    shutil.copy2(ROOT/'protocol/DESIGN.md',y[15]/'DESIGN.md')
    shutil.copy2(ROOT/'templates/references.bib',y[17]/'references.bib')
    shutil.copy2(ROOT/'templates/author_review.md',y[19]/'author_review.md')
    refs=read(y[16]/'literature.csv');lib=True
    try:import openpyxl,graphics
    except ImportError as ex:lib=False;put(y[20]/'DEPENDENCIES.txt',str(ex)+'\nInstall the lock and use Rebuild.\n')
    ta,spec=tables(y,a,m,refs,lib)
    figs=graphics.figures(y,a,m) if lib else []
    if not lib:put(y[9]/'PENDING.txt','Install publication dependencies, then use Rebuild. No figures rendered.')
    title='Replication study of boundary selection and deterministic trellis width'
    note='SMOKE TEST ONLY' if m['mode']=='SMOKE' else 'V9   /   V8 REPLAY   /   WORKING DRAFT'
    sections=paragraphs(a,m)
    if lib:graphics.portable_pdf(y,sections,figs,spec,note)
    md='# '+title+'\n\n**'+note+'**\n\n'+'\n\n'.join('## '+h+'\n\n'+s for h,s in sections)
    put(y[17]/'manuscript.md',md);put(y[21]/'REPORT.md',md+'\n\nSee REPORT.html for figures and tables.\n')
    head='<meta charset="utf-8"><title>'+title+'</title><style>'+STYLE+'</style><header>'+note+'<h1>'+title+'</h1>'+esc(m['id'])+'</header>'
    ht=head+''.join('<h2>'+h+'</h2><p>'+esc(s)+'</p>' for h,s in sections[:1])
    for item in figs:
        ht+='<figure><img alt="'+esc(item['alt'])+'" src="../09_FIGURES/'+item['file'].replace('.pdf','.svg')+'"><figcaption><b>'+item['id']+'</b> '+esc(item['caption'])+'</figcaption></figure>'
    for t,(name,desc,rows) in zip(ta,spec):
        ht+='<h2>'+t['id']+' &nbsp; '+esc(name)+'</h2><p>'+esc(desc)+'</p>'+tabhtml(rows)
    ht+=''.join('<h2>'+h+'</h2><p>'+esc(s)+'</p>' for h,s in sections[1:])
    put(y[21]/'REPORT.html',ht)
    doc=[r'\documentclass[10pt]{article}',r'\usepackage[a4paper,margin=18mm]{geometry}',r'\usepackage{graphicx,booktabs,longtable,amsmath}',r'\setlength{\parindent}{0pt}\setlength{\parskip}{4pt}\emergencystretch=2em',
         r'\begin{document}',r'\title{'+title+r'}\author{'+note+r'}\date{}\maketitle']
    for h,s in sections:
        doc+=[r'\section*{'+tx(h)+'}',tx(s)]
        if h=='Model and objectives':doc+=[r'\[ W_j(C)=|\{R_j(u)\ne\emptyset\}|,\quad R_j(u)=\{v:uv\in C\},\quad W=\max_j W_j,\quad S=\sum_j W_j.\]'.replace(r'\{R_j(u)\ne\emptyset\}',r'\{R_j(u):R_j(u)\ne\emptyset\}')]
    doc+=[r'\section*{Selected references}',r'Y. C. G\"ultekin and F. M. J. Willems. Building the Optimum Enumerative Shaping Trellis. SITB, 2019, p. 34.\par',r'J. Lafferty and A. Vardy. Ordered binary decision diagrams and minimal trellises. IEEE Transactions on Computers, 1999. DOI 10.1109/12.795225.']
    for ix,t in enumerate(figs):
        if ix%2==0:doc.append(r'\clearpage')
        doc+=[r'\begin{center}\includegraphics[width=.93\linewidth,height=.35\textheight,keepaspectratio]{../09_FIGURES/'+t['file']+r'}\end{center}',r'\textbf{'+t['id']+r'.} '+tx(t['caption'])+r'\par']
    for t in ta:doc+=[r'\clearpage\input{../08_TABLES/'+t['file']+'}']
    put(y[17]/'manuscript.tex','\n'.join(doc+[r'\end{document}'])+'\n')
    state='PENDING_TEX'
    if shutil.which('pdflatex'):
        try:
            for _ in range(2):
                cp=subprocess.run(['pdflatex','-no-shell-escape','-interaction=nonstopmode','-halt-on-error','manuscript.tex'],cwd=y[17],capture_output=True,timeout=150)
                if cp.returncode:break
            put(y[20]/'tex.log',cp.stdout+cp.stderr)
            state='BUILT_REVIEW_PENDING' if not cp.returncode else 'FAILED_TEX'
            if cp.returncode:(y[17]/'manuscript.pdf').unlink(missing_ok=True)
        except (OSError,subprocess.TimeoutExpired) as ex:put(y[20]/'tex_error.txt',str(ex));state='FAILED_TEX'
    put(y[17]/'BUILD.md','# Build\n\nRun pdflatex -no-shell-escape manuscript.tex twice from this directory in a disposable copy of the results tree. Keep the sibling figure and table folders. The source is a review draft. Inspect the PDF and adapt to the venue.\n')
    put(y[20]/'assets.json',ta+figs)
    table(y[20]/'asset_checks.csv',[dict(id=t['id'],digest=t['digest'],rendered='YES',review='PENDING',source=t['source']) for t in ta+figs])
    for i in (8,9):put(y[i]/'source/REBUILD.md','# Rebuild\n\nUse python -B run.py rebuild '+m['id']+' from the original project with the matching work directory. The command produces a separate revision. The source snapshot contains the plotting and table scripts.\n')
    put(y[20]/'review_flags.json',dict(technical='computed',external_review='PENDING',visual_review='PENDING',submission='HOLD',previous_priority='UNVERIFIED',second_machine='PENDING',scoring='AWAITING_INDEPENDENT_REVIEW',tex=state,figure_count=len(figs),tables=len(ta)))
    put(y[14]/'environment.json',dict(host=m['host'],at_run_creation=m['created'],seed=m['seed'],
        timing='wall_ns includes one build and both batches. Peak memory is cumulative and historical timing jobs use separate processes.'))
    put(y[21]/'INDEX.json',manifest(y[21].parent))
    return state if lib else 'MISSING_RENDERER'
