"""Publication graphics from validated records only."""
from base import *
from fractions import Fraction as F
from collections import Counter,defaultdict
import energy8, textwrap
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch
from PIL import Image
from math import ceil
BLUE='#17568B';GOLD='#B04A16';INK='#172E43';GRAY='#72869A';TEAL='#007364'
def figures(y,a,meta):
    path=y[9];assets=[];test=meta['mode']=='SMOKE'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8,'axes.titlesize':10,'legend.fontsize':8,'axes.labelsize':8,
      'svg.fonttype':'none','pdf.fonttype':42,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#8A9AAA',
      'axes.titleweight':'bold','axes.titlecolor':INK,'text.color':INK,'axes.labelcolor':INK,'axes.axisbelow':True})
    overview=PdfPages(y[20]/'FIGURE_REVIEW.pdf')
    def panel(h=3.55,m=1):
        fig,ax=plt.subplots(1,m,figsize=(7.02,h),layout='constrained')
        return fig,ax
    def save(fig,tag,title,desc,records,sources):
        scope='supplement' if tag in ('F06','F07') else 'main'
        main=path/scope;src=path/'source'
        fig.suptitle(tag+'    '+title+('    /    SMOKE TEST' if test else ''),color=INK,weight='bold',fontsize=11)
        fig.canvas.draw()
        for ext in ['pdf','svg','png']:
            fig.savefig(main/(tag+'.'+ext),dpi=600,facecolor='white')
        with Image.open(main/(tag+'.png')) as im:
            check(im.width>=ceil(178*600/25.4),'resolution check')
            if os.environ.get('OW8_TIFF')=='1':im.convert('RGB').save(main/(tag+'.tif'),compression='tiff_lzw',dpi=(600,600))
        overview.savefig(fig);plt.close(fig)
        table(src/(tag+'.csv'),records)
        put(src/(tag+'.md'),'# '+title+'\n\n'+desc+'\n\nSources: '+sources+'\n')
        assets.append(dict(id=tag,title=title,caption=desc,alt=title+'. '+desc,source=sources,
          panel_data='source/'+tag+'.csv',file=scope+'/'+tag+'.pdf',digest=sha(main/(tag+'.pdf')),visual_review='PENDING'))
    rows=a['energy']
    eligible=[z for z in rows if z['status']=='EXACT_ENUM']
    example=next((u for u in a['allcases'] if (u['n'],u['k'])==(4,6 if test else 7)),a['allcases'][0])
    B,D,_=energy8.data(example);n=example['n'];K=1<<example['k']
    fig,axes=panel(3.45,2);edges=[]
    for f,ax,col in zip(['G','U'],axes,[BLUE,GOLD]):
        sol=example[f+'_fit'];C=sorted(B+[D[i] for i in sol['ids']]);tt=energy8.codec_bytes(C,n)[3]
        sizes=[len(r) for r,s in tt]+[1];mx=max(sizes)
        def pos(j,l):return (sizes[j]-1)*0.5-l
        for j,(rr,_) in enumerate(tt):
            for l,rv in enumerate(rr):
                for h,z in enumerate(rv):
                    if z<0:continue
                    edges.append(dict(family=f,cut=j,origin=l,amplitude=2*h+1,dest=z))
                    ax.plot([j,j+1],[pos(j,l),pos(j+1,z)],color=GRAY,alpha=.56,lw=.65,zorder=1)
        for j,t in enumerate(sizes):
            ax.scatter([j]*t,[pos(j,l) for l in range(t)],s=31,edgecolor='white',linewidth=.45,c=col,zorder=2)
            ax.text(j,-mx*.53,str(t),ha='center',weight='bold' if t==mx else 'normal',color=col)
        ax.set(title=f+'    /    peak '+str(sol['score'][0]),xlim=(-.25,n+.25),ylim=(-mx*.66,mx*.55),xticks=range(n+1),yticks=[],xlabel='Cut position')
        ax.spines['left'].set_visible(False)
    save(fig,'F01',f'Active states at each cut, n = {n}, K = {K}',
       'Verified deterministic trellises for the selected codes. Edges are actual transitions. Parallel labels can coincide. Counts include endpoints for orientation only. Edge labels are in the panel data.',edges,'01_RAW_DATA/binary and selected indices')
    fig,axes=panel(3.6,2)
    for idx,ax in enumerate(axes):
        subset=[x for x in eligible if (x['cohort']=='extension')==bool(idx)]
        if test:subset=[x for x in eligible if (x['cohort']=='control')==bool(idx)]
        else:subset=[x for x in subset if x['cohort']!='control']
        for j,c in enumerate(subset):ax.plot([j,j],[c['W_U'],c['W_G']],color=GRAY,lw=1.4)
        for key,col,marker in [('W_G',BLUE,'o'),('W_U',GOLD,'x')]:
            ax.scatter(range(len(subset)),[x[key] for x in subset],marker=marker,color=col,facecolors='none' if marker=='o' else col,label=key.replace('_',' '),s=29)
        ax.set_xticks(range(len(subset)),[str(i+1) for i in range(len(subset))],rotation=90 if len(subset)>10 else 0)
        ax.set(title=('Replication' if idx==0 else 'Control' if test else 'Extension')+'   /   '+str(len(subset))+(' pair' if len(subset)==1 else ' pairs'),xlabel='Case order within cohort',ylabel='Minimum peak width')
        ax.set_ylim(bottom=0,top=max([x['W_G'] for x in subset]+[1])*1.24)
        ax.grid(axis='y',color='#d8e0e7',linewidth=.6);ax.legend(ncols=2,frameon=False,loc='upper left')
    save(fig,'F02','Whole-group and free selection','Each column is one exact pair in input order. Overlapping symbols indicate equality. Partial searches are excluded. T02 lists all cases including excluded rows.',rows,'01_RAW_DATA/energy.csv')
    fig,ax=panel();scatter=[u for u in a['joint'] if u['case']=='e8_5' and u['family']=='U'] or [u for u in a['joint'] if u['case']=='e4_6' and u['family']=='U']
    front=[q for q in scatter if q['frontier']]
    import math
    ax.scatter([x['S'] for x in scatter],[x['W'] for x in scatter],s=[12+26*math.log10(x['count']) for x in scatter],color=BLUE,alpha=.7,label='Attainable pair')
    ax.scatter([x['S'] for x in front],[x['W'] for x in front],s=95,facecolor='none',edgecolor=GOLD,lw=2,marker='s',label='Nondominated')
    ax.grid(color='#D6DEEA',lw=.45);ax.set(xlabel='Total number of active internal states',ylabel='Peak width');ax.legend(frameon=False,loc='lower right')
    label=scatter[0]['case'].replace('_',', k = ')[1:]
    save(fig,'F03','Attainable objectives in U, n = '+label,'Each point is an attainable objective pair. Marker area increases with the base-10 logarithm of multiplicity. Squares identify the Pareto frontier.',scatter,'01_RAW_DATA/joint.csv')
    fig,(ax,bx)=panel(3.5,2)
    bins=Counter((r['predicted'],r['upper'],r['status']) for r in a['thresholds'])
    frows=[dict(predicted=i,constructed=j,status=s,cases=count) for (i,j,s),count in bins.items()]
    maxx=max(x['predicted'] for x in frows)
    ax.plot([1,maxx],[1,maxx],'--',color=GRAY,lw=1,label='Identity')
    for s,color,marker in [('MATCHED_BOUND_AND_WITNESS',BLUE,'o'),('EXACT_ENUM',GOLD,'x')]:
        sub=[r for r in frows if r['status']==s]
        if sub:ax.scatter([r['predicted'] for r in sub],[r['constructed'] for r in sub],s=36,color=color,marker=marker,label='Bound + witness' if marker=='o' else 'Direct enumeration')
    ax.set(xlabel='Predicted first size',ylabel='Verified first size',title='Matched certificates');ax.legend(frameon=False,loc='lower right')
    for pos,key in enumerate(['EXACT_ENUM','MATCHED_BOUND_AND_WITNESS','DISAGREEMENT']):
        cnt=[sum(v for (n,_,s),v in bins.items() if s==key and (n>1)==bool(t)) for t in [0,1]]
        bars=bx.bar([t+.22*(pos-1) for t in range(2)],cnt,width=.2,color=[GOLD,BLUE,GRAY][pos],label=['Direct','Bound','Conflict'][pos])
        bx.bar_label(bars,fontsize=7,rotation=90,padding=2)
    bx.set_xticks([0,1],['First = 1','First > 1']);bx.set_ylim(0,max(2,bx.get_ylim()[1]*1.32))
    bx.set(ylabel='Number of cut sets',title='Coverage by prediction');bx.legend(frameon=False,fontsize=7,ncols=3,loc='upper center')
    save(fig,'F04','First feasible boundary size','Each plotted value is checked by exhaustive feasibility or by a matched external-weight lower bound and explicit witness. The latter uses the first-event lemma. Counts refer to cut sets, not independent samples.',frows,'01_RAW_DATA/thresholds.csv')
    fig,axes=plt.subplots(2,2,figsize=(7.02,4.9),layout='constrained')
    vals=[]
    for j,c in enumerate(eligible):
        for f in ('G','U'):
            times=[x for x in a['timings'] if x['n']==c['n'] and x['k']==c['k'] and x['family']==f and not x['warmup']]
            z=dict(case=c['case'],index=j+1,family=f,storage=c['G_bytes' if f=='G' else 'U_candidate_bytes'])
            peak=[r['process_peak_bytes'] for r in times if isinstance(r['process_peak_bytes'],int)]
            z['peak']=max(peak)/2**20 if peak else None
            for key in ('rank_ns','unrank_ns'):z[key]=energy8.median([r[key]/r['words'] for r in times])
            vals.append(z)
    for ax,key,label in zip(axes.flat,['storage','peak','rank_ns','unrank_ns'],['Table size (bytes)','Process high-water mark (MiB)','Rank (ns per word)','Unrank (ns per word)']):
        for f,color,mk in [('G',BLUE,'o'),('U',GOLD,'x')]:
            sub=[v for v in vals if v['family']==f and v[key]!=None]
            ax.scatter([v['index'] for v in sub],[v[key] for v in sub],s=19,marker=mk,color=color,label=f)
        ax.set(title=label,xlabel='Exact case index');ax.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True));ax.set_ylim(bottom=0);ax.grid(axis='y',lw=.45,alpha=.5)
    axes[0,0].legend(ncols=2,frameon=False)
    save(fig,'F05','Storage and paired codec measurements','Exact cases in T02 order, including control. Measured trials exclude warm-ups. Timings are per-case medians. Process high-water memory is cumulative and cannot be attributed to a single method.',vals,'14_PERFORMANCE/timings.csv and storage.csv')
    fig,(ax,bx)=panel(3.45,2)
    z=read(y[6]/'legacy_comparison.csv')
    counters=['wins','losses','ties','bct_only','f1_only','neither'];left=[0]*len(z)
    for t,col in zip(counters,[BLUE,GOLD,TEAL,'#9bc1da','#eeb475','#abafb6']):
        v=[int(q[t]) for q in z]
        if any(v):ax.barh(range(len(z)),v,left=left,color=col,label=t.replace('_',' '));left=[x+j for x,j in zip(left,v)]
    ax.set_yticks(range(len(z)),[r['comparison'].replace('timed','t')+' '+r['trial'] for r in z]);ax.invert_yaxis()
    ax.set(title='Fixed and timed comparisons',xlabel='Case count');ax.legend(loc='upper center',bbox_to_anchor=(.47,-.19),ncols=3,fontsize=7,frameon=False)
    zz=[q for q in read(y[11]/'legacy_sensitivity.csv') if q['scope']=='all']
    bx.barh(range(len(zz)),[float(F(q['S'])) for q in zz],color=TEAL)
    bx.set_yticks(range(len(zz)),[q['method'] for q in zz]);bx.axvline(2,color=GOLD,ls='--',lw=1.4)
    bx.set(title='Method sensitivity',xlabel='Median T3 / method time')
    save(fig,'F06','Reference benchmark sensitivity','Left panel counts matched comparisons and coverage outcomes by trial. The second panel shows median speed ratios against T3. The dashed line is the legacy threshold. Raw equal-budget ablations are in directory 10.',
         [dict(panel='coverage',group=q['comparison']+' '+q['trial'],metric=t,value=q[t]) for q in z for t in counters]+[dict(panel='speed',group=q['method'],metric='S',value=q['S']) for q in zz],'06_BASELINES/legacy_comparison.csv and 11_SENSITIVITY/legacy_sensitivity.csv')
    fig,ax=panel(1.95);ax.axis('off')
    stages=['Freeze inputs','Enumerate','Check bounds','Replay data','Render']
    for i,l in enumerate(stages):
        x=.02+.2*i
        ax.add_patch(FancyBboxPatch((x,.35),.156,.33,boxstyle='round,pad=.01',fc='#e9f2f5',ec=TEAL))
        ax.text(x+.078,.51,l,ha='center',va='center',fontsize=8)
        if i<4:ax.annotate('',xy=(x+.19,.51),xytext=(x+.165,.51),arrowprops=dict(arrowstyle='->',color=INK))
    save(fig,'F07','Experiment and audit workflow','Processing order. Validation must precede report generation. This diagram is a schematic.',[dict(order=i+1,stage=l) for i,l in enumerate(stages)],'run.py')
    overview.close()
    return assets

def portable_pdf(y,sections,figures,tables,note):
    """Standalone review copy for Windows machines without TeX."""
    from PIL import Image
    import textwrap
    num=0
    with PdfPages(y[17]/'review_copy.pdf') as pdf:
        def new(title):
            nonlocal num
            num+=1;fig=plt.figure(figsize=(8.27,11.69))
            fig.text(.07,.953,'OW-ESS    /    V8 replay      •      '+note,fontsize=9,color=TEAL,weight='bold')
            fig.text(.07,.903,title,fontsize=15,weight='bold',color=INK)
            fig.text(.07,.034,'Research draft   /   Verification and author review required',color=GRAY)
            fig.text(.91,.034,str(num),color=TEAL,weight='bold')
            return fig
        def commit(fig):pdf.savefig(fig,dpi=240);plt.close(fig)
        fig=new('Boundary selection and deterministic trellis width');z=.85
        for h,txt in sections:
            para=textwrap.wrap(txt,88)
            if z<.11+.018*len(para):commit(fig);fig=new('Methods, findings and limitations');z=.85
            fig.text(.07,z,h,fontsize=11,color=BLUE,weight='bold');z-=.025
            for l in para:fig.text(.07,z,l,fontsize=9.8);z-=.018
            z-=.021
        commit(fig)
        for i in range(0,len(figures),2):
            fig=new('Figures and interpretation')
            for f,top in zip(figures[i:i+2],[.865,.465]):
                im=Image.open(y[9]/f['file'].replace('.pdf','.png'));im.thumbnail((1800,1120))
                ax=fig.add_axes([.085,top-.292,.83,.288]);ax.imshow(im);ax.axis('off')
                fig.text(.085,top-.316,'\n'.join(textwrap.wrap(f['caption'],95)),va='top',fontsize=8.8,linespacing=1.3)
                im.close()
            commit(fig)
        for i,(title,description,data) in enumerate(tables,1):
            for start in range(0,len(data),30):
                fig=new(f'T0{i}    /    '+title)
                fig.text(.07,.863,'\n'.join(textwrap.wrap(description,95)),fontsize=9,va='top')
                rr=data[start:start+30]
                vals=[list(data[0])]+[['NA' if v is None else f'{v:.3f}' if isinstance(v,float) else str(v) for v in x.values()] for x in rr]
                weights=[max(map(len,c))+1.8 for c in zip(*vals)]
                ax=fig.add_axes([.07,.80-.022*len(vals),.86,.022*len(vals)]);ax.axis('off')
                tbl=ax.table(cellText=vals,colWidths=[q/sum(weights) for q in weights],cellLoc='right',bbox=[0,0,1,1])
                tbl.auto_set_font_size(False);tbl.set_fontsize(8 if i!=6 else 7.5)
                for (r,c),cell in tbl.get_celld().items():
                    cell.PAD=.04;cell.set_edgecolor('white');cell.set_facecolor(BLUE if r==0 else '#e9f3f5' if r%2 else '#f4f7fb')
                    if r==0:cell.set_text_props(color='white',weight='bold')
                    if c==0 or i==6:cell.set_text_props(ha='left')
                for _ in range(5):
                    fig.canvas.draw();ren=fig.canvas.get_renderer()
                    if all(cell.get_text().get_window_extent(ren).width<.94*cell.get_window_extent(ren).width for cell in tbl.get_celld().values()):break
                    tbl.set_fontsize(tbl[0,0].get_fontsize()-.4)
                commit(fig)
