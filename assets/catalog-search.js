(function(){
  var grid=document.getElementById('grid'); if(!grid) return;
  var q=document.getElementById('q'), sort=document.getElementById('sort'),
      none=document.getElementById('none'), shown=document.getElementById('shown'),
      desc=document.getElementById('catdesc'), more=document.getElementById('more'),
      cnt=document.getElementById('catcount'), dym=document.getElementById('dym');
  var thChips=[].slice.call(document.querySelectorAll('.chip[data-th]'));
  var kindChips=[].slice.call(document.querySelectorAll('.chip[data-kind]'));
  var th2Chips=[].slice.call(document.querySelectorAll('.chip[data-th2]'));
  var chips=thChips.concat(kindChips).concat(th2Chips);
  var pagers=[].slice.call(document.querySelectorAll('.ac-pager, #catpage'));
  var base=[].slice.call(grid.querySelectorAll('.card'));
  var idx=null, loading=false, want=false, P=null;
  var curTh='', curKind='', curCat='', curTh2='';
  var cnt0=cnt?cnt.textContent:'';
  var desc0=desc?desc.textContent:'', descH0=desc?desc.hidden:true;
  var ALL='\u0627\u0644\u0643\u0644', KCON='\u0639\u0642\u0648\u062f', KFORM='\u0646\u0645\u0627\u0630\u062c';
  if(more) more.hidden=true;

  function norm(s){return (s||'').replace(/[\u0623\u0625\u0622]/g,'\u0627')
    .replace(/\u0649/g,'\u064A').replace(/\u0629/g,'\u0647')
    .replace(/[\u064B-\u0652]/g,'').replace(/\u0640/g,'').toLowerCase();}

  function paintChips(){
    if(!idx) return;
    var tot=idx.length, bk={}, by={};
    idx.forEach(function(r){ bk[r.k]=(bk[r.k]||0)+1; by[r.th]=(by[r.th]||0)+1; });
    kindChips.forEach(function(b){
      var k=b.getAttribute('data-kind'), n=(k==='all')?tot:(bk[k]||0);
      b.textContent=(k==='all'?ALL:(k==='contract'?KCON:KFORM))+' ('+n+')';
    });
    thChips.forEach(function(b){ var k=b.getAttribute('data-th')||''; b.textContent=k+' ('+(by[k]||0)+')'; });
    var byh={}; idx.forEach(function(r){ if(r.h) byh[r.h]=(byh[r.h]||0)+1; });
    th2Chips.forEach(function(b){ var k=b.getAttribute('data-th2')||''; b.textContent=(b.getAttribute('data-label')||k)+' ('+(byh[k]||0)+')'; });
  }

  function fetchIndex(){
    if(idx||loading) return; loading=true;
    fetch('/catalog-index.json?v=3ccd118a',{credentials:'same-origin'})
      .then(function(r){return r.json();})
      .then(function(d){
        idx=d.map(function(a){return {s:a[0],t:a[1],c:a[2],k:a[3],d:a[4],
          u:a[0]+'.html', f:'/files/'+a[0]+'.docx?v='+a[5], y:a[6],
          th:a[7]||'', fi:a[8]||a[2], h:a[9]||''};});
        loading=false; paintChips(); if(P) applyParams(); if(want) apply();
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
    a.setAttribute('data-cat',r.th); a.setAttribute('data-fine',r.fi);
    a.setAttribute('data-kind',r.k); a.setAttribute('data-i',r.s);
    a.innerHTML='<span class="tag">'+r.fi+'</span><h3>'+r.t+'</h3>'
      +'<span class="kind k-'+r.k+'">'+(r.k==='contract'?'\u0639\u0642\u062f':'\u0646\u0645\u0648\u0630\u062c')+'</span>'
      +'<p class="cd">'+r.d+'</p><div class="row">'
      +'<button type="button" class="ac-btn ac-btn--sm ac-btn--secondary fav-btn" data-fav="'+r.s+'" aria-pressed="false"><span class="fav-ic" aria-hidden="true">\u2661</span><span class="fav-txt">\u0627\u0644\u0645\u0641\u0636\u0644\u0629</span></button>'
      +'<a class="dlink" href="'+r.u+'">\u0627\u0633\u062a\u0643\u0634\u0641 \u0627\u0644\u062a\u0641\u0627\u0635\u064a\u0644 \u2190</a>'
      +'<a class="ac-btn ac-btn--sm ac-btn--secondary dl-mini" href="'+r.f+'" download>\u062a\u062d\u0645\u064a\u0644 Word</a>'
      +'</div>';
    return a;
  }

  var DISP={'\u0635\u064a\u063a \u0648\u0646\u0645\u0627\u0630\u062c \u0642\u0627\u0646\u0648\u0646\u064a\u0629 \u0645\u0635\u0631\u064a\u0629':'\u0635\u064a\u063a \u0648\u0646\u0645\u0627\u0630\u062c \u0642\u0627\u0646\u0648\u0646\u064a\u0629'};
  function label(){ if(curTh2){var tb=document.querySelector('.chip[data-th2="'+curTh2+'"]'); return tb?(tb.getAttribute('data-label')||curTh2):curTh2;} return curKind?(curKind==='contract'?KCON:KFORM):(curTh||DISP[curCat]||curCat||'\u0643\u0644 \u0627\u0644\u0646\u0645\u0627\u0630\u062c'); }
  function noun(){ return curKind==='contract'?'\u0639\u0642\u062f\u064b\u0627':(curKind==='form'?'\u0646\u0645\u0648\u0630\u062c\u064b\u0627':'\u0646\u062a\u064a\u062c\u0629'); }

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

  function keep(r){
    if(curTh2 && r.h!==curTh2) return false;
    if(curKind && r.k!==curKind) return false;
    if(curTh && r.th!==curTh) return false;
    if(curCat && r.c!==curCat) return false;
    return true;
  }

  function hitTitle(r,term){ return (norm(r.t)+' '+norm(r.y||'')).indexOf(term)>-1; }
  function doSearch(t){
    var term=norm(t||'');
    if(!term){ return idx.filter(function(r){ return keep(r); }); }
    var out=[];
    idx.forEach(function(r,i){
      if(!keep(r)) return;
      var nt=norm(r.t), ny=norm(r.y||''), nd=norm(r.d||'');
      var sc=0;
      if(nt===term||ny===term) sc=100;
      else if(nt.indexOf(term)===0||ny.indexOf(term)===0) sc=80;
      else if(nt.indexOf(term)>-1||ny.indexOf(term)>-1) sc=60;
      else if(nd.indexOf(term)>-1) sc=10;
      if(sc) out.push({r:r,sc:sc,i:i});
    });
    out.sort(function(a,b){ return (b.sc-a.sc)||(a.i-b.i); });
    return out.map(function(o){ return o.r; });
  }

  function rankRelaxed(term){
    var ws=words(term); if(!ws.length) return [];
    var pre=[];
    idx.forEach(function(r){
      if(!keep(r)) return;
      pre.push({r:r,t:norm(r.t),d:norm(r.d),c:norm(r.y||'')});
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

  var V={}, VL=[];
  function buildVocab(){
    if(VL.length) return;
    idx.forEach(function(r){
      (r.t+' '+(r.y||'')).split(/[^0-9a-z\u0621-\u064A]+/).forEach(function(w0){
        var w=norm(w0);
        if(w.length<2||V[w]) return;
        V[w]=w0; VL.push(w);
      });
    });
  }
  function lev1(a,b){
    if(a===b) return true;
    var la=a.length, lb=b.length;
    if(Math.abs(la-lb)>1) return false;
    if(la===lb){
      var d=0;
      for(var i=0;i<la;i++){ if(a.charAt(i)!==b.charAt(i)){ d++; if(d>1) return false; } }
      return true;
    }
    if(la>lb){ var t=a; a=b; b=t; var tl=la; la=lb; lb=tl; }
    var i2=0,j=0,diff=0;
    while(i2<la&&j<lb){
      if(a.charAt(i2)!==b.charAt(j)){
        diff++;
        if(diff>1) return false;
        j++;
      } else { i2++; j++; }
    }
    return true;
  }
  function suggestWord(qw){
    var s=norm(qw);
    if(s.length<4) return '';
    var c=[], i, st, cands, w;
    if(s.length>=5 && s.slice(-2)==='\u0627\u062a'){
      st=s.slice(0,-2); cands=[st,st+'\u0647'];
      for(i=0;i<cands.length;i++){ if(V[cands[i]]&&c.indexOf(cands[i])<0) c.push(cands[i]); }
    }
    if(!c.length && s.length>=5 && (s.slice(-2)==='\u064a\u0646'||s.slice(-2)==='\u0648\u0646')){
      st=s.slice(0,-2); cands=[st,st+'\u0647',st+'\u064a'];
      for(i=0;i<cands.length;i++){ if(V[cands[i]]&&c.indexOf(cands[i])<0) c.push(cands[i]); }
    }
    if(!c.length){
      for(i=0;i<VL.length;i++){
        w=VL[i];
        if(Math.abs(w.length-s.length)<=1 && w.slice(0,2)===s.slice(0,2) && lev1(w,s)) c.push(w);
      }
    }
    return c.length===1?c[0]:'';
  }

  function clearDym(){ if(dym){ dym.textContent=''; dym.hidden=true; } }
  var BUILD_VERBS=/^(اعمل|أعمل|ابنى|ابني|صيغة|صيغه|جهز|جهّز|حضر|حضّر)(\s|$)/;
  function wantsBuild(t){
    var s=norm(t||'').replace(/\s+/g,' ').trim();
    if(!s) return false;
    if(BUILD_VERBS.test(s)) return true;
    if(/^(عايز|عاوز|محتاج|مطلوب)\s+عقد/.test(s)) return true;
    if(/^(اكتب|اكتبلى|اكتبلي)\s*(لى|لي)?\s*عقد/.test(s)) return true;
    return false;
  }
  function acChrome(on){
    var st=document.getElementById('ac-searching-style');
    if(!st){
      st=document.createElement('style'); st.id='ac-searching-style';
      st.textContent='@media (max-width:700px){'+
        'body.ac-searching h2#catalog{display:none}'+
        'body.ac-searching main>nav.hubnav:not(.ac-builders){display:none}'+
        'body.ac-searching p.catsub{display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}'+
        'body.ac-searching p.catdesc{display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden}'+
        '}';
      (document.head||document.documentElement).appendChild(st);
    }
    var cs=document.querySelectorAll('div.chips'), i, j;
    for(i=0;i<cs.length;i++){
      var c=cs[i];
      if(c.getAttribute('data-acbase')===null) c.setAttribute('data-acbase', c.getAttribute('style')||'');
      if(on){
        c.style.setProperty('display','flex','important');
        c.style.setProperty('flex-wrap','nowrap','important');
        c.style.setProperty('overflow-x','auto','important');
        c.style.setProperty('overflow-y','hidden','important');
        c.style.setProperty('max-height','none','important');
        c.style.setProperty('padding','2px 0 6px','important');
        for(j=0;j<c.children.length;j++) c.children[j].style.setProperty('flex','0 0 auto','important');
      } else {
        c.setAttribute('style', c.getAttribute('data-acbase'));
        for(j=0;j<c.children.length;j++) c.children[j].style.removeProperty('flex');
      }
    }
    if(document.body){
      if(on){ if(!document.body.classList.contains('ac-searching')) document.body.classList.add('ac-searching'); }
      else { document.body.classList.remove('ac-searching'); }
    }
  }
  function acSync(filtering, raw, term, list){
    acChrome(!!(raw && raw.trim()));
    var nav=document.querySelector('.ac-builders');
    if(nav){
      if(nav.getAttribute('data-acbase')===null) nav.setAttribute('data-acbase', nav.getAttribute('style')||'');
      nav.setAttribute('style', nav.getAttribute('data-acbase'));
      var h=nav.querySelector('h2'), u=nav.querySelector('ul');
      if(h){ if(h.getAttribute('data-acbase')===null) h.setAttribute('data-acbase', h.getAttribute('style')||''); h.setAttribute('style', h.getAttribute('data-acbase')); }
      if(u){ if(u.getAttribute('data-acbase')===null) u.setAttribute('data-acbase', u.getAttribute('style')||''); u.setAttribute('style', u.getAttribute('data-acbase')); }
      if(filtering && term){
        if(wantsBuild(raw)){
          nav.style.display='flex'; nav.style.alignItems='center'; nav.style.gap='14px';
          nav.style.overflowX=(window.matchMedia&&window.matchMedia('(max-width:700px)').matches)?'auto':'visible';
          nav.style.padding='9px 12px'; nav.style.margin='6px 0 4px'; nav.style.whiteSpace='nowrap';
          if(h){ h.style.margin='0'; h.style.flex='0 0 auto'; }
          if(u){ u.style.flexWrap='nowrap'; u.style.overflow='visible'; u.style.gap='0 16px'; }
        } else { nav.style.display='none'; }
      }
    }
    var z=document.getElementById('ac-zero');
    var empty=!!(filtering && raw && list && list.length===0);
    if(empty){
      if(!z){
        z=document.createElement('div'); z.id='ac-zero';
        z.setAttribute('style','margin:12px 0;padding:12px 14px;border:1px solid #DEDAD0;border-radius:10px;background:#FBF9F4;color:#0f1c33;font-size:15px;line-height:1.7');
        var s=document.createElement('span');
        var a1=document.createElement('a'); a1.href='which-contract.html'; a1.textContent='\u0623\u0649 \u0639\u0642\u062F \u0623\u062D\u062A\u0627\u062C\u061F'; a1.setAttribute('style','color:#826536;font-weight:700');
        var a2=document.createElement('a'); a2.href='catalog.html'; a2.textContent='\u0634\u0648\u0641 \u0627\u0644\u0643\u062A\u0627\u0644\u0648\u062C \u0643\u0627\u0645\u0644'; a2.setAttribute('style','color:#826536;font-weight:700');
        z.appendChild(s); z.appendChild(a1); z.appendChild(document.createTextNode(' \u00B7 ')); z.appendChild(a2);
        var srch=document.querySelector('.search');
        if(srch && srch.parentNode){ srch.parentNode.insertBefore(z, srch.nextSibling); }
      }
      z.firstChild.textContent='\u0645\u0641\u064A\u0634 \u0646\u062A\u0627\u0626\u062C \u0644\u0640\u00AB'+raw+'\u00BB. \u062C\u0631\u0651\u0628 \u0643\u0644\u0645\u0629 \u0623\u0642\u0635\u0631\u060C \u0623\u0648 ';
      z.hidden=false;
    } else if(z){ z.hidden=true; }
  }

  function fillEmpty(){
    var qv=(q&&q.value||'').trim();
    if(noneTxtEl) noneTxtEl.textContent = qv ? ('\u0645\u0641\u064a\u0634 \u0646\u0645\u0648\u0630\u062c \u0628\u0627\u0644\u0627\u0633\u0645 \u00ab'+qv+'\u00bb.') : '\u0644\u0627 \u062a\u0648\u062c\u062f \u0646\u062a\u0627\u0626\u062c \u0645\u0637\u0627\u0628\u0642\u0629.';
    var box=document.getElementById('ebTh');
    if(box && !box.childNodes.length && thChips.length){
      thChips.forEach(function(c){
        var b=document.createElement('button'); b.type='button'; b.className='chip';
        b.textContent=c.getAttribute('data-th')||'';
        b.onclick=function(){
          var t=this.textContent;
          clearOn();
          thChips.forEach(function(x){ if(x.getAttribute('data-th')===t) x.classList.add('on'); });
          curTh=t; curKind=''; curCat=''; want=true; apply();
        };
        box.appendChild(b);
      });
    }
    var pop=document.getElementById('ebPop');
    if(pop && !pop.childNodes.length){
      var src=document.querySelector('.popular ul');
      if(src){
        [].slice.call(src.querySelectorAll('li')).slice(0,3).forEach(function(li){
          pop.appendChild(li.cloneNode(true));
        });
      }
    }
  }

  function sameOrder(g,list){
    var kids=g.children;
    if(kids.length!==list.length) return false;
    for(var i=0;i<list.length;i++){ if(kids[i]!==list[i]) return false; }
    return true;
  }


  /* ---- patch: paging + meta sync + search title ---- */
  var PER=60, pgCur=1, curList=[], curFiltering=false, lastKey='';
  var cpEl=document.getElementById('catpage');
  var pagerEls=[].slice.call(document.querySelectorAll('.ac-pager'));
  var catpage0=cpEl?cpEl.textContent:'';
  var pagerHTML0=pagerEls.map(function(e){return e.innerHTML;});
  var title0=document.title;
  var brand=(title0.split('|').pop()||'').trim();
  var h1El=document.querySelector('h1');
  var h1Text=(h1El&&h1El.firstChild&&h1El.firstChild.nodeType===3)?h1El.firstChild:null;
  var h1Orig=h1Text?h1Text.nodeValue:'';
  function pagesOf(n){ return Math.max(1, Math.ceil(n/PER)); }
  function pagerMarkup(p,pages){
    var prev = p>1 ? '<a class="ac-pager-btn" rel="prev" href="#" data-pg="'+(p-1)+'">\u2192 \u0627\u0644\u0633\u0627\u0628\u0642</a>' : '<span class="ac-pager-btn is-off" aria-disabled="true">\u2192 \u0627\u0644\u0633\u0627\u0628\u0642</span>';
    var next = p<pages ? '<a class="ac-pager-btn" rel="next" href="#" data-pg="'+(p+1)+'">\u0627\u0644\u062a\u0627\u0644\u064a \u2190</a>' : '<span class="ac-pager-btn is-off" aria-disabled="true">\u0627\u0644\u062a\u0627\u0644\u064a \u2190</span>';
    return prev+'<span class="ac-pager-pos">\u0635\u0641\u062d\u0629 <b>'+p+'</b> \u0645\u0646 '+pages+'</span>'+next;
  }
  function restoreServer(){
    if(cpEl){ cpEl.textContent=catpage0; cpEl.style.display=''; }
    pagerEls.forEach(function(e,i){ e.innerHTML=pagerHTML0[i]||''; e.style.display=''; });
    if(shown) shown.textContent='';
    document.title=title0;
    if(h1Text) h1Text.nodeValue=h1Orig;
  }
  function renderPage(){
    var total=curList.length, pages=pagesOf(total);
    if(pgCur>pages) pgCur=pages;
    if(pgCur<1) pgCur=1;
    var start=(pgCur-1)*PER, end=Math.min(total,start+PER), a=total?(start+1):0;
    var frag=document.createDocumentFragment();
    curList.slice(start,end).forEach(function(r){ frag.appendChild(rec2card(r)); });
    grid.replaceChildren(frag);
    if(shown) shown.textContent = total ? ('\u0638\u0627\u0647\u0631 '+a+'\u2013'+end+' \u0645\u0646 '+total) : '';
    if(cpEl) cpEl.textContent = '\u0635\u0641\u062d\u0629 '+pgCur+' \u0645\u0646 '+pages+' \u00b7 \u0627\u0644\u0643\u0631\u0648\u062a '+a+'\u2013'+end+' \u0645\u0646 '+total;
    var hideBar=(total===0);
    pagerEls.forEach(function(e){ e.innerHTML=pagerMarkup(pgCur,pages); e.style.display = hideBar ? 'none' : ''; });
    if(cpEl) cpEl.style.display = hideBar ? 'none' : '';
  }
  function setList(list,raw,filtering){
    var key=curTh+'|'+curKind+'|'+curCat+'|'+curTh2+'|'+raw;
    if(key!==lastKey){ lastKey=key; pgCur=1; }
    curList=list; curFiltering=filtering;
    renderPage();
    if(filtering && raw){
      document.title='\u0646\u062a\u0627\u0626\u062c \u00ab'+raw+'\u00bb ('+list.length+') \u2014 \u0643\u062a\u0627\u0644\u0648\u062c \u0627\u0644\u0646\u0645\u0627\u0630\u062c'+(brand?' | '+brand:'');
      if(h1Text) h1Text.nodeValue='\u0646\u062a\u0627\u0626\u062c \u00ab'+raw+'\u00bb ';
    } else if(filtering){
      document.title=title0;
      if(h1Text) h1Text.nodeValue=h1Orig;
    } else {
      restoreServer();
    }
  }
  pagerEls.forEach(function(el){ el.addEventListener('click',function(e){
    var t=e.target, a=(t&&t.closest)?t.closest('a[data-pg]'):null;
    if(!a) return;
    e.preventDefault();
    pgCur=parseInt(a.getAttribute('data-pg'),10)||1;
    renderPage();
    try{ grid.scrollIntoView({block:'start'}); }catch(_e){}
  }); });
  /* ---- end patch ---- */

  function apply(){
    var raw=(q&&q.value||'').trim();
    var term=norm(raw);
    var filtering=(term.length>0)||(curTh!=='')||(curKind!=='')||(curCat!=='')||(curTh2!=='');
    var list, relaxed=false, suggested='';
    acSync(filtering, raw, term, null);
    if(!filtering){
      list=base.slice();
      if(!sameOrder(grid,list)){ grid.replaceChildren.apply(grid,list); }
      clearDym();
      restoreServer();
    } else if(!idx){
      if(shown) shown.textContent='\u0628\u0646\u062f\u0648\u0631\u2026';
      return;
    } else {
      list=doSearch(term);
      if(term && list.length===0){
        list=rankRelaxed(term);
        relaxed=list.length>0;
        if(!list.length){
          buildVocab();
          var ws=term.split(/[^0-9a-z\u0621-\u064A]+/).filter(function(x){ return x.length>=4; });
          for(var i=0;i<ws.length;i++){
            var sg=suggestWord(ws[i]);
            if(sg){
              var r2=doSearch(sg);
              if(r2.length){ suggested=sg; list=r2; break; }
            }
          }
        }
      }
      setList(list,raw,filtering);
      if(suggested){
        if(dym){
          dym.textContent='\u062F\u0649 '+list.length+' \u0646\u062A\u064A\u062C\u0629 \u0642\u0631\u064A\u0628\u0629 \u0645\u0646 \u00AB'+(V[suggested]||suggested)+'\u00BB.';
          dym.hidden=false;
        }
      } else { clearDym(); }
    }
    acSync(filtering, raw, term, list);
    if(desc){
      if(filtering){
        desc.textContent=label()+' \u2014 '+list.length+' '+noun()+(relaxed?' (\u0623\u0642\u0631\u0628 \u0646\u062a\u0627\u0626\u062c)':'');
        desc.hidden=false;
      } else { desc.textContent=desc0; desc.hidden=descH0; }
    }
    var empty=filtering&&list.length===0;
    if(empty) fillEmpty();
    else if(noneTxtEl) noneTxtEl.textContent=noneTxt0;
    if(none) none.hidden=!empty;
    if(cnt) cnt.textContent=filtering?('('+list.length+')'):cnt0;
  }
  window.acApplyCatalog=apply;

  function clearOn(){ chips.forEach(function(x){x.classList.remove('on');}); }
  function pickAll(){
    clearOn(); var a=document.querySelector('.chip[data-kind="all"]');
    if(a) a.classList.add('on');
    curTh=''; curKind=''; curCat=''; curTh2='';
  }
  function applyParams(){
    if(!P) return;
    curTh2='';
    if(P.kind==='contract'||P.kind==='form'){
      var kb=document.querySelector('.chip[data-kind="'+P.kind+'"]');
      if(kb){ clearOn(); kb.classList.add('on'); curKind=P.kind; curTh=''; curCat=''; want=true; }
    }
    if(P.th){
      var tb=null;
      thChips.forEach(function(x){ if(x.getAttribute('data-th')===P.th) tb=x; });
      if(tb){ clearOn(); tb.classList.add('on'); curTh=P.th; curKind=''; curCat=''; want=true; }
    }
    if(P.cat){
      var isOld=false, themes={};
      thChips.forEach(function(x){ themes[x.getAttribute('data-th')]=1; });
      if(idx) idx.forEach(function(r){ if(r.c===P.cat) isOld=true; });
      if(isOld){ clearOn(); var a=document.querySelector('.chip[data-kind="all"]'); if(a) a.classList.add('on'); curCat=P.cat; curTh=''; curKind=''; }
      else if(themes[P.cat]){
        var tb2=null; thChips.forEach(function(x){ if(x.getAttribute('data-th')===P.cat) tb2=x; });
        if(tb2){ clearOn(); tb2.classList.add('on'); curTh=P.cat; curKind=''; curCat=''; }
      }
      want=true;
    }
  }

  if(q) q.addEventListener('input',function(){ want=true; apply(); });
  kindChips.forEach(function(b){
    b.addEventListener('click',function(){
      var k=b.getAttribute('data-kind');
      if(k==='all'){ pickAll(); }
      else { clearOn(); b.classList.add('on'); curKind=k; curTh=''; curCat=''; curTh2=''; }
      want=true; apply();
    });
  });
  thChips.forEach(function(b){
    b.addEventListener('click',function(){
      if(b.classList.contains('on')){ pickAll(); }
      else { clearOn(); b.classList.add('on'); curTh=b.getAttribute('data-th')||''; curKind=''; curCat=''; curTh2=''; }
      want=true; apply();
    });
  });
  th2Chips.forEach(function(b){
    b.addEventListener('click',function(){
      var k=b.getAttribute('data-th2')||'';
      if(b.classList.contains('on')){ pickAll(); }
      else { clearOn(); b.classList.add('on'); curTh2=k; curTh=''; curKind=''; curCat=''; }
      want=true; apply();
    });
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
    P={q:sp.get('q')||'', kind:sp.get('kind')||'', th:sp.get('th')||'', cat:sp.get('cat')||''};
    if(P.q&&q){ q.value=P.q; want=true; }
    var cn=norm(P.cat);
    if(cn==='\u0639\u0642\u0648\u062f'||cn==='\u0627\u0644\u0639\u0642\u0648\u062f'){ P.kind='contract'; P.cat=''; }
    else if(cn==='\u0646\u0645\u0627\u0630\u062c'||cn==='\u0627\u0644\u0646\u0645\u0627\u0630\u062c'){ P.kind='form'; P.cat=''; }
    if(want&&idx) applyParams();
    if(want) apply();
  }catch(e){}
})();
