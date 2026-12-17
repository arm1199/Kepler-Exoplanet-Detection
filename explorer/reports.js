// Local display only. All model outputs and tree paths come from Python.
const names=['Orbital period','Transit duration','Transit depth','Impact parameter','Signal-to-noise','Stellar temperature','Stellar radius','Kepler magnitude'];
const units=['days','hours','ppm','R★ offsets','ratio','K','R☉','mag'];
const pct=x=>(100*x).toFixed(2)+'%';
const bar=x=>'<div class="bar"><div style="width:'+100*x+'%"></div></div>';
const colors=['#ffcb81','#69e6fe','#d59aff'];
const table=(headers,rows)=>'<div class="scroll"><table><thead><tr>'+headers.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
function scores(o){
  return Object.entries(o.scores).map(([k,v])=>'<div class="line">'+k+' <b>'+pct(v)+'</b></div>'+bar(v)).join('');
}
function compare(d){
  const list=d.objects;
  const rows=d.fields.map((k,j)=>{
    const a=list.map(o=>o.features[k]);
    return [names[j]+' · '+units[j],...a.map(v=>v+bar(v/Math.max(...a)))];
  });
  return '<small>03  /  DR25 TEST SET</small><h2>Compare Systems</h2><p>Each row scales to its own maximum. Magnitude bars show the number. Smaller magnitudes mean brighter stars.</p>'+
    table(['Measurement',...list.map(o=>o.name+'<br>'+o.host)],[
      ['Catalog',...list.map(o=>o.actual)],...rows,
      ['Forest prediction',...list.map(o=>o.label+(o.label===o.actual?' ✓':' · mismatch'))],
      ['Class scores',...list.map(scores)]])+
    '<p>Both the planet and the false positive lose over 1% of their light. Their fitted impact parameters differ sharply. No single cutoff settles the question. The candidate even receives a strong Confirmed score despite its DR25 label.</p><p>Contamination evidence · Abdul-Masih et al. (2016), Table 1 pairs target KIC 11756821 with eclipse source KIC 11756823. Their physical separation and sizes here are illustrative.</p>';
}
function inside(el,d,o,go){
  const s=d.summary, labels=Object.keys(o.scores);
  const inputs=d.fields.map((k,j)=>'<div title="'+k+'"><small>'+names[j]+'</small><br>'+o.processed[j]+' '+units[j]+'<p>'+d.missing[k]+' missing in DR25 inputs</p></div>').join('');
  el.innerHTML='<small>FROM LIGHT TO LABEL  /  '+o.name+'</small><h2>Inside the Machine Learning Model</h2>'+
    '<details open><summary>NASA observations → '+d.shape.join(' × ')+' raw table → '+(s.train_rows+s.test_rows)+' cleaned rows → 8 features</summary>'+
    '<p>Kepler measures light over time. DR25 summarizes the dips and stellar properties. Cleaning checks duplicates, KOI IDs and the three text labels. No rows were lost. Non-finite and invalid physical values become missing. Eight measurements were chosen in advance. IDs, flags, fitted planet radius and the target stay outside the inputs.</p>'+
    '<p>Host-grouped stratified split · '+s.train_rows+' training rows ('+s.train_hosts+' hosts) and '+s.test_rows+' test rows ('+s.test_hosts+' other hosts). Median imputation fits within each training fold. Logistic regression and SVM also standardize. Trees use original units. No images enter the models.</p></details>'+
    '<h3>Median imputer → eight values passed through unchanged</h3><div class="inputs">'+inputs+'</div>'+
    '<h3>Inside one tree <span id="step"></span></h3><div id="trees"></div><div id="branch"></div>'+
    '<div class="line"><button id="play">▶ Replay path</button><input aria-label="Decision step" type="range" min="0" id="scrub"><button id="next">Next →</button></div>'+
    '<p>Each split tests one measurement. The highlighted child is the actual branch. Inputs are shown rounded. Hover the value for full float32 precision. A leaf gives weighted class proportions. Scrub to the last step to see them.</p>'+
    '<h3>All '+o.outputs.length+' trees · one column per tree</h3><div id="forest"></div><div id="legend"></div>'+
    '<p>Each tree trains on a bootstrap sample drawn with replacement, with class weights balanced per sample. It considers a random subset of '+d.candidates+' features at a split by default. Diverse trees can make different errors. Averaging their probability vectors reduces sensitivity to a single tree.</p>'+
    '<h3>Mean probabilities → '+o.label+'</h3>'+scores(o)+'<p>Catalog · '+o.actual+' · '+(o.label===o.actual?'Match':'Mismatch. A high score can still be wrong.')+'</p>'+
    '<h3>Global importance · test set</h3><p>Mean decrease in macro F1 when shuffled. Near zero means little measured change. These are associations across objects. The paths above show decisions for this object. Neither establishes cause. Click a measurement to experiment.</p><div id="rank"></div>';
  const $=id=>el.querySelector('#'+id);
  const scrub=$('scrub');
  let tree,timer;
  function draw(){
    const j=Number(scrub.value),a=tree.steps[j];
    $('step').textContent=(j+1)+' / '+(tree.steps.length+1);
    $('next').disabled=!a;
    if(!a){
      clearInterval(timer);
      $('branch').innerHTML='<b>Leaf '+tree.leaf+'</b><br>'+labels.map((k,i)=>k+' '+pct(tree.scores[i])).join('　');
      return;
    }
    $('branch').innerHTML='<small>NODE '+a.node+' · '+a.field+'</small><br><b title="'+a.value+'">'+names[d.fields.indexOf(a.field)]+' = '+Number(a.value.toPrecision(7))+'</b> &nbsp; ≤ &nbsp; '+a.threshold+' ?<div class="fork"><span class="'+(a.left?'on':'')+'">↙ Yes · '+a.low+'</span><span class="'+(!a.left?'on':'')+'">No · '+a.high+' ↘</span></div>Continue to node '+a.child;
  }
  function play(){
    clearInterval(timer);
    scrub.value=0;draw();
    timer=setInterval(()=>{
      if(!scrub.isConnected){clearInterval(timer);return}
      scrub.stepUp();draw();
    },1050);
  }
  scrub.oninput=()=>{clearInterval(timer);draw()};
  $('next').onclick=()=>{scrub.stepUp();scrub.oninput()};
  $('play').onclick=play;
  o.paths.forEach((path,i)=>{
    const b=document.createElement('button');
    b.textContent='Tree '+(i+1);
    b.onclick=()=>{
      for(const child of $('trees').children)child.classList.toggle('active',child===b);
      tree=path;scrub.max=tree.steps.length;play();
    };
    $('trees').append(b);
  });
  $('trees').firstChild.click();
  $('forest').innerHTML=o.outputs.map((v,i)=>'<div title="Tree '+(i+1)+' · '+v.map((x,j)=>labels[j]+' '+pct(x)).join(' / ')+'">'+v.map((x,j)=>'<div style="height:'+x*100+'%;background:'+colors[j]+'"></div>').join('')+'</div>').join('');
  $('legend').innerHTML=labels.map((k,j)=>'<span style="color:'+colors[j]+'">● '+k+'</span>').join('　');
  d.importance.forEach(r=>{
    const i=d.fields.indexOf(r.feature),b=document.createElement('button');
    b.innerHTML=names[i]+'　'+r.mean_macro_f1_decrease.toFixed(5)+bar(Math.abs(r.mean_macro_f1_decrease)/d.importance[0].mean_macro_f1_decrease);
    b.onclick=()=>go(2,i);
    $('rank').append(b);
  });
}
const explain={
  'Random forest':'Randomized trees learn nonlinear combinations of measurements. Averaging smooths individual errors, at the cost of less transparent decisions.',
  'Decision tree':'A sequence of thresholds gives a readable rule path. A single tree can change sharply with its training sample.',
  'RBF support vector machine':'A kernel compares scaled measurements to form curved boundaries. Results depend on scaling and kernel settings.',
  'Logistic regression':'Linear class scores on standardized features are interpretable but miss curved interactions without feature engineering.',
  'Majority baseline':'Always selects the largest training class. This ignores the measurements and misses both minority classes.'
};
function comparison(el,d){
  el.innerHTML='<small>MODEL SELECTION  /  GROUPED VALIDATION</small><h2>Model Comparison</h2><p>Three training folds chose the highest mean macro F1. Each class counts equally. The held-out test set was used after selection. Choose a row for class-level results.</p>'+
  table(['Model','CV F1 ± SD','Accuracy','Macro precision','Macro recall','Macro F1','Weighted F1'],d.models.map(m=>[
    '<button>'+m.model+'</button>',pct(m.cv_macro_f1_mean)+' ± '+pct(m.cv_macro_f1_std),pct(m.test_accuracy),pct(m.macro_precision),pct(m.macro_recall),pct(m.test_macro_f1)+bar(m.test_macro_f1),pct(m.test_weighted_f1)]))+
  '<p>The forest led grouped validation and test macro F1 here. Its nonlinear splits can combine weak clues. This experiment cannot isolate how much each design choice helped.</p><div id="detail"></div>';
  const buttons=el.querySelectorAll('button');
  buttons.forEach((b,i)=>b.onclick=()=>{
    buttons.forEach(c=>c.classList.toggle('active',c===b));
    const m=d.models[i],sum=a=>a.reduce((s,v)=>s+v,0),mx=Math.max(...m.matrix.flat());
    el.querySelector('#detail').innerHTML='<h3>'+m.model+'</h3><p>'+explain[m.model]+'</p>'+table(['Actual ↓ / Predicted →',...m.labels,'Precision','Recall','F1'],m.matrix.map((row,j)=>{
      const tp=row[j],n=sum(row),pred=sum(m.matrix.map(r=>r[j]));
      return [m.labels[j],...row.map((x,k)=>'<div class="cell" style="background:rgba('+(j===k?'35,174,200':'199,105,65')+','+Math.sqrt(x/mx)*.7+')">'+x+'</div>'),pred?pct(tp/pred):'Undefined',pct(tp/n),pct(2*tp/(n+pred))];
    }))+'<p>Diagonal cells are correct. Precision asks how often a prediction is right. Recall asks how many true examples it finds. F1 balances both. The saved macro scores count undefined precision as zero.</p>';
  });
  buttons[0].click();
}
export function report(el,i,d,o,go){
  if(i===3)el.innerHTML=compare(d);
  if(i===4)inside(el,d,o,go);
  if(i===5)comparison(el,d);
}
