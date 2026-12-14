"""Assignment A01 companion entry point using the same real backend."""
import streamlit as st
import backend as b
st.set_page_config(page_title='Fraud Intelligence',layout='wide')
st.markdown('<style>.block-container{padding-top:2.4rem;max-width:1500px}h1{letter-spacing:-1px}div[data-testid="stMetric"]{background:#162131;border:1px solid #29384c;border-radius:10px;padding:18px}section[data-testid="stSidebar"]{border-right:1px solid #29384c}</style>',unsafe_allow_html=True)
st.title('Fraud Intelligence')
st.caption('COMPANION WORKSPACE · Genuine local inference · Synthetic benchmark · Decisions support review')
page=st.sidebar.radio('Workspace',['Dashboard','Fraud Detection','Risk Analysis','Model Performance'])
if page=='Dashboard':
 s=b.summary();cols=st.columns(4)
 for col,label,value in zip(cols,['Analyzed transactions','Flagged for review','Low-risk transactions','Analyzed amount'],[s['total'],s['flagged'],s['risk_distribution']['Low'],f"{s['amount']:,.2f}"]):col.metric(label,value)
 st.caption(s['source'])
 if not s['total']:st.info('No transactions yet. Open Fraud Detection to analyze a synthetic sample.')
 else:
  st.subheader('Risk distribution');st.bar_chart(s['risk_distribution']);st.subheader('Recent predictions');st.dataframe(b.rows(limit=20))
elif page=='Fraud Detection':
 st.caption('Dataset-derived demo inputs. Actual local inference; no seeded history.')
 samples=b.pd.read_csv(b.ROOT/'data/samples/sample_transactions.csv',dtype={'cc_num':str,'zip':str})
 raw=st.text_area('Raw transaction JSON',samples.iloc[0].to_json(),height=400)
 if st.button('Analyze'):
  try:st.json(b.analyze(b.json.loads(raw)))
  except Exception as e:st.error(str(e))
 file=st.file_uploader('Raw CSV (maximum 200 rows)',type=['csv'])
 if file and st.button('Analyze CSV'):
  try:
   result=b.process_batch(b.parse_csv(file.getvalue()))
   for row in result['results']:
    if 'result' in row:st.json(row['result'])
    else:st.error(row['error'])
  except (ValueError,TypeError) as e:st.error(str(e))
elif page=='Risk Analysis':
 st.dataframe(b.rows());identifier=st.text_input('Stored transaction ID')
 if st.button('Explain'):
  try:st.json(b.explanation(identifier))
  except Exception as e:st.error(str(e))
else:
 st.caption('WP3.1 frozen historical evaluation; synthetic Sparkov benchmark')
 st.dataframe(b.pd.read_csv(b.WP3/'evaluation_metrics.csv'))
 st.image(str(b.ROOT/'frontend/figures/historical_test_pr.png'))
