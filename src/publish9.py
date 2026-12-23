"""V9 publication pass. Called only after completion and validation of the numeric core."""
from base import *
from paperdata import TITLE,table_specs,narrative,negative,compare_rows
from publication import tx,esc,tabhtml,STYLE
import science9,textwrap,math,io
from fractions import Fraction as F
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.colors import ListedColormap
from matplotlib.ticker import MaxNLocator
from PIL import Image
import openpyxl
from openpyxl.styles import PatternFill,Font,Alignment
INK='#102F45';BLUE='#225791';TEAL='#007463';AMBER='#AB471B';MID='#476379';FAINT='#DBE7EC'
def style():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8.5,
    'axes.titlesize':9.5,'axes.titleweight':'bold','axes.spines.top':False,'axes.spines.right':False,
    'axes.axisbelow':True,'text.color':INK,'axes.labelcolor':INK,'axes.titlecolor':INK,
    'axes.edgecolor':'#9BB4BF','legend.frameon':False,'legend.fontsize':8,
    'xtick.color':MID,'ytick.color':MID,'pdf.fonttype':42,'svg.fonttype':'none','text.usetex':False})
def charts(d,s):
    stop=s['limits'][0]
    def panel(height=3.46):
        f,ax=plt.subplots(1,2,figsize=(7.15,height),layout='constrained')
        for a in ax:
            a.grid(axis='y',color=FAINT,lw=.65)
            a.yaxis.set_major_locator(MaxNLocator(integer=True))
        return f,ax
    f,(a,b)=panel()
    c=d['coverage'];n=[r['n'] for r in c]
    a.plot(n,[x['formula'] for x in c],c=INK,lw=1.45,label='Count formula')
    a.scatter(n,[x['retained'] for x in c],s=23,facecolor='white',edgecolor=TEAL,lw=1.4,label='Enumeration',zorder=4)
    a.set(ylim=(0,None),xlabel='Number of vertices, n',ylabel='Graphs with peak at most two')
    a.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=7))
    if stop>14:a.axvspan(14.5,stop+.3,color='#E9F4F0',zorder=-2,label='Extension')
    a.set_title('A    Total counts',loc='left');a.legend(loc='upper left')
    focus=min(10,stop)
    h=[x for x in d['coefficients'] if x['n']==focus]
    m=[x['m'] for x in h]
    b.bar(m,[x['N_observed'] for x in h],color=BLUE,width=.82,label='Enumeration')
    b.scatter(m,[x['N_formula'] for x in h],c=AMBER,s=12,marker='x',lw=.95,zorder=3,label='Coefficient')
    b.set(xlabel='Selected edges, m',ylabel='Number of graphs',xlim=(-1,max(m)+1))
    b.set_title(f'B    Edge counts at n = {focus}',loc='left');b.legend(loc='upper right')
    b.xaxis.set_major_locator(MaxNLocator(integer=True,nbins=6))
    yield f,'Counting ordered graphs','coverage coefficients','The left panel compares counts over all edge sizes. The right panel retains zero coefficients. A cross at the tip of a bar indicates agreement.'
    f,axes=plt.subplots(1,4,figsize=(7.15,2.65),layout='constrained')
    bits=['00','01','10','11']
    by={x['edges']:x['peak'] for x in d['patterns']}
    for k,(ax,ends) in enumerate(zip(axes,bits)):
        z=[[by[ends[0]+r+c+ends[1]] for c in bits] for r in bits]
        ax.imshow(z,cmap=ListedColormap([TEAL,'#F4D9C0','#D8DEEA']),vmin=2,vmax=4,interpolation='nearest')
        for i in range(4):
            for j in range(4):ax.text(j,i,str(z[i][j]),ha='center',va='center',color='white' if z[i][j]==2 else INK,weight='bold')
        ax.set_xticks(range(4),bits);ax.set_yticks(range(4),bits if k==0 else ['']*4)
        ax.set_title('12, 34 = '+ends);ax.tick_params(length=0)
        ax.set_xlabel('23, 24')
        if not k:ax.set_ylabel('13, 14')
        for sp in ax.spines.values():sp.set_visible(False)
    yield f,'All ordered four-vertex patterns','patterns','Cells show peak active width. Each bit indicates the presence of the corresponding edge. Panel bits specify edges 12 and 34, row bits 13 and 14, and column bits 23 and 24. Teal cells satisfy the width bound.'
    rows=compare_rows(d)
    f,ax=plt.subplots(figsize=(7.15,max(2.95,1.4+.225*len(rows))),layout='constrained')
    for i,x in enumerate(rows):
        ax.plot([x['W_U'],x['W_G']],[i,i],c='#B0C5CC',lw=1.9)
    idx=list(range(len(rows)))
    ax.scatter([r['W_G'] for r in rows],idx,s=56,facecolors='white',edgecolors=BLUE,lw=1.7,marker='s',label='G minimum',zorder=3)
    ax.scatter([r['W_U'] for r in rows],idx,s=22,color=AMBER,marker='o',label='U minimum',zorder=4)
    ax.set_yticks(idx,[f"n={r['n']}     ({r['sevens']}, {r['four_threes']})" for r in rows])
    ax.invert_yaxis();ax.margins(y=.12,x=.1);ax.grid(axis='x',color=FAINT)
    ax.set_xlabel('Minimum peak width');ax.set_ylabel('Length and stratum (a, b)')
    ax.xaxis.set_major_locator(MaxNLocator(integer=True));ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2)
    yield f,'Matching pooled amplitude counts at T = 7','pooled','Each row compares the same pooled counts. The pair (a, b) counts words with a seven and words with four threes. A dot inside a square means a tie. Strata without grouped codes are listed separately.'
    f,(a,b)=panel()
    for fml,color,mark,offs in [('G',BLUE,'s',-.18),('U',AMBER,'o',.18)]:
        r=[x for x in d['product_profiles'] if x['n']==10 and x['family']==fml]
        a.plot([x['cut'] for x in r],[x['W'] for x in r],marker=mark,ls='--' if fml=='U' else '-',ms=4.8,
            color=color,mfc='white' if fml=='G' else color,label=fml)
        b.bar([i+offs for i in range(len(d['products']))],
              [x['bytes_'+fml] for x in d['products']],width=.35,color=color,label=fml,hatch='//' if fml=='U' else None,edgecolor='white',linewidth=.45)
    a.set(xlabel='Internal cut',ylabel='Distinct active residuals',ylim=(0,4))
    a.set_xticks(range(1,10));a.set_title('A    Width profile at n = 10',loc='left');a.legend(ncol=2)
    b.set_xticks(range(len(d['products'])),[str(x['n']) for x in d['products']])
    b.set(xlabel='Number of coordinates, n',ylabel='Serialized bytes')
    b.set_title('B    Dense tables',loc='left');b.margins(y=.24);b.legend(ncol=2,loc='upper left')
    yield f,'Fixed witness profiles and storage','product_profiles products','The grouped graph and consecutive bipartite graph have equal size and pooled amplitude counts. Storage follows the state sum in the specified format. These are fixed witnesses.'
    f,ax=plt.subplots(figsize=(7.15,3.2),layout='constrained')
    times=d['product_times']
    for j,t in enumerate(times):
        raw=[x for x in d['product_trials'] if x['phase']=='measured' and x['n']==t['n']]
        v={(x['trial'],x['family']):F(x[t['op']+'_ns'],x['words']) for x in raw}
        diff=[float(v[i,'G']-v[i,'U']) for i in range(1,t['pairs']+1)]
        ax.scatter(diff,[j+.25*((i+.5)/len(diff)-.5) for i in range(len(diff))],s=14,color='#88A4B9',alpha=.85,label='Paired trials' if not j else None)
        if t['low'] is not None:ax.plot([float(F(t['low'])),float(F(t['high']))],[j,j],color=TEAL,lw=2.3,label='Bootstrap interval' if not j else None)
        ax.scatter(float(F(t['diff'])),j,c=INK,marker='D',s=25,zorder=4,label='Median' if not j else None)
    ax.axvline(0,c=AMBER,ls='--',lw=1.1);ax.set_yticks(range(len(times)),[f"n={x['n']}    {x['op']}" for x in times])
    ax.invert_yaxis();ax.margins(y=.13);ax.grid(axis='x',color=FAINT)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=3);ax.set_xlabel('Time difference, G minus U (ns per word)')
    yield f,'Rank and unrank timings','product_trials product_times','Positive differences mean less time for U. Markers show within-trial differences after warm-up. Vertical offsets separate trial indices.'+(' Intervals are omitted in SMOKE.' if s['mode']=='SMOKE' else ' Segments show descriptive paired bootstrap intervals on this machine.')
def fmt(x):
    if x is None or x=='':return 'NA'
    if type(x)==int:return f'{x:,}'
    return str(x)
def table_image(rows,width=7.15):
    labels=list(rows[0]);cells=[[fmt(v) for v in row.values()] for row in rows]
    w=[max(len(t) for t in z)+2 for z in zip(labels,*cells)]
    f,ax=plt.subplots(figsize=(width,1.1+.233*(len(rows)+1)))
    f.subplots_adjust(left=.016,bottom=.085,right=.984,top=1-.66/f.get_figheight());ax.axis('off')
    tab=ax.table(cellText=cells,colLabels=labels,cellLoc='right',colLoc='right',bbox=[0,0,1,1],colWidths=[v/sum(w) for v in w])
    tab.auto_set_font_size(False);tab.set_fontsize(8.1)
    for (row,col),cell in tab.get_celld().items():
        cell.PAD=.07;cell.set_linewidth(0)
        cell.set_facecolor(INK if not row else ('#EAF3F5' if row%2 else 'white'))
        cell.get_text().set_color('white' if not row else (TEAL if col==0 else INK))
        if not row or not col:cell.get_text().set_weight('bold')
    f.canvas.draw()
    for cell in tab.get_celld().values():
        t=cell.get_text()
        while t.get_window_extent().width>cell.get_window_extent().width*.92 and t.get_fontsize()>6.5:t.set_fontsize(t.get_fontsize()-.25)
    return f
def book(path,specs):
    wb=openpyxl.Workbook();index=wb.active;index.title='Contents'
    index.append(['ID','Table','Source in 01_RAW_DATA/v9','Reading guide'])
    for tag,title,key,rows,cap in specs:
        index.append([tag,title,key+'.csv',cap]);index.cell(index.max_row,1).hyperlink=f"#'{tag}'!A1"
        ws=wb.create_sheet(tag);ws.append(list(rows[0]))
        for r in rows:
            vals=[]
            for k,x in r.items():
                if x is None:x='NA'
                elif tag=='T06' and k in ('G','U','Paired','Low','High'):x=float(x)
                elif type(x)==int and abs(x)>=10**15:x=str(x)
                vals.append(x)
            ws.append(vals)
        ws.freeze_panes='B2';ws.auto_filter.ref=ws.dimensions;ws.sheet_view.showGridLines=False
        for col in ws.columns:ws.column_dimensions[col[0].column_letter].width=max(11,max(len(fmt(c.value)) for c in col)+4)
    for i,w in zip('ABCD',[10,43,27,76]):index.column_dimensions[i].width=w
    for ws in wb:
        for i,row in enumerate(ws.rows):
            ws.row_dimensions[i+1].height=65 if ws==index and i else 22
            for c in row:
                c.font=Font(name='Calibri',size=11,bold=not i,color='FFFFFF' if not i else '102F45')
                c.fill=PatternFill('solid',fgColor='102F45' if not i else ('EBF3F5' if i%2 else 'FFFFFF'))
                c.alignment=Alignment(vertical='center',wrap_text=ws==index,horizontal='left' if ws==index else 'right')
                if ws.title=='T06' and i and c.column>=4 and isinstance(c.value,float):c.number_format='0.00'
    wb.save(path);wb.close()
    r=openpyxl.load_workbook(path,read_only=True)
    try:
        for tag,_,_,rows,_ in specs:
            out=list(r[tag].values)
            check(out[0]==tuple(rows[0]) and len(out)==len(rows)+1,'workbook headers')
            for exp,got in zip(rows,out[1:]):
                for key,x,v in zip(exp,exp.values(),got):
                    if tag=='T06' and key in ('G','U','Paired','Low','High') and x is not None:check(abs(float(x)-v)<.0001,'workbook time')
                    else:check(('NA' if x is None else str(x))==str(v),'workbook values')
    finally:r.close()
def table_tex(name,title,rows,cap):
    keys=list(rows[0])
    content=[r'\begin{table}[htbp]\centering\small',r'\caption{'+tx(title)+r'}\label{tab:'+name+'}',
          r'\setlength{\tabcolsep}{4pt}\begin{tabular}{'+'r'*len(keys)+r'}\toprule',
          ' & '.join(map(tx,keys))+r' \\ \midrule']
    content.extend(' & '.join(tx(fmt(v)) for v in x.values())+r' \\' for x in rows)
    return '\n'.join(content+[r'\bottomrule\end{tabular}\par\medskip',r'\begin{minipage}{.97\linewidth}\footnotesize '+tx(cap)+r'\end{minipage}',r'\end{table}'])+'\n'
def page(pdf,note,run,title,paras):
    f=plt.figure(figsize=(8.27,11.69))
    f.text(.08,.943,note,color=TEAL,weight='bold',size=9)
    f.text(.08,.891,title,weight='bold',size=19)
    f.add_artist(plt.Line2D([.08,.92],[.867,.867],color=TEAL,lw=1.3))
    h=.835
    for head,para in paras:
        f.text(.08,h,head,size=12,weight='bold',va='top')
        lines=textwrap.wrap(para,width=87)
        h-=.029;f.text(.08,h,'\n'.join(lines),size=10.2,va='top',linespacing=1.46)
        h-=.0183*len(lines)+.027
    check(h>.039,'report text overflow')
    f.text(.08,.044,run,size=8.3,color=MID)
    f.text(.92,.044,'OW-ESS   /   9.1',size=8.3,ha='right',color=MID)
    pdf.savefig(f);plt.close(f)
def appendix_png(y,mode):
    # Give every legacy CSV a printable companion without changing its data.
    registry=[]
    for info in get(y[20]/'assets.json'):
        if not info['id'].startswith('T'):continue
        csvfile=(y[8]/info['file']).with_suffix('.csv')
        rows=read(csvfile)
        for row in rows:
            for k,v in row.items():
                if v and (k=='Pct' or (info['id']=='T05' and k in ('G','U','Diff','Low','High'))):
                    row[k]=f'{float(v):.3f}'
        for start in range(0,len(rows),18):
            end=min(start+18,len(rows));name=csvfile.stem
            if len(rows)>18:name+=f'_{start//18+1:02d}'
            path=csvfile.with_name(name+'.png')
            f=table_image(rows[start:end],8.9 if info['id']=='T06' else 7.45)
            label=info['id']+'   '+info['title']+('   /   SMOKE' if mode=='SMOKE' else '')
            f.text(.018,1-.31/f.get_figheight(),label,size=10.3,weight='bold',va='center')
            f.text(.982,1-.31/f.get_figheight(),f'{start+1}-{end} of {len(rows)}',ha='right',va='center',color=TEAL,size=8.6)
            f.savefig(path,dpi=600,facecolor='white');plt.close(f)
            with Image.open(path) as im:
                check(im.width>=4200 and min(im.info['dpi'])>=599,'appendix resolution')
                im.verify()
            registry.append(dict(source=csvfile.relative_to(y[8]).as_posix(),first=start+1,last=end,
                file=path.relative_to(y[8]).as_posix(),sha256=sha(path)))
    check(len({x['source'] for x in registry})==6,'replication table coverage')
    table(y[20]/'replication_png.csv',registry)
def produce(y,a,m):
    print('Reducing graph, composition and timing records',flush=True)
    data,s=science9.reduce(y[1],a,m['mode'])
    root=y[1].parent/'00_PAPER';raw=y[1]/'v9';fig=root/'figures';tab=root/'tables'
    for path in (raw,fig,tab):path.mkdir(parents=True,exist_ok=True)
    for k,rs in data.items():table(raw/(k+'.csv'),rs)
    put(y[2]/'V9.json',s)
    print('Independent overlap checks:',len(data['T2_overlap']),'cells. Differences:',s['overlap_issues'],flush=True)
    table(y[12]/'graph_and_control_flags.csv',s['issues'],['n','test','key','expected','observed'])
    table(y[13]/'V9_limits.csv',negative(data),['scope','case','metric','outcome'])
    for i,file in [(4,'graph_proofs.md'),(5,'graph_prior_art.md'),(18,'dictionary.md')]:
        shutil.copy2(ROOT/'docs'/file,y[i]/file)
    shutil.copy2(ROOT/'protocol/protocol.json',y[15]/'protocol.json')
    note=('SMOKE TEST ONLY   /   NO SCIENTIFIC DECISION' if s['mode']=='SMOKE' else 'FULL STUDY   /   REVIEW DRAFT')
    run=m['id'];paras=narrative(data,s,a);spec=table_specs(data)
    style()
    book(tab/'Tables.xlsx',spec);assets=[]
    appendix_png(y,m['mode'])
    structure=[r'\documentclass[11pt]{article}',r'\usepackage[a4paper,margin=20mm]{geometry}',r'\usepackage{graphicx,booktabs,amsmath}',r'\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}',
        r'\begin{document}',r'\title{'+tx(TITLE)+r'}\author{'+tx(note)+r'}\date{\small '+tx(run)+r'}\maketitle']
    md=['# '+TITLE,'**'+note+'**  \n'+run]
    web=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'+TITLE+'</title><style>'+STYLE+
       'header{border-radius:6px}nav{padding:18px 0;line-height:2.2}nav a{margin-right:20px}figure{padding:20px;margin:24px 0}figcaption{max-width:820px}h2{margin-top:32px}summary{cursor:pointer} @media print{nav{display:none}figure,section{break-inside:avoid}}</style><body><header>'+note+'<h1>'+TITLE+'</h1>'+esc(run)+'</header>']
    links=[('Report PDF','REPORT.pdf'),('Workbook','tables/Tables.xlsx'),('Figures','#figures'),('Tables','#tables'),('Negative results','../13_NEGATIVE_RESULTS/V9_limits.csv'),('Discrepancies','../12_COUNTEREXAMPLES/graph_and_control_flags.csv'),('Proofs','../04_PROOFS/graph_proofs.md'),('Data dictionary','../18_SUPPLEMENTARY/dictionary.md'),('V8 replay','../21_FINAL_REPORTS/REPORT.html'),('Prior art','../05_NOVELTY/graph_prior_art.md'),('Protocol','../15_REPRODUCIBILITY/DESIGN.md')]
    web.append('<nav>'+''.join(f'<a href="{link}">{name}</a>' for name,link in links)+'</nav>')
    md.append(' · '.join('['+label+']('+path+')' for label,path in links if not path.startswith('#')))
    for h,txt in paras:
        md.extend(['## '+h,txt]);structure.extend([r'\section*{'+tx(h)+'}',tx(txt)])
        web.append('<h2>'+esc(h)+'</h2><p>'+esc(txt)+'</p>')
    structure.extend([r'\section*{Model and traceability}',r'\[R_j(u)=\{v:uv\in C\},\quad W_j=|\{R_j(u):R_j(u)\ne\emptyset\}|,\quad W=\max_{1\le j<n}W_j,\quad S=\sum_{j=1}^{n-1} W_j.\]',
        r'The proof supplement in directory 04 gives the counting argument. Directory 05 documents prior-art boundaries. The code and run protocol are in directory 15. For the historical control see Y. C. G\"ultekin, TU Eindhoven doctoral thesis (2020), Fig. 7.3, lower diagram. Independent review and source verification remain pending.'])
    def asset(pdf,f,tag,title,cap,key,istable=False):
        folder=tab if istable else fig
        output=folder/tag
        label=tag+'    '+title+('    /    SMOKE' if s['mode']=='SMOKE' else '')
        if istable:
            f.text(.02,1-.33/f.get_figheight(),label,size=11,weight='bold',va='center')
        else:
            f.suptitle(label,fontsize=11,weight='bold')
        f.canvas.draw()
        for ext in (['png','pdf'] if istable else ['png','pdf','svg']):
            f.savefig(output.with_suffix('.'+ext),dpi=600,facecolor='white')
        file=output.with_suffix('.png')
        with Image.open(file) as im:
            check(im.width>=4200 and min(im.info.get('dpi',(0,0)))>=599,'resolution')
            im.verify()
        lines=textwrap.wrap(cap,100)
        f.text(.03,-.064,'\n'.join(lines),fontsize=8.3,color=MID,va='top',linespacing=1.45,transform=f.transFigure)
        pdf.savefig(f,bbox_inches='tight',pad_inches=.21);plt.close(f)
        path=file.relative_to(root).as_posix()
        paths=['../01_RAW_DATA/v9/'+z+'.csv' for z in key.split()]
        row=dict(id=tag,title=title,caption=cap,source=paths,path=path,sha256=sha(file),dpi=600)
        assets.append(row)
        href=path[:-3]
        src=' · '.join('<a href="'+p+'">'+Path(p).stem+'</a>' for p in paths)
        formats=['png','pdf','svg'] if not istable else ['png','pdf']
        refs=' · '.join(f'<a href="{href}{x}">{x.upper()}</a>' for x in formats)
        web.append('<figure><img src="'+href+('png' if istable else 'svg')+'" alt="'+esc(title+'. '+cap)+'"><figcaption><b>'+tag+'</b> '+esc(cap)+'<p>'+refs+' &nbsp; Data &nbsp; '+src+'</p></figcaption></figure>')
        md.append('!['+title+']('+path+')\n\n**'+tag+'** '+cap)
        if not istable:
            structure.extend([r'\begin{figure}[p]\centering\includegraphics[width=.97\linewidth,height=.65\textheight,keepaspectratio]{'+href+'pdf}',r'\caption{'+tx(title+'. '+cap)+r'}\end{figure}'])
    with PdfPages(root/'REPORT.pdf',metadata={'Title':TITLE,'Subject':note}) as pdf:
        page(pdf,note,run,TITLE,paras[:5])
        page(pdf,note,run,'Controls and interpretation',paras[5:])
        web.append('<h2 id="figures">Figures</h2>');md.append('## Figures')
        for i,(f,name,key,cap) in enumerate(charts(data,s),1):
            asset(pdf,f,f'F{i:02d}',name,cap,key)
        web.append('<h2 id="tables">Tables</h2>');md.append('## Tables')
        for tag,title,key,rows,cap in spec:
            table(tab/(tag+'.csv'),rows)
            for start in range(0,len(rows),16):
                part=rows[start:start+16]
                code=tag if len(rows)<=16 else tag+f'_{start//16+1:02d}'
                ttl=title if code==tag else title+f'  ({start//16+1}/{math.ceil(len(rows)/16)})'
                put(tab/(code+'.tex'),table_tex(code,ttl,part,cap))
                structure.append(r'\clearpage\input{tables/'+code+'.tex}')
                f=table_image(part)
                asset(pdf,f,code,ttl,cap,key,True)
            web.append('<details><summary>'+tag+' &nbsp; '+esc(title)+' &nbsp; &middot; &nbsp; Accessible data</summary>'+tabhtml(rows)+'<a href="tables/'+tag+'.csv">CSV table</a></details>')
    put(root/'assets.json',assets);table(root/'captions.csv',assets)
    web.append('<h2>Underlying records</h2><ul>'+''.join(f'<li><a href="../01_RAW_DATA/v9/{k}.csv">{k}</a> &nbsp; {len(v)} rows</li>' for k,v in data.items())+'</ul></body></html>')
    put(root/'REPORT.html','\n'.join(web));put(root/'REPORT.md','\n\n'.join(md)+'\n')
    put(root/'manuscript.tex','\n'.join(structure+[r'\end{document}'])+'\n')
    put(root/'README.md','# Review bundle\n\nOpen REPORT.html with the directory tree intact. The PDF is produced without TeX. Edit a separate copy of manuscript.tex, using the figures and tables next to it. Compile twice with pdflatex -no-shell-escape manuscript.tex. Table source files use booktabs. NA means no estimate. T06 displays two decimal places, with exact rational values in product_times.csv. Input tables, captions and individual source links are in the HTML report. The older study in 21_FINAL_REPORTS is a replication appendix. Keep the original sealed tree unchanged.\n')
    put(y[20]/'V9_scope.json',dict(primary=s['primary'],mode=s['mode'],assets=len(assets),renderer=matplotlib.__version__,excel=openpyxl.__version__,external_review='PENDING',priority='UNVERIFIED',submission='HOLD'))
    print('V9 publication assets created:',len(assets),flush=True)
    return s['primary']
