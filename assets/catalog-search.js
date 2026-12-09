(function(){
  var grid=document.getElementById('grid'); if(!grid) return;
  var q=document.getElementById('q'), sort=document.getElementById('sort'),
      none=document.getElementById('none'), shown=document.getElementById('shown'),
      desc=document.getElementById('catdesc'), more=document.getElementById('more'),
      cnt=document.getElementById('catcount');
  var chips=[].slice.call(document.querySelectorAll('.chip[data-c]'));
  var pagers=[].slice.call(document.querySelectorAll('.ac-pager, #catpage'));
  var kindChip=document.querySelector('.chip[data-kind]');
  var base=[].slice.call(grid.querySelectorAll('.card'));
  var idx=null, loading=false, want=false, curCat='\u0627\u0644\u0643\u0644', curKind='';
  var cnt0=cnt?cnt.textContent:'';
  var desc0=desc?desc.textContent:'', descH0=desc?desc.hidden:true;
  if(more) more.hidden=true;

  function norm(s){return (s||'').replace(/[\u0623\u0625\u0622]/g,'\u0627')
    .replace(/\u0649/g,'\u064A').replace(/\u0629/g,'\u0647')
    .replace(/[\u064B-\u0652]/g,'').toLowerCase();}

  function paintChips(){
    if(!idx) return;
    var tot=idx.length, by={}, kn=0;
    idx.forEach(function(r){ by[r.c]=(by[r.c]||0)+1; if(r.k==='contract') kn++; });
    chips.forEach(function(b){
      var k=b.getAttribute('data-c')||'';
      b.textContent=k+' ('+((k==='\u0627\u0644\u0643\u0644')?tot:(by[k]||0))+')';
    });
    if(kindChip) kindChip.textContent='\u0639\u0642\u0648\u062F ('+kn+')';
  }

  function fetchIndex(){
    if(idx||loading) return; loading=true;
    fetch('catalog-index.json',{credentials:'same-origin'})
      .then(function(r){return r.json();})
      .then(function(d){
        idx=d.map(function(a){return {s:a[0],t:a[1],c:a[2],k:a[3],d:a[4],
          u:a[0]+'.html', f:'/files/'+a[0]+'.docx?v='+a[5], y:a[6]};});
        loading=false; paintChips(); if(want) apply();
      })
      .catch(function(){ loading=false; });
  }
  function schedule(){
    if('requestIdleCallback' in window){ requestIdleCallback(fetchIndex,{timeout:1500}); }
    else { setTimeout(fetchIndex,1); }
  }
  if(document.readyState==='complete'){ schedule(); }
  else { window.addEventListener('load',schedule,{once:true}); }

  function rec2card(r){
    var a=document.createElement('article'); a.className='card';
    a.setAttribute('data-cat',r.c); a.setAttribute('data-kind',r.k);
    a.innerHTML='<span class="tag">'+r.c+'</span><h3>'+r.t+'</h3>'
      +'<span class="kind k-'+r.k+'">'+(r.k==='contract'?'\u0639\u0642\u062F':'\u0646\u0645\u0648\u0632\u062C')+'</span>'
      +'<p class="cd">'+r.d+'</p><div class="row">'
      +'<button type="button" class="ac-btn ac-btn--sm ac-btn--secondary fav-btn" data-fav="'+r.s+'" aria-pressed="false"><span class="fav-ic" aria-hidden="true">\u2661</span><span class="fav-txt">\u0627\u0644\u0645\u0641\u0636\u0644\u0629</span></button>'
      +'<a class="dlink" href="'+r.u+'">\u0627\u0633\u062A\u0643\u0634\u0641 \u0627\u0644\u062A\u0641\u0627\u0635\u064A\u0644 \u2190</a>'
      +'<a class="ac-btn ac-btn--sm ac-btn--secondary dl-mini" href="'+r.f+'" download>\u062A\u062D\u0645\u064A\u0644 Word</a>'
      +'</div>';
    return a;
  }

  function label(){ return curKind?'\u0639\u0642\u0648\u062F':(curCat==='\u0627\u0644\u0643\u0644'?'\u0643\u0644 \u0627\u0644\u0646\u0645\u0627\u0630\u062C':curCat); }

  var noneTxtEl=document.getElementById('noneTxt');
  var noneTxt0=noneTxtEl?noneTxtEl.textContent:'';

  function words(term){
    var all=[], seen={};
    (term||'').split(/[^0-9a-z\u0621-\u064A]+/).forEach(function(w){
      if(w.length<3||seen[w]) return;
      seen[w]=1; all.push(w);
    });
    var long=all.filter(function(w){ return w.length>3; });
    return long.length?long:all;
  }

  function rankRelaxed(term){
    var ws=words(term); if(!ws.length) return [];
    var pre=[];
    idx.forEach(function(r){
      if(curKind && r.k!==curKind) return;
      if(curCat!=='\u0627\u0644\u0643\u0644' && r.c!==curCat) return;
      pre.push({r:r,t:norm(r.t),d:norm(r.d),c:norm(r.c)});
    });
    var total=pre.length; if(!total) return [];
    var df={};
    ws.forEach(function(w){
      var n=0;
      pre.forEach(function(o){ if(o.t.indexOf(w)>=0||o.d.indexOf(w)>=0||o.c.indexOf(w)>=0) n++; });
      df[w]=n;
    });
    var rare=[], any=[];
    ws.forEach(function(w){
      if(!df[w]) return;
      any.push(w);
      if(df[w]<=total*0.6) rare.push(w);
    });
    var use=rare.length?rare:any;
    if(!use.length) return [];
    var hits=[];
    pre.forEach(function(o,i){
      var sc=0,h=0;
      use.forEach(function(w){
        var wt=1000/df[w];
        var inT=o.t.indexOf(w)>=0, inD=o.d.indexOf(w)>=0, inC=o.c.indexOf(w)>=0;
        if(inT||inD||inC){ h++; sc+=wt*((inT?3:0)+(inD?2:0)+(inC?1:0)); }
      });
      if(h) hits.push({r:o.r,h:h,sc:sc,i:i});
    });
    hits.sort(function(a,b){ return (b.h-a.h)||(b.sc-a.sc)||(a.i-b.i); });
    return hits.map(function(o){ return o.r; });
  }

  function apply(){
    var term=norm((q&&q.value||'').trim());
    var filtering=(term.length>0)||(curCat!=='\u0627\u0644\u0643\u0644')||(curKind!=='');
    pagers.forEach(function(n){ n.style.display = filtering ? 'none' : ''; });
    var list, relaxed=false;
    if(!filtering){
      list=base.slice();
      grid.innerHTML='';
      list.forEach(function(c){grid.appendChild(c);});
    } else if(!idx){
      if(shown) shown.textContent='\u0628\u0646\u062F\u0648\u0631\u2026';
      return;
    } else {
      list=idx.filter(function(r){
        if(curKind && r.k!==curKind) return false;
        if(curCat!=='\u0627\u0644\u0643\u0644' && r.c!==curCat) return false;
        if(!term) return true;
        return (norm(r.t)+' '+norm(r.d)+' '+norm(r.c)+' '+(r.y||'')).indexOf(term)>=0;
      });
      if(term && list.length===0){
        list=rankRelaxed(term);
        relaxed=list.length>0;
      }
      grid.innerHTML='';
      list.slice(0,200).forEach(function(r){grid.appendChild(rec2card(r));});
    }
    if(desc){
      if(filtering){ desc.textContent=label()+' \u2014 '+list.length+(curKind?' \u0639\u0642\u062F\u064B\u0627':' \u0646\u0645\u0648\u0630\u062C')+(relaxed?' (\u0623\u0642\u0631\u0628 \u0646\u062A\u0627\u0626\u062C)':''); desc.hidden=false; }
      else { desc.textContent=desc0; desc.hidden=descH0; }
    }
    var empty=filtering&&list.length===0;
    if(noneTxtEl) noneTxtEl.textContent=empty?'\u0644\u0627 \u062A\u0648\u062C\u062F \u0646\u062A\u0627\u0626\u062C \u0645\u0637\u0627\u0628\u0642\u0629. \u062C\u0631\u0651\u0628 \u0643\u0644\u0645\u0629 \u0648\u0627\u062D\u062F\u0629 \u0641\u0642\u0637\u060C \u0645\u062B\u0644 \u00AB\u0625\u064A\u062C\u0627\u0631\u00BB \u0623\u0648 \u00AB\u0635\u064A\u0627\u0646\u0629\u00BB.':noneTxt0;
    if(none) none.hidden=!empty;
    if(shown) shown.textContent=filtering?('\u0638\u0627\u0647\u0631 '+Math.min(list.length,200)+' \u0645\u0646 '+list.length):'';
    if(cnt) cnt.textContent=filtering?('('+list.length+')'):cnt0;
  }
  window.acApplyCatalog=apply;

  if(q) q.addEventListener('input',function(){ want=true; apply(); });
  chips.forEach(function(b){
    b.addEventListener('click',function(){
      chips.forEach(function(x){x.classList.remove('on');});
      b.classList.add('on');
      curCat=b.getAttribute('data-c')||'\u0627\u0644\u0643\u0644';
      if(curCat==='\u0627\u0644\u0643\u0644'&&kindChip){ kindChip.classList.remove('on'); curKind=''; }
      want=true; apply();
    });
  });
  if(kindChip) kindChip.addEventListener('click',function(){
    var on=kindChip.classList.toggle('on');
    if(on){
      chips.forEach(function(x){x.classList.remove('on');});
      var all=chips.filter(function(x){return x.getAttribute('data-c')==='\u0627\u0644\u0643\u0644';})[0];
      if(all) all.classList.add('on');
      curCat='\u0627\u0644\u0643\u0644';
    }
    curKind=on?'contract':''; want=true; apply();
  });
  if(sort) sort.addEventListener('change',function(){
    var v=sort.value, cards=[].slice.call(grid.querySelectorAll('.card'));
    if(v==='a'||v==='z'){
      cards.sort(function(x,y){
        var a=(x.querySelector('h3')||{}).textContent||'', b=(y.querySelector('h3')||{}).textContent||'';
        return v==='a'?a.localeCompare(b,'ar'):b.localeCompare(a,'ar');
      });
      cards.forEach(function(c){grid.appendChild(c);});
    }
  });
  try{
    var sp=new URLSearchParams(location.search);
    var qp=sp.get('q'); if(qp&&q){ q.value=qp; want=true; }
    var cp=sp.get('cat');
    if(cp){
      var ch=chips.filter(function(x){return x.getAttribute('data-c')===cp;})[0];
      if(ch){ chips.forEach(function(x){x.classList.remove('on');}); ch.classList.add('on'); curCat=cp; want=true; }
    }
    if(sp.get('kind')==='contract'&&kindChip){
      kindChip.classList.add('on');
      chips.forEach(function(x){x.classList.remove('on');});
      var all2=chips.filter(function(x){return x.getAttribute('data-c')==='\u0627\u0644\u0643\u0644';})[0];
      if(all2) all2.classList.add('on');
      curCat='\u0627\u0644\u0643\u0644'; curKind='contract'; want=true;
    }
    if(want) apply();
  }catch(e){}
})();
