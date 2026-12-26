// Customer, merchant and governance views backed by the existing API.
(() => {
  const pages = [
    ['Home.html','Customer Home'], ['OfferList.html','Offers'],
    ['CreateOffer.html','Merchant Panel'], ['ClaimOffer.html','Orders'],
    ['AdminPanel.html','Admin Panel']
  ];
  const page = location.pathname.split('/').pop();
  if (!pages.some(([file]) => file === page) || new URLSearchParams(location.search).has('demo')) return;
  const el = (tag, text, cls) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  };
  const link = (text, href) => { const a=el('a',text,'rb-button'); a.href=href; return a; };
  const button = (text, fn) => {
    const b=el('button',text); b.type='button';
    b.addEventListener('click',fn); return b;
  };
  const money = value => new Intl.NumberFormat('tr-TR',{style:'currency',currency:'TRY',maximumFractionDigits:2}).format(Number(value)||0);
  const date = value => value && !Number.isNaN(Date.parse(value)) ? new Date(value).toLocaleString() : 'Not specified';
  async function api(path, method='GET', body, extraHeaders={}) {
    const headers={...extraHeaders};
    if (body) headers['Content-Type']='application/json';
    const response=await fetch('/v1'+path,{method,credentials:'same-origin',
      headers,
      body:body ? JSON.stringify(body) : undefined});
    const data=await response.json().catch(()=>({}));
    if (!response.ok) throw Error(response.status+' '+(data.code ? data.code+' · ' : '')+(typeof data.detail==='string' ? data.detail : data.title||'Request failed'));
    return data;
  }
  function status(parent) {
    const node=el('p','','rb-status'); node.setAttribute('role','status'); parent.append(node);
    return (text,error=false)=>{node.textContent=text;node.classList.toggle('rb-error',error);};
  }
  function field(parent,label,type='text',value='') {
    const wrap=el('label',label), input=el('input'); input.type=type; input.value=value;
    wrap.append(input);parent.append(wrap);return input;
  }
  function select(parent,label,values) {
    const wrap=el('label',label), input=el('select');
    values.forEach(v=>{const o=el('option',v.replaceAll('_',' '));o.value=v;input.append(o);});
    wrap.append(input);parent.append(wrap);return input;
  }
  function panel(parent,title) { const p=el('section',undefined,'rb-panel');p.append(el('h2',title));parent.append(p);return p; }
  async function run(show,fn) {try {await fn();} catch(e){show(e.message,true);} }
  function countdown(end) {
    if (!end || Number.isNaN(Date.parse(end))) return 'Pickup time not specified';
    const minutes=Math.ceil((Date.parse(end)-Date.now())/60000);
    return minutes>0 ? minutes+' min remaining' : 'Pickup window ended';
  }
  function offerCard(i, reservable=true) {
    const card=el('article',undefined,'rb-card');
    const off=Number(i.originalPrice)>0 ? Math.round(100*(i.originalPrice-i.discountedPrice)/i.originalPrice) : 0;
    card.append(el('span',off+'% OFF','rb-badge'),el('p',i.store?.storeName||'Local store','rb-muted'),
      el('h3',i.title||i.listingId),el('p',countdown(i.deliveryEnd),'rb-muted'));
    const items=(i.items||[]).map(x=>(x.quantity||1)+' × '+(x.itemName||x.name||'Item')+(x.unit?' '+x.unit:''));
    card.append(el('p',items.join(', ')||'Contents unavailable'));
    const allergens=[...new Set([...(i.allergens||[]),...(i.items||[]).flatMap(x=>x.allergens||[])])];
    card.append(el('p',allergens.length?'Allergens: '+allergens.join(', '):'Allergens: none declared','rb-muted'));
    if (i.dietaryPreferences?.length) card.append(el('p',i.dietaryPreferences.join(' · '),'rb-muted'));
    card.append(el('strong',money(i.discountedPrice)),el('p',i.availableListingQuantity+' bundles available','rb-muted'));
    if(reservable)card.append(link('Reserve offer','./ClaimOffer.html?listingId='+encodeURIComponent(i.listingId)));
    return card;
  }
  function browse(root,home) {
    if (home) {
      const hero=el('section',undefined,'rb-hero');
      hero.append(el('p','Zero food waste · 100% itemized','rb-muted'),el('h1','Rescue fresh food today'),
        el('p','Discover surplus bundles from nearby stores with clear contents and pickup windows.'));
      const actions=el('div',undefined,'rb-actions');
      actions.append(link('Browse active offers','./OfferList.html'),link('View orders','./ClaimOffer.html'),
        link('Launch end-to-end demo','./Home.html?demo=1'));
      const help=el('details');help.append(el('summary','How handover works'),
        el('p','Reserve an offer, follow its order status, and arrange handover with the assigned courier.'));
      hero.append(actions,help);root.append(hero);
    }
    const p=panel(root,home?'Live offers':'Surplus food offers');
    const filters=el('div',undefined,'rb-filters');p.append(filters);
    const search=field(filters,'Search food or store','search');
    const category=select(filters,'Category',['ALL','BAKERY','MEALS','GROCERY','CAFE']);
    const diet=select(filters,'Diet',['ALL','VEGAN','VEGETARIAN','GLUTEN_FREE','HALAL','DAIRY_FREE']);
    const sort=select(filters,'Sort',['EXPIRY','DISCOUNT']);
    if(home) {
      for(const [label,input] of [['Category',category],['Diet',diet]]) {
        const group=el('div',undefined,'rb-pills');group.append(el('span',label+' '));
        input.parentElement.hidden=true;
        for(const option of input.options) {
          const b=button(option.textContent,()=>{
            input.value=option.value;input.dispatchEvent(new Event('change'));
          });
          b.setAttribute('aria-pressed',String(input.value===option.value));
          input.addEventListener('change',()=>b.setAttribute('aria-pressed',String(input.value===option.value)));
          group.append(b);
        }
        filters.append(group);
      }
    }
    const show=status(p), grid=el('div',undefined,'rb-grid');p.append(grid);
    let items=[], generation=0;
    function render() {
      const q=search.value.trim().toLocaleLowerCase();
      const off=i=>Number(i.originalPrice)>0?(i.originalPrice-i.discountedPrice)/i.originalPrice:0;
      const found=items.filter(i=>[i.title,i.store?.storeName,i.category,...(i.items||[]).map(x=>x.itemName||x.name)].some(v=>String(v||'').toLocaleLowerCase().includes(q)));
      found.sort((a,b)=>sort.value==='DISCOUNT'?off(b)-off(a):(Date.parse(a.deliveryEnd)||Infinity)-(Date.parse(b.deliveryEnd)||Infinity));
      grid.replaceChildren(...found.map(offerCard));show(found.length ? found.length+' available offer(s)' : 'No offers match these filters.');
    }
    async function load() {
      const current=++generation;show('Loading offers…');
      try {
        const data=await api('/listings?'+new URLSearchParams({category:category.value,dietaryPreference:diet.value}));
        if(current!==generation)return;items=Array.isArray(data)?data:[];render();
      } catch(e){if(current===generation){grid.replaceChildren();show(e.message,true);}}
    }
    search.addEventListener('input',render);sort.addEventListener('change',render);
    category.addEventListener('change',load);diet.addEventListener('change',load);load();
  }
  function orders(root) {
    const id=new URLSearchParams(location.search).get('listingId');
    if (id) {
      const p=panel(root,'Reserve an offer'),show=status(p);
      const form=el('form'),qty=field(form,'Bundles','number','1');qty.min='1';qty.step='1';qty.required=true;
      const submit=el('button','Place order');submit.type='submit';submit.disabled=true;form.append(submit);p.append(form);
      run(show,async()=>{
        const i=await api('/listings/'+encodeURIComponent(id));
        p.insertBefore(offerCard(i,false),form);submit.disabled=i.status!=='AVAILABLE'||i.availableListingQuantity<1;qty.max=String(i.availableListingQuantity);
        if(submit.disabled)show('This offer is no longer available.',true);
      });
      form.addEventListener('submit',e=>{e.preventDefault();run(show,async()=>{
        submit.disabled=true;
        try {
          const o=await api('/orders','POST',{listingId:id,quantity:Number(qty.value)});
          show('Order '+o.orderId+' · '+o.status+' · '+money(o.totalPrice));form.hidden=true;
          p.append(link('View orders','./ClaimOffer.html'));
        } finally {submit.disabled=false;}
      });});
    }
    const p=panel(root,'Orders and handover'),show=status(p),list=el('div',undefined,'rb-grid');p.append(list);
    const load=()=>run(show,async()=>{
      const rows=await api('/orders');list.replaceChildren();
      rows.forEach(o=>{const card=el('article',undefined,'rb-card');card.append(el('h3',o.orderId),
        el('span',o.status,'rb-badge'),el('p',o.quantity+' bundle(s) · '+money(o.totalPrice)),
        el('p','Pickup: '+date(o.deliveryEnd),'rb-muted'));list.append(card);});
      show(rows.length+' order(s)');
    });
    p.append(button('Refresh orders',load));load();
  }
  function merchant(root) {
    const p=panel(root,'Publish an itemized offer'),show=status(p),form=el('form');p.append(form);
    const store=select(form,'Approved store',[]),title=field(form,'Offer title'),category=select(form,'Category',['BAKERY','MEALS','GROCERY','CAFE']);
    title.required=true;
    const rows=el('div');form.append(el('h3','Items'),rows);
    function addRow() {
      const row=el('div',undefined,'rb-row');rows.append(row);
      const name=field(row,'Item name'),qty=field(row,'Quantity','number','1'),unit=field(row,'Unit','text','piece'),allergens=field(row,'Allergens (comma separated)');
      name.required=true;qty.min='1';qty.step='1';qty.required=true;unit.required=true;
      row.append(button('Remove',()=>{if(rows.children.length>1)row.remove();}));
      row.read=()=>({itemName:name.value.trim(),quantity:Number(qty.value),unit:unit.value.trim(),
        allergens:allergens.value.split(',').map(x=>x.trim()).filter(Boolean)});
    }
    addRow();form.append(button('Add item',addRow));
    const original=field(form,'Original price (₺)','number'),price=field(form,'Discounted price (₺)','number'),stock=field(form,'Available bundles','number','1');
    [original,price].forEach(x=>{x.min='0.01';x.step='0.01';x.required=true;});stock.min='1';stock.step='1';stock.required=true;
    const start=field(form,'Delivery start','datetime-local'),end=field(form,'Delivery end','datetime-local');
    start.required=end.required=true;
    const dietWrap=el('fieldset');dietWrap.append(el('legend','Dietary preferences'));form.append(dietWrap);
    const diets=['VEGAN','VEGETARIAN','GLUTEN_FREE','HALAL','DAIRY_FREE'].map(v=>{const i=field(dietWrap,v.replaceAll('_',' '),'checkbox');i.value=v;return i;});
    const hygiene=field(form,'I confirm the food hygiene statement','checkbox');hygiene.required=true;
    const submit=el('button','Publish offer');submit.type='submit';form.append(submit);
    async function stores() {
      const data=await api('/admin/stores');store.replaceChildren();
      data.filter(s=>s.isApproved).forEach(s=>{const o=el('option',s.storeName);o.value=s.storeId;store.append(o);});
      submit.disabled=!store.value;if(!store.value)show('No approved stores available.',true);
    }
    submit.disabled=true;
    form.addEventListener('submit',e=>{e.preventDefault();run(show,async()=>{
      const items=[...rows.children].map(r=>r.read());
      if(!store.value||items.some(i=>!i.itemName||!i.unit||!Number.isInteger(i.quantity)||i.quantity<1))throw Error('Enter a store and valid items.');
      if(Number(price.value)>Number(original.value))throw Error('Discounted price cannot exceed the original price.');
      if(new Date(end.value)<=new Date(start.value))throw Error('Delivery end must follow delivery start.');
      submit.disabled=true;
      try {
        const result=await api('/listings','POST',{storeId:store.value,title:title.value.trim(),category:category.value,items,
          originalPrice:Number(original.value),discountedPrice:Number(price.value),availableListingQuantity:Number(stock.value),
          deliveryStart:new Date(start.value).toISOString(),deliveryEnd:new Date(end.value).toISOString(),
          dietaryPreferences:diets.filter(i=>i.checked).map(i=>i.value)});
        show('Published '+result.listingId);
      } finally {submit.disabled=false;}
    });});
    const incoming=panel(root,'Incoming orders'),notify=status(incoming),list=el('div',undefined,'rb-grid');incoming.append(list);
    const load=()=>run(notify,async()=>{
      if(!store.value){list.replaceChildren();return;}
      const data=await api('/orders?'+new URLSearchParams({storeId:store.value}));list.replaceChildren();
      data.forEach(o=>{
        const card=el('article',undefined,'rb-card');card.append(el('h3',o.orderId),el('span',o.status,'rb-badge'));
        const next=o.status==='PLACED'?'PREPARING':o.status==='PREPARING'?'READY_FOR_COURIER':null;
        if(next)card.append(button('Mark '+next,()=>run(notify,async()=>{
          await api('/orders/'+encodeURIComponent(o.orderId)+'/status','PATCH',{status:next});await load();
        })));
        if(o.status==='READY_FOR_COURIER')card.append(button('Claim for demo courier',()=>run(notify,async()=>{
          await api('/deliveries/'+encodeURIComponent(o.orderId)+'/claim','POST',{courierId:'CUR-01'});await load();
        })));
        list.append(card);
      });notify(data.length+' order(s)');
    });
    incoming.append(button('Refresh incoming orders',load));store.addEventListener('change',load);
    run(notify,async()=>{await stores();await load();});
  }
  function admin(root) {
    const p=panel(root,'Store governance'),show=status(p),wrap=el('div',undefined,'rb-scroll');p.append(wrap);
    const table=el('table');wrap.append(table);
    const load=()=>run(show,async()=>{
      const stores=await api('/admin/stores');table.replaceChildren();
      const head=el('tr');['Store','Category','Address','Status','Actions'].forEach(t=>head.append(el('th',t)));table.append(head);
      stores.forEach(s=>{
        const row=el('tr');[s.storeName,s.category,s.address,s.isApproved?'Approved':'Pending'].forEach(v=>row.append(el('td',v||'—')));
        const actions=el('td');
        const change=approved=>run(show,async()=>{
          await api('/admin/stores/'+encodeURIComponent(s.storeId)+'/approve','PATCH',{isApproved:approved},{'x-role':'ADMIN'});
          await load();show('Store updated: '+s.storeName);
        });
        const approve=button('Approve',()=>change(true)),suspend=button('Suspend',()=>change(false));
        approve.disabled=!!s.isApproved;suspend.disabled=!s.isApproved;
        actions.append(approve,suspend);row.append(actions);table.append(row);
      });show(stores.length+' store(s)');
    });
    p.append(button('Refresh stores',load));load();
    const impact=panel(root,'Platform impact'),feedback=status(impact),metrics=el('div',undefined,'rb-grid');impact.append(metrics);
    const refresh=()=>run(feedback,async()=>{
      const m=await api('/metrics/food-waste');metrics.replaceChildren();
      [['Delivered orders',m.totalDeliveredOrders],['Food rescued (kg)',m.totalRescuedWeightKg],['CO₂ prevented (kg)',m.co2EmissionsPreventedKg]].forEach(([label,value])=>{
        const c=el('article',undefined,'rb-card');c.append(el('h3',label),el('strong',String(value??0)));metrics.append(c);
      });feedback('');
    });
    impact.append(button('Refresh impact',refresh));refresh();
  }
  document.addEventListener('DOMContentLoaded',()=>{
    const root=el('main',undefined,'rb-ui'),nav=el('nav');nav.setAttribute('aria-label','RescueBite navigation');
    pages.forEach(([file,label])=>{const a=link(label,'./'+file);if(file===page)a.setAttribute('aria-current','page');nav.append(a);});
    const css=document.querySelector('link[href*="panels.css"]');
    if(css)document.head.append(css);
    root.append(nav);document.body.replaceChildren(root);
    if(page==='Home.html'||page==='OfferList.html')browse(root,page==='Home.html');
    if(page==='ClaimOffer.html')orders(root);
    if(page==='CreateOffer.html')merchant(root);
    if(page==='AdminPanel.html')admin(root);
  });
})();
