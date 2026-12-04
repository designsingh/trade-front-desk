(function(){
  var cfg = window.AUDIT_CONFIG || {};
  var form = document.getElementById('audit-url');
  var go = document.getElementById('audit-go');
  var out = document.getElementById('audit-out');
  var autoBox = document.getElementById('auto');
  var links = document.getElementById('links');
  var selfBox = document.getElementById('self');
  var scoreEl = document.getElementById('score');
  var items = [
    {id:'https', t:'The site loads over HTTPS (padlock in the address bar)', h:'Browsers warn visitors about sites without it.'},
    {id:'viewport', t:'It fits a phone screen without zooming', h:'Open it on your phone. Text should be readable and nothing should run off the side.'},
    {id:'tel', t:'There is a tap-to-call button near the top on mobile', h:'On your phone, tapping the number should start a call.'},
    {id:'title', t:'The page title names your trade and your city', h:'It is the blue headline Google shows, for example the trade and the city in a few words.'},
    {id:'meta', t:'There is a written description for search results', h:'If Google shows random text under your name, you probably don\u2019t have one.'},
    {id:'schema', t:'The site has local business details in schema markup', h:'Run the Rich Results Test link below. Look for LocalBusiness or a trade-specific type.'},
    {id:'reviews', t:'Reviews or testimonials are visible on the site', h:'Real customer words on your own site, not only on Google.'},
    {id:'gbp', t:'Your Google Business Profile shows the same name, address and phone as the site', h:'Search your business name on Google Maps and compare.'},
    {id:'service', t:'Each main service and city has its own page or section', h:'Search engines and AI assistants match pages to questions like a service in a city.'}
  ];
  var state = {};
  function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
  function norm(u){u=(u||'').trim(); if(!u) return ''; if(!/^https?:\/\//i.test(u)) u='https://'+u; try{ return new URL(u).href; }catch(e){ return ''; }}
  function pill(v){ if(v===true) return '<span class="pill ok">Yes</span>'; if(v===false) return '<span class="pill bad">No</span>'; return '<span class="pill unk">Not sure</span>'; }
  function renderSelf(){
    var html='';
    items.forEach(function(it){
      var v = state[it.id];
      html += '<div class="row"><div class="lbl">'+esc(it.t)+'<small>'+esc(it.h)+'</small></div><div class="choices" role="radiogroup" aria-label="'+esc(it.t)+'">'+
        ['yes','no','unsure'].map(function(k){ var checked = (k==='yes'&&v===true)||(k==='no'&&v===false)||(k==='unsure'&&v===undefined);
          return '<label><input type="radio" name="'+it.id+'" value="'+k+'"'+(checked?' checked':'')+'>'+(k==='yes'?'Yes':k==='no'?'No':'Not sure')+'</label>'; }).join('')+'</div></div>';
    });
    selfBox.innerHTML = html;
    selfBox.querySelectorAll('input').forEach(function(inp){ inp.addEventListener('change', function(){ var v=inp.value; state[inp.name]= v==='yes'?true: v==='no'?false: undefined; score(); }); });
    score();
  }
  function score(){
    var yes=0,no=0; items.forEach(function(it){ if(state[it.id]===true) yes++; else if(state[it.id]===false) no++; });
    var uns = items.length-yes-no;
    scoreEl.innerHTML = '<span class="scorebox">'+yes+' of '+items.length+'</span> basics in place'+(uns?' ('+uns+' not sure yet)':'')+'.'+
      (no? ' Each No is a fix worth making first.' : '');
  }
  function run(){
    var u = norm(form.value);
    if(!u){ form.focus(); form.setAttribute('aria-invalid','true'); return; }
    form.removeAttribute('aria-invalid');
    out.hidden=false;
    var enc = encodeURIComponent(u);
    links.innerHTML = '<a href="https://pagespeed.web.dev/analysis?url='+enc+'&form_factor=mobile" target="_blank" rel="noopener">Open Google PageSpeed Insights for this page</a><br>'+
      '<a href="https://search.google.com/test/rich-results?url='+enc+'" target="_blank" rel="noopener">Open Google\u2019s Rich Results Test (schema check)</a><br>'+
      '<a href="https://validator.schema.org/#url='+enc+'" target="_blank" rel="noopener">Open the Schema.org validator</a>';
    state = {}; state.https = /^https:/i.test(u) ? true : false;
    renderSelf();
    autoBox.innerHTML = '<p class="note">Asking Google PageSpeed Insights to test the mobile version. This can take up to a minute.</p>';
    var api = 'https://www.googleapis.com/pagespeedonline/v5/runPagespeed?strategy=mobile&category=performance&category=seo&url='+enc + (cfg.psiKey ? '&key='+encodeURIComponent(cfg.psiKey) : '');
    fetch(api).then(function(r){ return r.json(); }).then(function(d){
      if(!d || !d.lighthouseResult){ throw new Error((d && d.error && d.error.message) || 'No result'); }
      var lr=d.lighthouseResult, a=lr.audits||{};
      function sc(k){ return a[k] && a[k].score!==null && a[k].score!==undefined ? a[k].score>=0.9 : undefined; }
      var finalUrl = lr.finalDisplayedUrl || lr.finalUrl || u;
      var res = {https: /^https:/i.test(finalUrl), viewport: sc('viewport'), title: sc('document-title'), meta: sc('meta-description')};
      ['https','viewport','title','meta'].forEach(function(k){ if(res[k]!==undefined) state[k]=res[k]; });
      renderSelf();
      var perf = lr.categories && lr.categories.performance ? Math.round(lr.categories.performance.score*100) : null;
      var seo = lr.categories && lr.categories.seo ? Math.round(lr.categories.seo.score*100) : null;
      var lcp = a['largest-contentful-paint'] ? a['largest-contentful-paint'].displayValue : '';
      autoBox.innerHTML = '<div class="row"><div class="lbl">Mobile speed score (Google Lighthouse)<small>0 to 100, from one test run; scores move a few points between runs.</small></div><span class="pill '+(perf>=90?'ok':perf>=50?'unk':'bad')+'">'+(perf===null?'n/a':perf)+'</span></div>'+
        '<div class="row"><div class="lbl">Main content visible after<small>Largest contentful paint on a simulated phone.</small></div><span class="pill unk">'+esc(lcp||'n/a')+'</span></div>'+
        '<div class="row"><div class="lbl">Search basics score (Google Lighthouse)<small>Title, description, crawlability and similar checks.</small></div><span class="pill '+(seo>=90?'ok':'unk')+'">'+(seo===null?'n/a':seo)+'</span></div>'+
        '<div class="row"><div class="lbl">Loads over HTTPS</div>'+pill(res.https)+'</div>'+
        '<div class="row"><div class="lbl">Mobile viewport set</div>'+pill(res.viewport)+'</div>'+
        '<div class="row"><div class="lbl">Page has a title</div>'+pill(res.title)+'</div>'+
        '<div class="row"><div class="lbl">Page has a search description</div>'+pill(res.meta)+'</div>'+
        '<p class="note">These answers have been filled in below. Tap-to-call, schema, reviews and your Google profile still need your eyes.</p>';
    }).catch(function(err){
      autoBox.innerHTML = '<p class="note">The automatic test didn\u2019t run this time. Google\u2019s free testing service often hits its daily limit. Use the PageSpeed Insights link below to run the same test on Google\u2019s site, then fill in the checklist.</p>';
    });
    out.scrollIntoView({behavior:'smooth', block:'start'});
  }
  go.addEventListener('click', run);
  form.addEventListener('keydown', function(e){ if(e.key==='Enter'){ e.preventDefault(); run(); } });
})();
