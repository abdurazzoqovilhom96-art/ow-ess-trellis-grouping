"""Rendering-independent specifications for the V9 paper and replay."""
from fractions import Fraction as F
from decimal import Decimal,localcontext
from collections import Counter
from base import check
TITLE='Active width in ordered energy shells'
def number(x):
    if x is None:return None
    with localcontext() as c:
        c.prec=45
        q=F(x)
        return format(Decimal(q.numerator)/Decimal(q.denominator),'.2f')
def compare_rows(d):
    return [x for x in d['pooled'] if x['G_choices']>0]
def table_specs(d):
    cov=[dict(n=r['n'],Cohort=r['cohort'],Extensions=r['tested'],Observed=r['retained'],Formula=r['formula'],
              Grouped=r['grouped'],Flags=r['discrepancies']) for r in d['coverage']]
    dy=[dict(n=r['n'],k=r['k'],m=r['m'],K=r['K'],N2=r['N_observed'],Groups=r['G_codes'],G=r['W_G'],U=r['W_U'],Gap=r['delta']) for r in d['dyadic']]
    pool=[dict(n=r['n'],k=r['k'],a=r['sevens'],b=r['four_threes'],Gsize=r['G_choices'],Usize=r['U_choices'],
               G=r['W_G'],U=r['W_U'],Gap=r['delta'],Ref=r['chosen_G']) for r in compare_rows(d)]
    perm=[]
    for n in sorted(set(x['n'] for x in d['fixed_orders'])):
        for f in 'GU':
            rows=[x for x in d['fixed_orders'] if x['n']==n and x['family']==f]
            peak=rows[0]['peak'];v=[x['peak'] for x in rows]
            perm.append(dict(n=n,k=rows[0]['k'],Code=f,Orders=len(v),Natural=peak,Min=min(v),Max=max(v),
                   Better=sum(u<peak for u in v),Equal=v.count(peak),Worse=sum(u>peak for u in v)))
    prod=[dict(n=x['n'],K=x['K'],Rate=x['rate'],Mean=x['energy'],TV=x['TV_max'],G=x['W_G'],U=x['W_U'],
               SG=x['S_G'],SU=x['S_U'],BytesG=x['bytes_G'],BytesU=x['bytes_U']) for x in d['products']]
    times=[dict(n=x['n'],Operation=x['op'],Pairs=x['pairs'],G=number(x['G']),U=number(x['U']),
                Paired=number(x['diff']),Low=number(x['low']),High=number(x['high'])) for x in d['product_times']]
    return [
    ('T01','Coverage by graph order','coverage',cov,'Extensions are tested attachments to retained parents. Observed gives the number of masks with peak at most two. The Grouped column counts endpoint subsets. Flags count discrepancies, which can share a cause.'),
    ('T02','Power-of-two code sizes at T = 2','dyadic',dy,'K = 1 + n + m is two to the power k, with m positive. N2 counts width-two graphs. Groups gives the number of grouped codes. G and U give minimum peaks under the graph reduction. Gap is G minus U.'),
    ('T03','Peak width at matched composition','pooled',pool,'a counts boundary words containing 7. b counts those with four threes. Size columns count codes. Ref marks the stratum of the selected grouped witness. Only strata admitting G are paired. All strata appear in pooled.csv.'),
    ('T04','Order sensitivity of fixed witnesses','fixed_orders',perm,'Each row varies the reading order of a single selected code at T = 7. Better and worse refer to changes in peak width relative to natural order. The code is held fixed.'),
    ('T05','Fixed product and grouped witnesses','products',prod,'Rate is k/n. Mean is squared amplitude per symbol. TV is the largest coordinate total variation. G and U are peaks, SG and SU are internal state sums. Bytes are for the supplied dense format.'),
    ('T06','Paired costs per word in nanoseconds','product_times',times,'G and U are medians. Paired is the median within-trial difference G minus U. Low and High are descriptive paired bootstrap endpoints. Values are rounded to two decimal places. NA means no interval was computed.')]
def negative(d):
    rows=[]
    def add(scope,case,item,outcome):
        rows.append(dict(scope=scope,case=case,metric=item,outcome=str(outcome)))
    for r in d['T2_overlap']:
        if not r['agreement']:add('T2 overlap',f"n={r['n']} k={r['k']}",'inconsistent methods','investigate before interpretation')
    for r in d['dyadic']:
        if r['delta']<=0:add('dyadic',f"n={r['n']} k={r['k']}",'no positive gap',r['delta'])
    for r in d['pooled']:
        k=f"n={r['n']} a={r['sevens']} b={r['four_threes']}"
        if not r['G_choices']:add('T7',k,'no grouped code','unpaired')
        elif r['delta']<=0:add('T7',k,'no positive gap',r['delta'])
    for r in d['position_test']:
        k=f"n={r['n']} k={r['k']}"
        if r['status']!='EXACT_ENUM':add('replay',k,'limited comparison',r['status'])
        if r['same_pool'] is False:add('replay',k,'different pooled counts','witnesses')
        if r['same_positions'] is False:add('replay',k,'different position counts','witnesses')
    for r in d['products']:
        if F(r['TV_max'])>0:add('products',r['n'],'maximum positional TV',r['TV_max'])
        if r['bytes_G']<=r['bytes_U']:add('products',r['n'],'no byte saving',r['bytes_G']-r['bytes_U'])
    for r in d['product_times']:
        if F(r['diff'])<=0:add(r['op'],r['n'],'no positive median difference',r['diff'])
        if r['low'] is None:add(r['op'],r['n'],'bootstrap','unavailable')
        elif F(r['low'])<=0<=F(r['high']):add(r['op'],r['n'],'interval contains zero',f"{r['low']} to {r['high']}")
    return rows
def narrative(d,s,a):
    n,c,l,p=s['limits'];cov=d['coverage'];dy=d['dyadic'];pairs=compare_rows(d);prod=d['products']
    flag=s['graph_issues'];sm=s['mode']=='SMOKE';prior=d['prior_control']
    lead=('Software test only. No scientific decision is available.' if sm else
          f'The graph checks produced {flag} flagged comparisons. Suspend the affected conclusions and inspect the counterexample log.' if flag else
          'No discrepancies were found in the specified finite checks of the ordered-graph predictions.')
    if s['product_issues'] or s['position_issues'] or s['overlap_issues']:lead+=' A secondary check failed. Review the discrepancy list before interpreting comparisons.'
    pos=[r for r in d['position_test'] if r['status']=='EXACT_ENUM']
    orders=d['orders'];unf=sum(x['better'] for x in orders);worse=sum(x['worse'] for x in orders)
    repeat=sum(x['cohort']=='replay' for x in cov)
    refs=[x for x in prior if x['fits']]
    ext=a['report']['extension']
    return [
      ('Finite decision',lead+f" The search covered {len(d['coefficients'])} size cells. The T = 2 overlap has {s['overlap_issues']} differences across {len(d['T2_overlap'])} paired cells. Product flags = {s['product_issues']}. Position flags = {s['position_issues']}. The run has {repeat} previously studied lengths and {len(cov)-repeat} additional lengths in the extension search."),
      ('Question and measurement','At cost T = 2 the zero support and all singletons are mandatory. Pairs of non-unit positions form the selected edges. At every internal cut we count distinct nonempty suffix languages. W is their peak count and S their sum. G selects whole groups indexed by the last non-unit position and amplitude. U allows any size-m selection. Inclusion guarantees a nonnegative optimum gap whenever G exists.'),
      ('Coverage',f"At lengths 3 through {n}, the search tested {sum(x['tested'] for x in cov):,} attachments, retaining {len(d['graphs']):,} graphs in total. A separate traversal covered {sum(x['all_graphs'] or 0 for x in cov):,} graphs through n = {c}. Ordered quadruple constraints were compared through n = {l}. Of 64 four-vertex masks, {sum(r['allowed'] for r in d['patterns'])} met the peak bound."),
      ('Size and order',f"Among {len(dy)} positive-shell power-of-two cells, {sum(r['delta']>0 for r in dy)} had G above U and {sum(r['delta']==0 for r in dy)} tied. In {sum(x['better']+x['equal']+x['worse'] for x in orders):,} reading orders across {len(orders)} grouped graphs through n = {p}, {unf} orders improved on the natural peak and {worse} worsened it. Counts include each natural order."),
      ('Evidence boundary','For sizes beyond the full traversal, U uses vertex deletion, the width-one exclusion and the grouped upper bound. An empty coefficient is informative only under these arguments. Review the derivation in 04_PROOFS. Finite agreement cannot prove an infinite statement or priority. Discrepancies are retained in 12_COUNTEREXAMPLES.'),
      ('Composition control',f"At T = 7, {len(pairs)} of {len(d['pooled'])} composition strata admitted both families. Of these, {sum(x['delta']>0 for x in pairs)} had a strict gap and {sum(x['delta']==0 for x in pairs)} tied. The comparison includes every eligible stratum. The remaining {len(d['pooled'])-len(pairs)} had no grouped choice. Boundary witnesses are supplied for direct replay."),
      ('Position and prior work',f"Of {len(pos)} exact energy pairs, {sum(r['same_pool'] for r in pos)} selected pairs had the same pooled counts and {sum(r['same_positions'] for r in pos)} had identical coordinate counts. At (4,6), {len(refs)} of {len(prior)} grouped choices matched the transcribed labels of Gultekin (2020), Fig. 7.3. Of the matches, {sum(x['same_G'] for x in refs)} equaled the chosen G boundary. This is a prior-art control."),
      ('Fixed constructions',f"The product comparison used n = {', '.join(str(t['n']) for t in prod)}. The witnesses shared pooled counts at every tested length. Position counts differed at {sum(F(r['TV_max'])>0 for r in prod)} lengths. Dense-table bytes equal 12 + 4n + 32(1 + S), so their difference measures S in this format. These examples make no claim about minimum storage."),
      ('Timing and replay',f"Of {len(d['product_times'])} timing comparisons, {sum(F(x['diff'])>0 for x in d['product_times'])} had a positive median G minus U. Results describe this implementation and host. The V8 extension label denotes a replay with {ext['paired']} exact pairs and {ext['gap']} strict gaps. Capped searches are excluded. See the separate replay report for legacy measures."),
      ('Interpretation','The product family has vanishing rate as length increases. No channel, hardware, or competing implementation advantage follows. The proof notes and comparison sources need human review. International priority and external expert approval are unverified. Negative and incomplete outcomes remain in 13_NEGATIVE_RESULTS.')]
