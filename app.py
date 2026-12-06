"""RNAForge Studio | Streamlit entry point. Run: streamlit run app.py"""
from __future__ import annotations
import base64, collections, hashlib, html, io, json, os, subprocess, sys, tempfile, time, uuid, threading
from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from PIL import Image
from studio.data import Dataset,FAMILIES,FORMULAS,REPORTED,label,sample_tasks,prompt_pack,score_predictions,csv_bytes

ROOT=Path(__file__).resolve().parent
REFERENCE=ROOT/'studio_data/reference.zip'
INPUT=ROOT/'studio_data/scientific_inputs.zip'
PAGES=['Atlas','Generate','Inspect','Compare','Evaluate','Methods']
st.set_page_config(page_title='RNAForge Studio',page_icon='🧬',layout='wide',initial_sidebar_state='collapsed')
st.markdown('<style>'+ (ROOT/'studio/style.css').read_text()+'</style>',unsafe_allow_html=True)

def markup(s):st.markdown(s,unsafe_allow_html=True)
def esc(s):return html.escape(str(s))
def eyebrow(s):markup(f'<div class="rf-eyebrow">{esc(s)}</div>')
def section(title,description=None):
 st.header(title)
 if description:st.markdown(description)
def rule():markup('<hr class="rf-rule">')
def statline(items):markup('<div class="rf-statline">'+''.join(f'<div class="rf-stat"><div class="rf-value">{esc(v)}</div><label>{esc(k)}</label></div>' for k,v in items)+'</div>')
def go(page,**kwargs):
 if page in ('Inspect','Compare'):
  for k in list(st.session_state):
   if k.startswith(('inspect_family_','inspect_rep_','inspect_img_','inspect_question_','compare_select_')):del st.session_state[k]
 for k,v in kwargs.items():st.session_state[k]=v
 st.session_state.nav=page

def ds_key():return st.session_state.get('dataset_path',str(REFERENCE))
@st.cache_resource(show_spinner=False)
def generation_lock():return threading.Lock()
@st.cache_resource(show_spinner=False,max_entries=5)
def load_dataset(path):return Dataset(path)
@st.cache_data(show_spinner=False,max_entries=500)
def thumb(path,name):return load_dataset(path).thumbnail(name)
def thumbnail(ds,n):
 b=base64.b64encode(thumb(str(ds.source),n)).decode('ascii');markup(f'<div class="rf-cardimage"><img alt="{esc(label(ds.by_image[n][0]["family"]))}" src="data:image/jpeg;base64,{b}"></div>')
def image_view(ds,n,key,allow_download=True):
 # Fit preview never alters the underlying certified PNG; original bytes are downloadable.
 raw=ds.image(n);a=ds.image_assets[n]
 zoom=st.select_slider('Display width',options=['Fit','1200 px','2000 px','Original'],key='zoom_'+key,label_visibility='collapsed')
 if zoom=='Fit':st.image(raw,use_container_width=True)
 else:
  # A scrollable iframe-free HTML image with original raster and an explicit CSS width.
  w=a['width'] if zoom=='Original' else int(zoom.split()[0]);b=base64.b64encode(raw).decode('ascii')
  markup(f'<div style="overflow:auto;max-height:700px;background:white;border:1px solid #d9dfd5"><img alt="Scientific figure at selected scale" style="width:{w}px;max-width:none;display:block" src="data:image/png;base64,{b}"></div>')
 st.caption(f'{a["width"]:,} × {a["height"]:,} px · {n}')
 if allow_download:st.download_button('Original PNG',raw,file_name=n,mime='image/png',key='dl_'+key)

def choose_task(ds,n,key):
 ts=ds.by_image[n];ids=[t['task_id'] for t in ts];preferred=st.session_state.get('selected_task')
 idx=ids.index(preferred) if preferred in ids else 0
 # The widget key is image-specific so changing the figure cannot leave a stale selection.
 chosen=st.selectbox('Scientific question',ids,index=idx,format_func=lambda i:ds.by_id[i]['question'],key=key+'_'+n)
 return ds.by_id[chosen]

def reveal(ds,t,key):
 markup(f'<div class="rf-question">{esc(t["question"])}</div>')
 if st.toggle('Reveal answer and verification',key='reveal_'+key+'_'+t['task_id']):
  markup(f'<div class="rf-kicker">Reference answer</div><div class="rf-answer">{esc(t["answer"])}</div>')
  flags=ds.verify(t)
  if all(flags.values()):markup('<div class="rf-check">✓ Image hash, reference answer, pixel answer and certificate agree</div>')
  else:st.error('Stored certificate integrity check failed.')
  st.caption('This rechecks the exported record and original PNG hash; the pixel decoder ran at generation time. It is not a fresh decoder replay.')
  st.markdown('**Scientific rule** · '+FORMULAS.get(t['family'],'See the protocol documentation.'))
  st.caption(FAMILIES.get(t['family'],('','','',''))[3])
  from studio.replay import SUPPORTED
  if t['family'] in SUPPORTED and st.button('Replay original pixel decoder',key='replay_'+key+'_'+t['task_id']):
   try:
    from studio.replay import replay
    from studio.data import norm
    with st.spinner('Recovering evidence from the original PNG…'):
     observed=replay(ds.image(t['image']),t,ds.config)
    if norm(observed)==norm(t['answer']):st.success('Live pixel answer: '+observed+' · matches reference')
    else:st.error('Live pixel answer '+observed+' differs from the saved reference.')
   except Exception as e:st.error('Replay failed in this runtime: '+str(e))
  with st.expander('Recovered visual evidence and certificate'):
   st.json(ds.certificates[t['task_id']],expanded=False)
   st.download_button('Certificate JSON',json.dumps(ds.certificates[t['task_id']],indent=2),file_name=t['task_id']+'.json',mime='application/json',key='cert_'+key+'_'+t['task_id'])

# A generated run is session-local, never shared with other visitors. Reference is immutable.
if not REFERENCE.is_file():
 st.error('The reference archive is missing. Add studio_data/reference.zip to the repository (see STUDIO_SETUP.md).');st.stop()
if 'nav' not in st.session_state:st.session_state.nav='Atlas'
if not Path(ds_key()).exists():st.session_state.dataset_path=str(REFERENCE)
ds=load_dataset(ds_key());s=ds.summary
markup('<div class="rf-mast"><div class="rf-wordmark">rna<span>forge.</span></div><div class="rf-submark">Scientific visual reasoning &nbsp; / &nbsp; Research studio</div></div>')
nav=st.radio('Workspace',PAGES,horizontal=True,key='nav',label_visibility='collapsed')
if str(ds.source)!=str(REFERENCE):
 a,b=st.columns([4,1]);a.caption('Active dataset: your generated run · '+str(s['accepted_images'])+' accepted images')
 b.button('Reference dataset',on_click=go,args=('Atlas',),kwargs={'dataset_path':str(REFERENCE),'selected_image':None,'selected_task':None},key='ref_reset')

if nav=='Atlas':
 left,right=st.columns([1.03,.97],gap='large')
 with left:
  eyebrow('Scientific visual task factory')
  markup('<div class="rf-hero">Read the molecule.<br><em>Reason from the evidence.</em></div>')
  markup('<p class="rf-lede">An atlas of scientific RNA figures, generated from structured biological evidence and accompanied by executable questions and bounded visual verification.</p>')
  a,b=st.columns(2);a.button('Explore scientific classes',on_click=go,args=('Inspect',),type='primary',use_container_width=True);b.button('Create a benchmark',on_click=go,args=('Generate',),use_container_width=True)
 with right:
  hero=[f for f in ('3d_projection','scoped_large_rRNA','cloverleaf','conservation','scoped_secondary_structure') if f in ds.families]
  hero=(hero+ds.families)[:3];hero=list(dict.fromkeys(hero))
  if hero:
   primary=ds.representative(hero[0]);thumbnail(ds,primary)
   markup(f'<div class="rf-caption">FIG 01 / {esc(label(hero[0]))} · original generated V4 figure</div>')
   if len(hero)>1:
    cc=st.columns(len(hero)-1)
    for i,f in enumerate(hero[1:]):
     with cc[i]:thumbnail(ds,ds.representative(f));markup(f'<div class="rf-caption">{esc(label(f))}</div>')
 statline([('Accepted figures',f'{s["accepted_images"]:,}'),('Verified QA',f'{s["verified_tasks"]:,}'),('Scientific classes',len(ds.families)),('Corruption checks',f'{s["tests_passed"]:,}/{s["tests_total"]:,}')])
 eyebrow('01 / The visual universe');section('Scientific atlas','Explore the actual rendered molecules, their question families and verification limits. Click a class to open its original full-resolution figures.')
 tags=['All']+list(dict.fromkeys(FAMILIES[f][1] for f in ds.families if f in FAMILIES));tag=st.radio('Scientific domain',tags,horizontal=True,key='atlas_tag')
 fs=[f for f in ds.families if tag=='All' or FAMILIES.get(f,('','Other'))[1]==tag]
 for offset in range(0,len(fs),3):
  cols=st.columns(3,gap='medium')
  for col,f in zip(cols,fs[offset:offset+3]):
   with col:
    n=ds.representative(f);thumbnail(ds,n);meta=FAMILIES[f];markup(f'<div class="rf-kicker">{esc(meta[1])} / {len(ds.by_family[f])} FIGURES</div><div class="rf-title">{esc(meta[0])}</div><div class="rf-caption">{esc(meta[2])}</div>')
    st.button('Inspect class →',key='atlas_'+f,on_click=go,args=('Inspect',),kwargs={'selected_family':f,'selected_image':n,'selected_task':None},use_container_width=True)
 rule();st.caption('All atlas images are generated scientific figures from the active dataset. The thumbnails are for browsing; inspect or download the original PNG for reasoning.')

elif nav=='Inspect':
 eyebrow('02 / Scientific task inspector');section('Evidence before answers','Choose a class and figure. Test yourself on a question, then reveal its reference answer, recovered evidence and verification certificate.')
 if not ds.families:st.warning('No accepted figures in this run. Return to the reference dataset.');st.stop()
 f0=st.session_state.get('selected_family');f0=f0 if f0 in ds.families else ds.families[0]
 ctrl1,ctrl2,ctrl3=st.columns([1.2,1,1.4]);f=ctrl1.selectbox('Scientific class',ds.families,index=ds.families.index(f0),format_func=label,key='inspect_family_'+str(f0))
 reps=['All']+sorted(set(ds.by_image[n][0].get('representation','native') for n in ds.by_family[f]));rep=ctrl2.selectbox('Representation',reps,key='inspect_rep_'+f)
 imgs=[n for n in ds.by_family[f] if rep=='All' or ds.by_image[n][0].get('representation','native')==rep]
 n0=st.session_state.get('selected_image');idx=imgs.index(n0) if n0 in imgs else imgs.index(ds.representative(f)) if ds.representative(f) in imgs else 0
 n=ctrl3.selectbox('Figure',imgs,index=idx,format_func=lambda n:ds.by_image[n][0]['world']+' · '+str(ds.image_assets[n]['width'])+'px · '+str(imgs.index(n)+1),key='inspect_img_'+f+rep+str(n0))
 left,right=st.columns([1.65,1],gap='large')
 with left:
  markup(f'<div class="rf-kicker">Original scientific figure / {esc(label(f))}</div>');image_view(ds,n,'inspect_'+n)
 with right:
  markup(f'<div class="rf-kicker">{len(ds.by_image[n])} certified questions · {esc(ds.by_image[n][0]["split"])}</div>')
  t=choose_task(ds,n,'inspect_question');reveal(ds,t,'inspect')
  with st.expander('Figure metadata'):
   st.json(ds.image_assets[n],expanded=False);st.caption('The split is provisional; homology screening and expert review are pending.')
  related=[g for g in ds.matches if t['task_id'] in g['tasks']]
  if related:st.button('Compare equivalent representations',on_click=go,args=('Compare',),kwargs={'compare_task':t['task_id']})

elif nav=='Generate':
 eyebrow('03 / Generation studio');section('Build a new scientific set','Choose a supported protocol and a bounded candidate budget. The original V4 engine will render images, generate QA, recover visual evidence and reject unsupported candidates.')
 form_col,explain=st.columns([1.12,1],gap='large')
 with form_col:
  modes=['mixed']+list(FAMILIES)
  with st.form('generation_config'):
   mode=st.selectbox('Scientific protocol',modes,index=modes.index('cloverleaf'),format_func=lambda x:'Mixed V4 benchmark' if x=='mixed' else label(x))
   budget=st.slider('Maximum exported candidate figures',min_value=4,max_value=120,value=12,step=4)
   count=st.slider('Biological members / source sample limit',1,20,4)
   scopes=st.slider('Distinct named-stem selections per world (scoped modes)',1,6,1)
   rep=st.radio('Scoped representation', ['Direct','Structured','Both'],horizontal=True,index=2)
   high=st.selectbox('Scoped high resolution', [1600,1800,2200],index=1)
   low=st.multiselect('Additional scoped resolutions', [400,800,1200],default=[])
   angle=st.multiselect('3D camera azimuths', [20,35,50,75,100,125],default=[20])
   limit=st.number_input('Max QA per accepted image (0 = all)',min_value=0,max_value=50,value=0)
   seed=st.number_input('Split seed (does not resample cached biology)',min_value=0,max_value=2147483647,value=42)
   submitted=st.form_submit_button('Generate and verify',type='primary',use_container_width=True)
  st.caption('Native scientific protocols keep their own calibrated resolutions. Representation and resolution controls apply to scoped modes; unused options are ignored. Fixed-source families may generate fewer figures than the budget. The native stage can render more than the exported cap. The full 600-candidate production run remains in Colab.')
 with explain:
  eyebrow('From source to certified task')
  for no,title,desc in [('01','Construct biological world','Select authentic cached sequences, alignments, coordinates and predictions.'),('02','Render scientific evidence','Use original V4 scientific drawing and annotation protocols.'),('03','Generate questions','Calculate reference answers using molecular graph and numerical operations.'),('04','Decode the saved PNG','Recover the bounded visual evidence and independently evaluate the answer.'),('05','Accept or reject','Check certificate integrity and selected corruptions; export the result.')]:
   markup(f'<div style="border-top:1px solid #d9dfd5;padding:.85rem 0"><div class="rf-kicker">{no} / {esc(title)}</div><div class="rf-caption">{esc(desc)}</div></div>')
  st.caption('This uses the exact cached scientific inputs. It is not an unrestricted live scientific database or an LLM-based generator.')
 if submitted:
  if not INPUT.is_file():st.error('Missing studio_data/scientific_inputs.zip.');st.stop()
  reps={'Direct':['direct'],'Structured':['structured'],'Both':['direct','structured']}[rep]
  config=dict(target_images=int(budget),world_limit=int(count),scopes_per_world=int(scopes),high_resolution=int(high),large_resolution=4200,lower_resolutions=low,representations=reps,clovers=int(count),dotplots=int(count),alignment_variants=min(int(count),6),pdb_limit=min(int(count),8),angles=angle or [20],large_members=min(int(count),5),topology_arcs=int(count),max_questions_per_image=int(limit),seed=int(seed))
  # Mixed keeps a bounded native workload; the remainder is filled with scoped examples if possible.
  if mode=='mixed':config.update(clovers=min(int(count),4),dotplots=min(int(count),4),alignment_variants=1,pdb_limit=1,angles=[20],large_members=1,topology_arcs=min(int(count),4))
  job=Path(tempfile.mkdtemp(prefix='rnaforge_studio_'));out=job/'run';archive=job/'benchmark.zip';cfg=job/'config.json';cfg.write_text(json.dumps(config,indent=2));log=job/'generation.log'
  cmd=[sys.executable,str(ROOT/'studio/worker.py'),'--input',str(INPUT),'--out',str(out),'--config',str(cfg),'--mode',mode,'--archive',str(archive)]
  env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MPLBACKEND='Agg',PYTHONUNBUFFERED='1')
  # VTK offscreen backend is auto-selected by VTK; Mesa libraries are in packages.txt.
  proc=None;timedout=False;lock=generation_lock()
  if not lock.acquire(blocking=False):st.warning('Another scientific generation job is active on this server. Please retry after it completes.');st.stop()
  try:
   with st.status('Running real V4 generation and verification…',expanded=True) as status:
    live=st.empty();start=time.monotonic()
    with log.open('w') as handle:
     proc=subprocess.Popen(cmd,cwd=str(ROOT),env=env,stdout=handle,stderr=subprocess.STDOUT)
     while proc.poll() is None:
      if time.monotonic()-start>600:proc.kill();proc.wait();timedout=True;break
      live.code('\n'.join(log.read_text(errors='replace').splitlines()[-12:]) or 'Initializing scientific modules…',language='text');time.sleep(.8)
    live.code('\n'.join(log.read_text(errors='replace').splitlines()[-18:]),language='text')
    if timedout or proc.returncode!=0 or not archive.is_file():
     status.update(label='Generation did not complete',state='error');st.error('Job exceeded the 10-minute limit.' if timedout else 'The scientific engine returned an error. Download the log to diagnose the environment.');st.download_button('Generation log',log.read_bytes(),file_name='generation.log');st.stop()
    status.update(label='Generation and export completed',state='complete',expanded=False)
   st.session_state.last_job={'archive':str(archive),'out':str(out),'log':str(log),'mode':mode}
  finally:
   if proc is not None and proc.poll() is None:proc.kill();proc.wait()
   lock.release()
 last=st.session_state.get('last_job')
 if last and Path(last['archive']).is_file():
  fresh=load_dataset(last['out']);q=fresh.summary;rule();eyebrow('Latest generation / '+last['mode']);section('Your generated benchmark')
  statline([('Candidates',q['candidate_images']),('Accepted',q['accepted_images']),('Verified QA',q['verified_tasks']),('Rejected',q['rejected_images'])]);st.caption(f'Corruption checks: {q["tests_passed"]}/{q["tests_total"]}. Underfilled budgets and rejected images are preserved in the report.')
  if fresh.tasks:
   st.button('Open generated dataset in Atlas',type='primary',on_click=go,args=('Atlas',),kwargs={'dataset_path':last['out'],'selected_family':None,'selected_image':None,'selected_task':None})
   cols=st.columns(min(3,len(fresh.families)))
   for col,f in zip(cols,fresh.families):
    with col:thumbnail(fresh,fresh.representative(f));st.caption(label(f))
  else:st.warning('No QA was certified; inspect the rejection report. This is not a successful scientific acceptance.')
  a,b,c=st.columns(3);a.download_button('Benchmark ZIP',Path(last['archive']).read_bytes(),file_name='rnaforge_generated.zip',mime='application/zip');b.download_button('Generation log',Path(last['log']).read_bytes(),file_name='generation.log',key='successlog');c.download_button('Rejection report',json.dumps(fresh.rejections,indent=2),file_name='rejections.json')

elif nav=='Compare':
 eyebrow('04 / Controlled representation lab');section('One question. Two representations.','Inspect matched direct and structured figures at the same resolution. These pairs share a biological world, operation and verified answer.')
 pairs=ds.matched_pairs()
 if not pairs:st.info('This dataset has no certified equal-resolution direct/structured pairs. Generate a scoped benchmark with Both representations, or return to the reference atlas.');st.stop()
 fams=list(dict.fromkeys(p[1]['family'] for p in pairs));c1,c2,c3=st.columns([1,1,1.4]);preferred_task=ds.by_id.get(st.session_state.get('compare_task'),{});default_f=preferred_task.get('family');f=c1.selectbox('Scientific class',fams,index=fams.index(default_f) if default_f in fams else 0,format_func=label,key='compare_select_family')
 pp=[p for p in pairs if p[1]['family']==f];sizes=sorted(set(p[1]['resolution'] for p in pp),reverse=True);size=c2.selectbox('Equal resolution (px)',sizes,index=sizes.index(preferred_task.get('resolution')) if preferred_task.get('resolution') in sizes else 0,key='compare_select_size_'+f)
 pp=[p for p in pp if p[1]['resolution']==size];prefer=st.session_state.get('compare_task');idx=next((i for i,p in enumerate(pp) if prefer in (p[1]['task_id'],p[2]['task_id'])),0)
 j=c3.selectbox('Matched question',range(len(pp)),index=idx,format_func=lambda i:f'{pp[i][1]["world"]} · {pp[i][1]["operation"]} · {i+1}',key='compare_select_'+f+str(size));g,d,t=pp[j]
 markup(f'<div class="rf-question">{esc(d["question"])}</div>')
 a,b=st.columns(2,gap='medium')
 with a:eyebrow('A / Direct molecular diagram');image_view(ds,d['image'],'compare_d_'+d['task_id'])
 with b:eyebrow('B / Structured scientific figure');image_view(ds,t['image'],'compare_s_'+t['task_id'])
 if st.toggle('Reveal shared verified answer',key='compare_answer_'+d['task_id']):markup(f'<div class="rf-answer">{esc(d["answer"])}</div>');st.caption('Both certified tasks have the same reference and recovered visual answers.')
 rule();section('Resolution sensitivity','Only variants that passed the implemented verification appear below. A missing cell means no certified task at that representation and size.')
 variants=[ds.by_id[i] for i in g['tasks']];matrix=[]
 for r in ['direct','structured']:
  for z in sorted(set(g['resolutions'])):
   v=next((x for x in variants if x['representation']==r and x['resolution']==z),None);matrix.append({'Representation':r,'Resolution':z,'Certified task':'Yes' if v else 'No','Task ID':v['task_id'] if v else '—'})
 st.dataframe(pd.DataFrame(matrix),hide_index=True,use_container_width=True)
 opts=[x for x in variants if x['task_id']!=d['task_id'] and x['representation']==d['representation']]
 if opts:
  v=st.selectbox('Inspect another certified direct resolution',range(len(opts)),format_func=lambda i:str(opts[i]['resolution'])+' px');image_view(ds,opts[v]['image'],'resolution_'+opts[v]['task_id'])

elif nav=='Evaluate':
 eyebrow('05 / Model evaluation');section('Measure reasoning, not just accuracy.','Export answer-free image/question sets, import item-level model predictions, and compare actual performance by class and operation.')
 markup('<div class="rf-panel">Preliminary aggregate results below are team-reported observations. Model versions, sample sizes, raw responses and matched conditions are not yet documented; no invented class-level results are shown.</div>')
 fig=go.Figure();fig.add_bar(name='Without Python',x=[m[0] for m in REPORTED],y=[m[1] for m in REPORTED],marker_color='#93a6a1',text=[str(m[1])+'%' for m in REPORTED],textposition='outside');fig.add_bar(name='With Python',x=[m[0] for m in REPORTED],y=[m[2] for m in REPORTED],marker_color='#146c62',text=[str(m[2])+'%' for m in REPORTED],textposition='outside');fig.update_layout(barmode='group',height=345,paper_bgcolor='#f7f7f2',plot_bgcolor='#f7f7f2',font=dict(color='#18332f'),yaxis=dict(range=[0,110],ticksuffix='%',gridcolor='#d9dfd5'),legend=dict(orientation='h',y=1.12),margin=dict(l=20,r=20,b=35,t=45));st.plotly_chart(fig,use_container_width=True)
 st.dataframe(pd.DataFrame([{'Model':m,'Without tools':f'{a}%','With tools':f'{b}%','Change (pp)':b-a,'Evidence':'Team-reported'} for m,a,b in REPORTED]),hide_index=True,use_container_width=True)
 if ds.audit.get('question_only_lookup_accuracy') is not None:st.caption(f'Measured non-VLM question-only lookup baseline: {ds.audit["question_only_lookup_accuracy"]:.2%} on {ds.audit["question_only_lookup_total"]:,} provisional holdout tasks. Not comparable to the pilot scores without matched conditions.')
 rule();section('Export and score a controlled evaluation')
 a,b=st.columns(2);split=a.selectbox('Evaluation split',['all','holdout','development']);count=b.slider('Number of distinct figures',5,100,20,5)
 sample=sample_tasks(ds,count,split);ids=[t['task_id'] for t in sample]
 st.caption(f'{len(sample)} selected image/question pairs, balanced round-robin across available classes, with direct representations preferred. The ZIP contains no answers.')
 if sample:
  if st.button('Prepare answer-free prompt ZIP'):
   st.session_state.prompt_pack=(str(ds.source),split,count,prompt_pack(ds,sample))
  pack=st.session_state.get('prompt_pack')
  if pack and tuple(pack[:3])==(str(ds.source),split,count):st.download_button('Download evaluation prompts + images',pack[3],file_name='rnaforge_model_inputs.zip',mime='application/zip')
  st.download_button('Prediction CSV template',csv_bytes([dict(task_id=i,prediction='') for i in ids],['task_id','prediction']),file_name='predictions_template.csv',mime='text/csv')
 section('Import predictions','Upload CSV files containing `task_id,prediction`. Use only the image and question when testing models. Short-answer matching normalizes numeric fractions, pair tuples and case; verbose prose is not semantically graded.')
 scope=st.radio('Scoring denominator',['Selected export (missing = wrong)','Submitted IDs only'],horizontal=True)
 uploads=st.file_uploader('Prediction CSV files — name each file by model and tool condition',type=['csv'],accept_multiple_files=True)
 scored=[]
 for i,file in enumerate(uploads):
  try:
   rows=score_predictions(ds,file.getvalue(),ids if scope.startswith('Selected') else None);scored.append((file.name,rows))
  except Exception as e:st.error(file.name+': '+str(e))
 if scored:
  sums=[];long=[]
  for m,rows in scored:
   sums.append(dict(Run=m,Correct=sum(r['correct'] for r in rows),Total=len(rows),Missing=sum(r['missing'] for r in rows),Accuracy=sum(r['correct'] for r in rows)/len(rows)));long.extend(dict(r,run=m) for r in rows)
  st.dataframe(pd.DataFrame(sums).style.format({'Accuracy':'{:.1%}'}),hide_index=True,use_container_width=True)
  if len(scored)>1 and len({frozenset(r['task_id'] for r in rr) for _,rr in scored})>1:st.warning('Uploaded runs have different task IDs. Do not treat the aggregate comparison as a controlled head-to-head experiment.')
  frame=pd.DataFrame(long);frame['scientific_class']=frame['family'].map(label)
  detail=frame.groupby(['run','scientific_class'],as_index=False).agg(total=('correct','size'),correct=('correct','sum'),missing=('missing','sum'));detail['accuracy']=detail.correct/detail.total
  section('Measured class performance');st.dataframe(detail.style.format({'accuracy':'{:.1%}'}),hide_index=True,use_container_width=True)
  with st.expander('Measured operation performance'):op=frame.groupby(['run','operation'],as_index=False).agg(total=('correct','size'),correct=('correct','sum'));op['accuracy']=op.correct/op.total;st.dataframe(op.style.format({'accuracy':'{:.1%}'}),hide_index=True,use_container_width=True)
  wrong=frame[~frame.correct];section('Inspect failures','These are actual mismatches or missing answers, not inferred causes. Attribution requires examining the response and evidence.')
  if wrong.empty:st.success('No mismatches in these uploaded predictions.')
  else:
   ix=st.selectbox('Failed task',wrong.index.tolist(),format_func=lambda i:f'{wrong.loc[i,"run"]} · {wrong.loc[i,"scientific_class"]} · {wrong.loc[i,"task_id"][:10]}');r=wrong.loc[ix];st.write(r['question']);st.write('**Prediction:**',r['prediction'] or 'Missing');st.write('**Expected:**',r['expected']);st.button('Open original figure and certificate',on_click=go,args=('Inspect',),kwargs={'selected_family':r['family'],'selected_image':r['image'],'selected_task':r['task_id']});st.dataframe(wrong[['run','scientific_class','operation','expected','prediction','missing']],hide_index=True,use_container_width=True)
  st.download_button('Download scored item-level results',frame.to_csv(index=False).encode(),file_name='scored_predictions.csv',mime='text/csv')

elif nav=='Methods':
 eyebrow('06 / Research methods');section('How RNAForge establishes an answer','A scientific task is admitted only when the source-derived reference and the bounded visual decoder agree under the implemented protocol.')
 statline([('Candidates',s['candidate_images']),('Accepted',s['accepted_images']),('Rejected',s['rejected_images']),('Matched groups',s['matched_groups'])])
 a,b=st.columns([1,1],gap='large')
 with a:
  section('Two independent answer paths')
  st.graphviz_chart('''digraph { graph [bgcolor="transparent",rankdir=TB]; node [shape=box,style="rounded,filled",fillcolor="#EDEFE9",color="#A8B8AA",fontname="Helvetica",fontcolor="#18332f"]; edge [color="#81968A"]; World [label="Biological world"]; Render [label="Scientific rendering"]; Reference [label="Reference solver"]; PNG [label="Saved PNG"]; Decode [label="Visual decoder + solver"]; Agree [label="Compare evidence + answers",fillcolor="#DCECE2"]; Accept [label="Accepted task + certificate"]; Reject [label="Rejected candidate"]; World -> Render -> PNG -> Decode -> Agree; World -> Reference -> Agree; Agree -> Accept [label=" pass"]; Agree -> Reject [label=" fail"]; }''')
  st.caption('The decoder may share public geometry and legend conventions with rendering. Its scientific evidence is recovered from the PNG, not from the source graph.')
 with b:
  section('Scientific sources')
  st.markdown('[Rfam](https://rfam.org/) · sequence alignments and consensus projections\n\n[ViennaRNA](https://www.tbi.univie.ac.at/RNA/) · cached fold and probability predictions\n\n[RCSB PDB](https://www.rcsb.org/) · deposited coordinate models\n\n[RNA 3D Hub / FR3D](https://rna.bgsu.edu/rna3dhub/) · interaction classifications\n\n[DrTutorial](https://github.com/ViennaRNA/DrTutorial) · mapped experimental reactivity convention')
  st.caption('The app uses cached inputs. R2DT and R-chie inspired the visual conventions; they are not the native rendering engines of this release.')
 rule();section('Verification by scientific class')
 for f in ds.families:
  with st.expander(label(f)+' · '+str(ds.counts[f])+' QA'):
   st.write(FAMILIES[f][2]);st.markdown('**Scientific rule:** '+FORMULAS[f]);st.caption(FAMILIES[f][3]);st.button('Inspect a worked example',key='method_'+f,on_click=go,args=('Inspect',),kwargs={'selected_family':f,'selected_image':ds.representative(f),'selected_task':None})
 rule();section('Actual verification records')
 tests=pd.DataFrame(ds.tests)
 if not tests.empty:
  tests['passed_flag']=[bool(t.get('passed',t.get('pass',False))) for t in ds.tests];st.dataframe(tests.groupby('test',as_index=False).agg(checks=('passed_flag','size'),passed=('passed_flag','sum')),hide_index=True,use_container_width=True)
 st.caption('Corruptions are selected protocol checks, not proof against every possible shortcut. Counts may include checks for candidates that were subsequently rejected.')
 with st.expander('Rejection records'):st.dataframe(pd.DataFrame(ds.rejections),hide_index=True,use_container_width=True)
 with st.expander('Production configuration and audit'):st.json(ds.config);st.json({k:v for k,v in ds.audit.items() if k!='majority_strata'},expanded=False)
 section('Limitations and reproducibility');st.markdown('V4 certifies question-relevant evidence, not complete RNA graph reconstruction or arbitrary 3D molecular knowledge. Expert review, homology screening and redistribution clearance are pending. Figures include related resolution/representation variants. The reference Colab run matched the 443 accepted local image hashes and QA/experiment exports. Live generation in a new runtime can differ with fonts or graphics libraries.')
 st.download_button('Verification protocols', (ROOT/'PROTOCOLS.md').read_bytes(),file_name='PROTOCOLS.md',mime='text/markdown')
 if ds.zipped:st.download_button('Complete active benchmark ZIP',ds.source.read_bytes(),file_name='RNAForge_V4_reference.zip',mime='application/zip')
markup('<div class="rf-foot"><span>RNAForge Studio · Scientific visual reasoning</span><span>Scientific evidence, not decorative dashboards.</span></div>')
