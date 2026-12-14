"""Read-only presentation adapters; scientific inference remains in backend."""
import json, os
from contextlib import closing
import backend as b

def context():
    return {'version':'3.1.0-corrective','mode':'Demonstration workspace' if os.getenv('FRAUD_DEMO')=='1' else 'Local workspace',
            'policy':b.bindings()[0], 'risk_bands':json.loads((b.WP3/'risk_levels.json').read_text()),
            'features':len(b.OPERATIONAL_FEATURES()),'scope':'Local synthetic-benchmark research prototype'}

def history(search='',risk='',decision='',start='',end='',sort='timestamp',direction='desc',limit=25,offset=0):
    columns={'timestamp':'timestamp','transaction_id':'id','amount':"json_extract(result,'$.amount')",'risk_score':"json_extract(result,'$.risk_score')"}
    if sort not in columns or direction not in ['asc','desc']:raise ValueError('Unsupported sort')
    if decision not in ['', '0','1']:raise ValueError('Unsupported decision')
    for value in [start,end]:
        if value:
            if len(value)!=10 or str(b.pd.Timestamp(value).date())!=value:raise ValueError('Use ISO dates')
    clauses=['id LIKE ?'];args=['%'+search+'%']
    if risk:clauses.append("json_extract(result,'$.risk_level')=?");args.append(risk)
    if decision:clauses.append("json_extract(result,'$.predicted_class')=?");args.append(int(decision))
    if start:clauses.append('substr(timestamp,1,10)>=?');args.append(start)
    if end:clauses.append('substr(timestamp,1,10)<=?');args.append(end)
    where=' AND '.join(clauses);limit=min(100,max(1,limit));offset=max(0,offset)
    with closing(b.connection()) as c:
        total=c.execute('SELECT count(*) FROM transactions WHERE '+where,args).fetchone()[0]
        items=[json.loads(r[0]) for r in c.execute('SELECT result FROM transactions WHERE '+where+' ORDER BY '+columns[sort]+' '+direction+', id '+direction+' LIMIT ? OFFSET ?',args+[limit,offset])]
    return {'items':items,'total':total,'limit':limit,'offset':offset}

def analytics():
    with closing(b.connection()) as c:values=[json.loads(r[0]) for r in c.execute('SELECT result FROM transactions')]
    scores=[0]*10;amounts=[0]*5;edges=[25,100,500,1000]
    for r in values:
        scores[min(9,int(r['risk_score']//10))]+=1
        amounts[sum(r['amount']>=edge for edge in edges)]+=1
    return {'score_distribution':scores,'amount_distribution':amounts,
            'flagged_timeline':{date:sum(r['timestamp'][:10]==date and bool(r['predicted_class']) for r in values) for date in sorted({r['timestamp'][:10] for r in values})},
            'source':'All stored model predictions; no confirmed fraud labels'}

def research():
    tables={}
    for key,name in {'comparisons':'model_comparison.csv','ablations':'ablation_results.csv','innovation':'innovation_results.csv','importance':'shap_global_importance.csv','budgets':'alert_budget_results.csv'}.items():
        tables[key]=json.loads(b.pd.read_csv(b.WP3/name).to_json(orient='records'))
    return tables
