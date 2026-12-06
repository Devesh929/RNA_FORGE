"""Additional standalone scientific view protocols."""
import itertools, math, io, collections as C
from pathlib import Path
import numpy as np, cv2
from PIL import Image,ImageDraw
import native_pilot as P
from Bio.PDB import MMCIFParser

PAL={'unpaired':(35,39,43),'missing':(173,180,185),'same':(16,155,86),'two':(20,106,180),'one':(52,190,215),'invalid':(233,83,37),'ambiguous':(171,87,165)}
# Grid and curves are scientifically encoded on a single figure. No answer table.
def aln_legend(im):
 d=ImageDraw.Draw(im);w,h=im.size
 for k,(name,c) in enumerate(PAL.items()):
  x=55+(k%4)*(w-100)//4;y=int(.925*h)+(k//4)*int(.032*h)
  d.rectangle((x,y-9,x+20,y+11),fill=c);d.text((x+27,y),{'unpaired':'Unpaired column','missing':'Missing / gap','same':'Same compatible pair','two':'Two-sided compatible','one':'One-sided compatible','invalid':'Incompatible pair','ambiguous':'Ambiguous / invalid ref'}[name],font=P.font(max(15,w*.009),True),fill=P.INK,anchor='lm')
 d.text((55,.985*h),'Classes relative to row 1; compatible = AU, UA, GC, CG, GU, UG. Missing = gap or unavailable.',font=P.font(max(14,w*.0095)),fill=P.INK,anchor='lm')
def render_alignment(seqrows,pairs,classes,title):
 nr,n=classes.shape;step=25;w=n*step+180;ay=int(n*step*.40)+150;rowh=25;h=max(ay+nr*rowh+260,math.ceil((ay+48+nr*rowh+10)/.88));x=110+np.arange(n)*step;im=Image.new('RGB',(w,h),P.WHITE);d=ImageDraw.Draw(im)
 d.text((42,20),title,font=P.font(w*.018,True),fill=P.INK)
 for i,j in pairs:
  rad=(x[j]-x[i])/2;cx=(x[i]+x[j])/2;hh=rad*.7;t=np.linspace(0,np.pi,max(80,int(rad*3)));d.line([(float(cx-rad*np.cos(u)),float(ay-hh*np.sin(u))) for u in t],fill=P.ARC,width=3)
 for i,xx in enumerate(x):
  d.rectangle((xx-2,ay+5,xx+2,ay+11),fill=P.GRID)
  if i%5==0 or i==n-1:d.text((xx,ay+25),str(i+1),font=P.font(13,True),fill=P.INK,anchor='mm')
 y0=ay+48
 for r in range(nr):
  y=y0+r*rowh;d.text((83,y),str(r+1),font=P.font(15,True),fill=P.INK,anchor='rm')
  for i,xx in enumerate(x):
   d.rectangle((xx-11,y-11,xx+11,y+11),fill=PAL[classes[r,i]])
 # Visible row axis ticks encode cell grid location, not answers.
 for r in range(nr):
  y=y0+r*rowh;d.rectangle((52,y-2,58,y+2),fill=P.GRID)
 aln_legend(im);return im

def decode_alignment(im):
 if not P.legend_match(im,aln_legend):raise ValueError('alignment legend mismatch')
 a=np.asarray(im);ticks=P.S.mask(a,P.GRID,0);ys,xs=np.where(ticks);ay=int(ys.min())-5
 def centers(row):
  v=np.flatnonzero(row);p=np.split(v,np.flatnonzero(np.diff(v)>1)+1);return np.array([round(t.mean()) for t in p if len(t)])
 x=centers(ticks[ay+8]);y=centers(ticks[:,55]);assert len(x)>20 and len(y)>3 and np.ptp(np.diff(x))==np.ptp(np.diff(y))==0
 # Validate visible numbered row/column labels under the declared rendering protocol.
 ref=Image.new('RGB',im.size,P.WHITE);d=ImageDraw.Draw(ref)
 for i,xx in enumerate(x):
  if i%5==0 or i==len(x)-1:d.text((xx,ay+25),str(i+1),font=P.font(13,True),fill=P.INK,anchor='mm')
 for r,yy in enumerate(y):d.text((83,yy),str(r+1),font=P.font(15,True),fill=P.INK,anchor='rm')
 b=np.asarray(ref)
 for ar,br in [(a[ay+15:ay+36],b[ay+15:ay+36]),(a[y[0]-10:y[-1]+11,62:90],b[y[0]-10:y[-1]+11,62:90])]:
  if not np.array_equal(P.S.mask(ar,P.INK,0),P.S.mask(br,P.INK,0)):raise ValueError('axis label mismatch')
 raw=P.S.mask(a,P.ARC,0);m=cv2.dilate(raw,np.ones((3,3),np.uint8));ends=[i for i,xx in enumerate(x) if np.count_nonzero(m[ay-5:ay+1,xx-2:xx+3])>=3];pairs=[]
 for i,j in itertools.combinations(ends,2):
  rad=(x[j]-x[i])/2;cx=(x[j]+x[i])/2;t=np.linspace(.025,np.pi-.025,max(40,int(rad)));xx=np.rint(cx-rad*np.cos(t)).astype(int);yy=np.rint(ay-rad*.7*np.sin(t)).astype(int)
  if np.mean(m[yy,xx]>0)>.985:pairs.append((i,j))
 if set(ends)!={i for p in pairs for i in p}:raise ValueError('unmatched arc endpoint')
 # Reproject recovered edges to an independent mask and reject unexplained ink.
 r=Image.new('RGB',im.size,P.WHITE);dr=ImageDraw.Draw(r)
 for i,j in pairs:
  rad=(x[j]-x[i])/2;cx=(x[i]+x[j])/2;t=np.linspace(0,np.pi,max(80,int(rad*3)));dr.line([(float(cx-rad*np.cos(u)),float(ay-rad*.7*np.sin(u))) for u in t],fill=P.ARC,width=3)
 rm=P.S.mask(np.asarray(r),P.ARC,0)
 if np.count_nonzero(raw & ~cv2.dilate(rm,np.ones((3,3),np.uint8)))>5 or np.count_nonzero(rm & ~m)>5:raise ValueError('unexplained arc ink')
 grid=[]
 for yy in y:
  row=[]
  for xx in x:
   c=tuple(a[yy,xx]);names=[k for k,v in PAL.items() if v==c]
   if len(names)!=1 or not np.all(a[yy-8:yy+9,xx-8:xx+9]==c):raise ValueError('unreadable alignment cell')
   row.append(names[0])
  grid.append(row)
 return pairs,np.array(grid),x,y

def alignment_tasks(z,out):
 for accession in ('RF00167','RF00162'):
  a=P.aln(z,accession);pairs=P.wuss(a.column_annotations['secondary_structure']);n=a.get_alignment_length();rows=np.array([list(str(r.seq).upper().replace('T','U')) for r in a]);
  # Compact representative row subsets, each a different source alignment sample.
  for variant in range(globals().get("ALIGNMENT_VARIANTS",2)):
   ix=np.linspace(variant,len(rows)-1,16,dtype=int);arr=rows[ix];ref=arr[0];classes=np.full(arr.shape,'unpaired',dtype='<U10');
   def classify(r,i,j):
    u=r[i]+r[j];t=ref[i]+ref[j]
    if any(b not in 'ACGU' for b in u):return 'missing' if any(b in '.-' for b in u) else 'ambiguous'
    if u not in P.ALLOWED:return 'invalid'
    if t not in P.ALLOWED:return 'ambiguous'
    return ('same','one','two')[sum(x!=y for x,y in zip(u,t))]
   for k,r in enumerate(arr):
    for i,j in pairs:classes[k,i]=classes[k,j]=classify(r,i,j)
   world=f'{accession}_rows{variant}';path=out/(world+'_alignment_arcs.png');im=P.store(render_alignment(arr,pairs,classes,accession+' | consensus arcs and comparative alignment'),path,'comparative_arcs',world)
   try:
    pp,g,x,y=decode_alignment(im);assert pp==pairs and np.array_equal(g,classes)
   except Exception as e:P.REJ.append(dict(image=path.name,reason=str(e) or type(e).__name__));continue
   # Choose several genuinely nonconstant pairs, require both cells per pair to agree.
   candidates=sorted(pairs,key=lambda p:len(set(classes[:,p[0]])),reverse=True)[:5]
   for i,j in candidates:
    for k,label in [('two','two-sided compatible substitutions'),('invalid','incompatible pairs')]:
     r=sum(classify(row,i,j)==k for row in arr);v=int(np.count_nonzero((g[:,i]==k)&(g[:,j]==k)))
     if 0<r<len(arr):P.record(path,'comparative_arcs',world,f'Among the displayed alignment rows, how many have {label} at the consensus pair linking columns {i+1} and {j+1}?',r,v,{'arc':[i+1,j+1],'row_classes':g[:,i].tolist()},'alignment_class_count')
   P.record(path,'comparative_arcs',world,'How many consensus base-pair arcs are shown?',len(pairs),len(pp),{'pairs':pp},'arc_count')
   i,j=candidates[0];aa=np.array(im);yy=y[1];xx=x[i];aa[yy-11:yy+12,xx-11:xx+12]=PAL['invalid' if g[1,i]!='invalid' else 'same'];P.test('change alignment cell',path,P.check_fail(lambda:np.array_equal(decode_alignment(Image.fromarray(aa))[1],classes)))
   aa=np.array(im);aa[int(.9*im.height):]=255;P.test('erase alignment legend',path,P.check_fail(lambda:decode_alignment(Image.fromarray(aa))))

# Deposited coordinates, scientific ribbon/tube rendering, and explicitly projected markers.
MARKERS={'A':(222,28,72),'B':(18,118,219),'C':(133,32,179),'D':(5,150,105)}
def projection_legend(im):
 d=ImageDraw.Draw(im);w,h=im.size
 for k,(label,c) in enumerate(MARKERS.items()):
  x=int((.07+.17*k)*w);y=int(.932*h);r=12;d.ellipse((x-r,y-r,x+r,y+r),fill=c);d.text((x+25,y),label,font=P.font(w*.019,True),anchor='lm',fill=P.INK)
 d.text((.055*w,.958*h),"Markers denote projected C4' positions; distances refer to the image plane only.",font=P.font(w*.017,True),fill=P.INK)
 d.text((.055*w,.98*h),'Molecular shading and backbone colors are illustrative. Not a depth or atomic-contact map.',font=P.font(w*.014),fill=P.INK,anchor='lm')
def mark(im,points):
 d=ImageDraw.Draw(im);r=18
 for k,pt in points.items():
  x,y=map(round,pt);c=MARKERS[k];d.ellipse((x-r-4,y-r-4,x+r+4,y+r+4),fill=P.WHITE);d.ellipse((x-r,y-r,x+r,y+r),fill=c);d.text((x,y),k,font=P.font(19,True),fill=P.WHITE,anchor='mm')
def decode_markers(im):
 if not P.legend_match(im,projection_legend):raise ValueError('projection legend missing')
 a=np.asarray(im);roi=a[:int(.9*im.height)];out={}
 for k,c in MARKERS.items():
  m=P.S.mask(roi,c,0);_,lab,stats,cent=cv2.connectedComponentsWithStats(m,8);choices=[]
  for j,(x,y,w,h,area) in enumerate(stats[1:],1):
   if w!=37 or h!=37 or area<650:continue
   xx=x+18;yy=y+18;tmp=Image.new('RGB',(45,45),P.WHITE);mark(tmp,{k:(22,22)});patch=np.asarray(tmp);act=roi[yy-22:yy+23,xx-22:xx+23];circ=(np.indices((45,45))[0]-22)**2+(np.indices((45,45))[1]-22)**2<=18**2
   if act.shape==patch.shape and np.array_equal(act[circ],patch[circ]):choices.append((xx,yy))
  if len(choices)!=1:raise ValueError('ambiguous projected marker '+k)
  out[k]=np.array(choices[0])
 return out

def render_3d(cif,chain,nums,orientation):
 import vtk
 from vtk.util.numpy_support import vtk_to_numpy
 from scipy.interpolate import CubicSpline
 from scipy.spatial import ConvexHull
 model=next(MMCIFParser(QUIET=True).get_structure('rna',io.StringIO(cif.decode())).get_models());rs=[model[chain][(' ',n,' ')] for n in nums];coords=np.array([r["C4'"].coord for r in rs]);ren=vtk.vtkRenderer();ren.SetBackground(1,1,1);rw=vtk.vtkRenderWindow();rw.SetOffScreenRendering(1);rw.SetSize(1400,1300);rw.SetMultiSamples(8);rw.AddRenderer(ren)
 def actor(poly,c):
  mp=vtk.vtkPolyDataMapper();mp.SetInputData(poly);ac=vtk.vtkActor();ac.SetMapper(mp);ac.GetProperty().SetColor(*c);ac.GetProperty().SetSpecular(.25);ac.GetProperty().SetSpecularPower(22);ren.AddActor(ac)
 def tube(points,r,c):
  pts=vtk.vtkPoints();line=vtk.vtkPolyLine();line.GetPointIds().SetNumberOfIds(len(points))
  for i,p in enumerate(points):pts.InsertNextPoint(*map(float,p));line.GetPointIds().SetId(i,i)
  cells=vtk.vtkCellArray();cells.InsertNextCell(line);pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetLines(cells);t=vtk.vtkTubeFilter();t.SetInputData(pd);t.SetRadius(r);t.SetNumberOfSides(14);t.CappingOn();t.Update();actor(t.GetOutput(),c)
 from matplotlib import colormaps
 cs=CubicSpline(np.arange(len(coords)),coords,axis=0)
 for i in range(len(rs)-1):
  if np.linalg.norm(coords[i+1]-coords[i])<12:tube(cs(np.linspace(i,i+1,12)),.54,colormaps['turbo'](i/(len(rs)-1))[:3])
 for i,r in enumerate(rs):
  c=colormaps['turbo'](i/(len(rs)-1))[:3];at=np.array([r[a].coord for a in ('N1','C2','N3','C4','C5','C6','N7','C8','N9') if a in r]);
  if len(at)<5:continue
  center=at.mean(0);tube([coords[i],r["C1'"].coord,center],.22,c);_,_,vh=np.linalg.svd(at-center);uv=(at-center)@vh[:2].T;vert=center+uv[ConvexHull(uv).vertices]@vh[:2];ps=vtk.vtkPoints();pg=vtk.vtkPolygon();pg.GetPointIds().SetNumberOfIds(len(vert))
  for j,p in enumerate(vert):ps.InsertNextPoint(*map(float,p));pg.GetPointIds().SetId(j,j)
  cells=vtk.vtkCellArray();cells.InsertNextCell(pg);pd=vtk.vtkPolyData();pd.SetPoints(ps);pd.SetPolys(cells);ex=vtk.vtkLinearExtrusionFilter();ex.SetInputData(pd);ex.SetExtrusionTypeToVectorExtrusion();ex.SetVector(*map(float,vh[2]));ex.SetScaleFactor(.18);ex.CappingOn();ex.Update();actor(ex.GetOutput(),c)
 center=coords.mean(0);_,_,vh=np.linalg.svd(coords-center);cam=ren.GetActiveCamera();cam.SetFocalPoint(*center);cam.SetPosition(*(center+vh[2]*150));cam.SetViewUp(*vh[0]);cam.ParallelProjectionOn();ren.ResetCamera();cam.Azimuth(orientation);cam.Elevation(12);cam.OrthogonalizeViewUp();ren.ResetCameraClippingRange();cam.Zoom(1.10);rw.Render();flt=vtk.vtkWindowToImageFilter();flt.SetInput(rw);flt.Update();a=vtk_to_numpy(flt.GetOutput().GetPointData().GetScalars()).reshape(1300,1400,3)[::-1].copy();
 # Independent orthographic projection formula from deposited coordinates and camera pose.
 f=np.array(cam.GetFocalPoint());direction=np.array(cam.GetDirectionOfProjection());up=np.array(cam.GetViewUp());right=np.cross(direction,up);right/=np.linalg.norm(right);up=np.cross(right,direction);scale=1300/(2*cam.GetParallelScale());proj=np.column_stack((700+(coords-f)@right*scale,650-(coords-f)@up*scale));
 for i,p in enumerate(coords):
  ren.SetWorldPoint(*map(float,p),1);ren.WorldToDisplay();v=ren.GetDisplayPoint();assert np.linalg.norm(proj[i]-[v[0],1300-v[1]])<1.5
 rw.Finalize();return Image.fromarray(a),proj

def molecular_tasks(z,out):
 for pid in list(dict.fromkeys(['3SKI','6P2H']+[n.split('/')[-1].split('_')[0] for n in z.namelist() if n.startswith('sources/') and n.endswith('_residue_mapping.json') and 'sources/'+n.split('/')[-1].split('_')[0]+'.cif' in z.namelist()]))[:globals().get('PDB_LIMIT',2)]:
  mapping=P.load(z,'sources/'+pid+'_residue_mapping.json');cif=P.read(z,'sources/'+pid+'.cif')
  import hashlib
  try:
   assert hashlib.sha256(cif).hexdigest()==mapping['source_sha256']
   model=next(MMCIFParser(QUIET=True).get_structure('rna',io.StringIO(cif.decode())).get_models());rs=[model[mapping['auth_chain']][(' ',n,' ')] for n in mapping['auth_residue_numbers']];assert ''.join(r.resname for r in rs)==mapping['local_sequence']
  except Exception as e:
   P.REJ.append(dict(world=pid,reason='PDB residue-map verification failed: '+str(e)));continue
  for angle in globals().get("ANGLES",(20,75)):
   try:
    mol,proj=render_3d(cif,mapping['auth_chain'],mapping['auth_residue_numbers'],angle);im=Image.new('RGB',(1400,1550),P.WHITE);im.paste(mol,(0,70));proj=proj+[0,70];a=np.array(im);candidates=[i for i,(x,y) in enumerate(proj) if 90<x<1310 and 150<y<1320 and np.any(np.min(a[round(y)-3:round(y)+4,round(x)-3:round(x)+4],axis=2)<180)]
    # Greedy farthest point sampling over positions with molecular ink in the projection.
    chosen=[min(candidates,key=lambda i:proj[i,0])]
    while len(chosen)<4:chosen.append(max((i for i in candidates if i not in chosen),key=lambda i:min(np.linalg.norm(proj[i]-proj[j]) for j in chosen)))
    assert min(np.linalg.norm(proj[i]-proj[j]) for i,j in itertools.combinations(chosen,2))>100
    rng=np.random.default_rng(sum(ord(c) for c in pid)+angle);chosen=list(np.array(chosen)[rng.permutation(len(chosen))]);coords={k:proj[i] for k,i in zip(MARKERS,chosen)};mark(im,coords);d=ImageDraw.Draw(im);d.text((35,15),pid+' | RNA molecular cartoon',font=P.font(32,True),fill=P.INK);d.text((35,50),'Deposited coordinates · orthographic view',font=P.font(20),fill=P.INK);projection_legend(im);world=pid+f'_az{angle}';path=out/(world+'_projection.png');im=P.store(im,path,'3d_projection',pid);obs=decode_markers(im);assert all(np.linalg.norm(obs[k]-coords[k])<1 for k in coords)
    for axis,which in [(0,'rightmost'),(1,'lowest')]:
     rank=sorted(coords,key=lambda k:coords[k][axis]);vrank=sorted(obs,key=lambda k:obs[k][axis]);
     if coords[rank[-1]][axis]-coords[rank[-2]][axis]>5:P.record(path,'3d_projection',pid,f'Which marked projected position is {which} in the image, A, B, C or D?',rank[-1],vrank[-1],{k:v.tolist() for k,v in obs.items()},'projected_order')
    for base in coords:
     opts=[k for k in coords if k!=base];dist=lambda k:np.linalg.norm(coords[k]-coords[base]);vd=lambda k:sum((obs[k]-obs[base])**2);rank=sorted(opts,key=dist)
     if dist(rank[1])-dist(rank[0])>5:P.record(path,'3d_projection',pid,f'Which of the other three marked positions is closest to {base} in the image plane?',rank[0],min(opts,key=vd),{k:v.tolist() for k,v in obs.items()},'projected_distance')
    a=np.array(im);x,y=obs['A'];a[y-22:y+23,x-22:x+23]=255;P.test('remove projected marker',path,P.check_fail(lambda:decode_markers(Image.fromarray(a))));a=np.array(im);a[int(.9*im.height):]=255;P.test('erase projected legend',path,P.check_fail(lambda:decode_markers(Image.fromarray(a))))
   except Exception as e:P.REJ.append(dict(world=pid,angle=angle,reason=str(e) or type(e).__name__))

# Direct contact arcs, explicit chain strips and interaction-class legends.
# The nodes are the ordered *displayed* residues, not necessarily every biological residue.
CONTACT_COLORS=[(18,133,84),(175,42,117),(22,107,192),(203,95,15)]
CHAIN_COLORS=[(70,91,190),(228,161,35)]
def contact_legend(im,codes,chain_names):
 d=ImageDraw.Draw(im);w,h=im.size
 for k,code in enumerate(codes):
  x=int(.055*w+k*.22*w);y=int(.925*h);d.line((x,y,x+35,y),fill=CONTACT_COLORS[k],width=5);d.text((x+45,y),code,font=P.font(max(14,w*.013),True),fill=P.INK,anchor='lm')
 for k,c in enumerate(chain_names):
  x=int(.055*w+k*.22*w);y=int(.954*h);d.rectangle((x,y-8,x+27,y+8),fill=CHAIN_COLORS[k]);d.text((x+38,y),'Chain '+c,font=P.font(max(14,w*.011),True),fill=P.INK,anchor='lm')
 d.text((.055*w,.982*h),'FR3D: c/t = cis/trans; W = Watson-Crick, H = Hoogsteen, S = sugar edge. Only shown contacts are scored.',font=P.font(max(12,w*.0095)),fill=P.INK,anchor='lm')
def render_contact(nodes,edges,codes,chain_names,title):
 n=len(nodes);step=32;w=max(1250,(n-1)*step+180);y=int((n-1)*step*.37)+140;h=math.ceil((y+95)/.89)+30;x=90+np.arange(n)*step;im=Image.new('RGB',(w,h),P.WHITE);d=ImageDraw.Draw(im);d.text((35,20),title,font=P.font(w*.019,True),fill=P.INK);d.text((35,55),'Ordered displayed contact endpoints (omitted residues are not drawn)',font=P.font(w*.011),fill=P.INK)
 for i,j,k in edges:
  rad=(x[j]-x[i])/2;cx=(x[i]+x[j])/2;t=np.linspace(0,np.pi,max(70,int(rad*3)));d.line([(float(cx-rad*np.cos(v)),float(y-rad*.64*np.sin(v))) for v in t],fill=CONTACT_COLORS[codes.index(k)],width=4)
 for i,(chain,base,num) in enumerate(nodes):
  xx=x[i];d.rectangle((xx-2,y+5,xx+2,y+10),fill=P.GRID);d.rectangle((xx-13,y+14,xx+13,y+21),fill=CHAIN_COLORS[chain_names.index(chain)]);d.text((xx,y+35),base,font=P.font(19,True),fill=P.INK,anchor='mm');d.text((xx,y+56),str(num),font=P.font(12),fill=P.INK,anchor='mm')
 contact_legend(im,codes,chain_names);return im

def decode_contacts(im,codes,chain_names):
 if not P.legend_match(im,lambda x:contact_legend(x,codes,chain_names)):raise ValueError('contact legend mismatch')
 a=np.asarray(im);ticks=P.S.mask(a,P.GRID,0);ys,xs=np.where(ticks);y=int(ys.min())-5;ids=np.flatnonzero(ticks[y+7]);x=np.array([round(t.mean()) for t in np.split(ids,np.flatnonzero(np.diff(ids)>1)+1) if len(t)]);assert len(x)>1 and np.ptp(np.diff(x))==0
 chains=[]
 for xx in x:
  c=tuple(a[y+17,xx]);assert c in CHAIN_COLORS;chains.append(chain_names[CHAIN_COLORS.index(c)])
 edges=[]
 # Independently fit each color's visible curves; reject unmatched arcs and unexplained ink.
 for k,code in enumerate(codes):
  raw=P.S.mask(a[:int(.9*im.height)],CONTACT_COLORS[k],0);m=cv2.dilate(raw,np.ones((3,3),np.uint8));ends=[i for i,xx in enumerate(x) if np.count_nonzero(m[y-5:y+1,xx-2:xx+3])>=3];p=[]
  for i,j in itertools.combinations(ends,2):
   rad=(x[j]-x[i])/2;cx=(x[i]+x[j])/2;t=np.linspace(.025,np.pi-.025,max(40,int(rad)));xx=np.rint(cx-rad*np.cos(t)).astype(int);yy=np.rint(y-rad*.64*np.sin(t)).astype(int)
   if np.mean(m[yy,xx]>0)>.985:p.append((i,j))
  if set(ends)!={v for ij in p for v in ij}:raise ValueError('unmatched endpoint in '+code)
  r=Image.new('RGB',(im.width,raw.shape[0]),P.WHITE);d=ImageDraw.Draw(r)
  for i,j in p:
   rad=(x[j]-x[i])/2;cx=(x[i]+x[j])/2;t=np.linspace(0,np.pi,max(70,int(rad*3)));d.line([(float(cx-rad*np.cos(v)),float(y-rad*.64*np.sin(v))) for v in t],fill=CONTACT_COLORS[k],width=4)
  rm=P.S.mask(np.asarray(r),CONTACT_COLORS[k],0);unexplained=np.count_nonzero(raw & ~cv2.dilate(rm,np.ones((3,3),np.uint8)))+np.count_nonzero(rm & ~m)
  if unexplained>5:raise ValueError('unexplained contact ink '+code)
  edges.extend((i,j,code) for i,j in p)
 return sorted(edges),chains

def contact_tasks(z,out):
 import csv,re
 for pid,chains,multi in [('2GDI',['X','Y'],True),('3TZR',['A','B'],True),('2GDI',['X'],False),('6P2H',['A'],False),('1Y26',['X'],False),('2GIS',['A'],False)]:
  try:
   data=list(csv.reader(io.StringIO(P.read(z,'sources/'+pid+'_fr3d.csv').decode())));raw=[]
   for a,kind,b in data:
    aa=a.split('|');bb=b.split('|')
    if len(aa)<5 or len(bb)<5 or aa[1]!='1' or bb[1]!='1' or aa[2] not in chains or bb[2] not in chains or aa[3] not in ('A','C','G','U') or bb[3] not in ('A','C','G','U') or not re.fullmatch('[ct][WHS]{2}',kind):continue
    if not aa[4].lstrip('-').isdigit() or not bb[4].lstrip('-').isdigit() or len(aa)>5 or len(bb)>5:continue
    a=(aa[2],aa[3],int(aa[4]));b=(bb[2],bb[3],int(bb[4]));
    if a==b:continue
    if (a[0],a[2])>(b[0],b[2]):a,b=b,a;kind=kind[0]+kind[2]+kind[1]
    if multi and kind!='cWW':continue
    raw.append((a,b,kind))
   raw=sorted(set(raw));counts=C.Counter(k for a,b,k in raw);codes=['cWW'] if multi else [next(k for k,v in counts.most_common() if k!='cWW' and v>=2)];raw=[(a,b,k) for a,b,k in raw if k in codes];assert raw
   # If multiple labels coincide on one edge, exclude that edge from this visual subset.
   dup=C.Counter((a,b) for a,b,k in raw);raw=[(a,b,k) for a,b,k in raw if dup[(a,b)]==1];nodes=sorted({x for a,b,k in raw for x in (a,b)},key=lambda x:(x[0],x[2]));assert len({(a,c) for a,b,c in nodes})==len(nodes);edges=sorted((nodes.index(a),nodes.index(b),k) for a,b,k in raw);family='multichain_contacts' if multi else 'interaction_arcs';path=out/(pid+'_'+family+'.png');im=P.store(render_contact(nodes,edges,codes,chains,pid+' | '+('interchain cWW contact arcs' if multi else 'FR3D interaction-class arcs')),path,family,pid);obs,cc=decode_contacts(im,codes,chains);assert obs==edges and cc==[x[0] for x in nodes]
   if multi:
    r=sum(a[0]!=b[0] for a,b,k in raw);v=sum(cc[i]!=cc[j] for i,j,k in obs);P.record(path,family,pid,'How many displayed contact arcs connect two different RNA chains?',r,v,{'edges':obs,'chains':cc},'interchain_count')
    for ch in chains:
     r=sum(a[0]==b[0]==ch for a,b,k in raw);v=sum(cc[i]==cc[j]==ch for i,j,k in obs);P.record(path,family,pid,f'How many displayed contact arcs lie entirely within chain {ch}?',r,v,{'edges':obs,'chains':cc},'intrachain_count')
   else:
    for k in codes:
     r=sum(kind==k for a,b,kind in raw);v=sum(kind==k for i,j,kind in obs);P.record(path,family,pid,f'How many displayed contacts belong to interaction class {k}?',r,v,{'edges':obs},'interaction_class_count')
    r=len({a for x,y,k in raw for a in (x,y)});v=len({a for x,y,k in obs for a in (x,y)});P.record(path,family,pid,'How many distinct displayed residues participate in the shown interaction class?',r,v,{'edges':obs},'contact_residue_count')
    r=sum(v>1 for v in C.Counter(a for x,y,k in raw for a in (x,y)).values());v=sum(v>1 for v in C.Counter(a for x,y,k in obs for a in (x,y)).values());P.record(path,family,pid,'How many displayed residues participate in more than one shown contact?',r,v,{'edges':obs},'shared_contact_residue_count')
   aa=np.array(im);aa[int(.9*im.height):]=255;P.test('erase interaction legend',path,P.check_fail(lambda:decode_contacts(Image.fromarray(aa),codes,chains)))
  except Exception as e:P.REJ.append(dict(world=pid,family='contacts',reason=str(e) or type(e).__name__))

# Alternative predicted folds in the same sequence, each represented by its own full arc diagram.
def alternative_tasks(z,out):
 if 'sources/alternative_worlds.json' not in z.namelist():return
 models=P.load(z,'sources/alternative_worlds.json')
 for row in models:
  name=row['id'];a,b=row['mfe'],row['alternative'];seq=a['sequence'];assert seq==b['sequence'];p,q=[sorted((i-1,j-1) for i,j in r['pairs']) for r in (a,b)];assert p==P.S.dbpairs(a['dot_bracket']) and q==P.S.dbpairs(b['dot_bracket']) and p!=q
  im1=P.render_arcs(seq,p,'A | minimum-free-energy prediction');im2=P.render_arcs(seq,q,'B | alternative predicted fold');assert im1.size==im2.size;w,h=im1.size;im=Image.new('RGB',(w,2*h),P.WHITE);im.paste(im1,(0,0));im.paste(im2,(0,h));path=out/(name+'_alternative_folds.png');im=P.store(im,path,'alternative_folds',name)
  try:
   aa=im.crop((0,0,w,h));bb=im.crop((0,h,w,2*h));
   for part,title in [(aa,'A | minimum-free-energy prediction'),(bb,'B | alternative predicted fold')]:
    tmp=Image.new('RGB',part.size,P.WHITE);ImageDraw.Draw(tmp).text((40,20),title,font=P.font(w*.021,True),fill=P.INK);assert np.array_equal(np.asarray(part)[:max(70,round(w*.055)),:w],np.asarray(tmp)[:max(70,round(w*.055)),:w]),'fold title mismatch'
   xx=P.decode_arcs(aa);yy=P.decode_arcs(bb);assert xx==p and yy==q
  except Exception as e:P.REJ.append(dict(image=path.name,reason=str(e) or type(e).__name__));continue
  # Separate calculations: ground truth set algebra, observed incidence vector arithmetic.
  universe=sorted(set(xx+yy));u=np.array([int(e in xx) for e in universe]);v=np.array([int(e in yy) for e in universe]);
  for op,question,r,o in [('common_pairs','How many base-pair arcs are shared by predicted folds A and B?',len(set(p)&set(q)),int(u@v)),('lost_pairs','How many base-pair arcs are present in fold A but absent from fold B?',len(set(p)-set(q)),int(u@(1-v))),('gained_pairs','How many base-pair arcs are present in fold B but absent from fold A?',len(set(q)-set(p)),int(v@(1-u))),('pair_distance','How many displayed pairing relationships differ between the two predicted folds, counting pairs present in exactly one fold?',len(set(p)^set(q)),int(np.abs(u-v).sum()))]:P.record(path,'alternative_folds',name,question,r,o,{'A_pairs':xx,'B_pairs':yy},op)
  arr=np.array(im);arr[h+int(.9*h):]=255;P.test('erase second fold legend',path,P.check_fail(lambda:P.decode_arcs(Image.fromarray(arr).crop((0,h,w,2*h)))))
