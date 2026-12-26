(() => { const API='/v1'; const el=(tag,text)=>{const n=document.createElement(tag);if(text)n.textContent=text;return n}; const get=async path=>{const r=await fetch(API+path);const d=await r.json().catch(()=>({}));if(!r.ok)throw Error(d.detail||d.title||'HTTP '+r.status);return d}; document.addEventListener('DOMContentLoaded',()=>{const bar=el('div','RescueBite API: connecting…');bar.setAttribute('role','status');bar.style.cssText='padding:10px 16px;margin:12px auto;max-width:1100px;border-radius:8px;background:#eef7ee;color:#245b35;font:14px system-ui';document.body.prepend(bar);fetch('/health').then(r=>{if(!r.ok)throw Error('Health check failed');return r.json()}).then(d=>bar.textContent='API connected · '+(d.listings??0)+' listings · '+(d.orders??0)+' orders').catch(e=>{bar.textContent='API unavailable: '+e.message;bar.style.background='#fff0ef'}); const grid=document.querySelector('.offers-grid');if(grid){const panel=el('section');panel.style.cssText='max-width:1100px;margin:18px auto;padding:0 12px;font:14px system-ui';const search=el('input');search.placeholder='Search food or store';const cat=el('select');[['ALL','All categories'],['BAKERY','Bakery'],['MEALS','Meals'],['GROCERY','Grocery'],['CAFE','Cafe']].forEach(([v,l])=>{const o=el('option',l);o.value=v;cat.append(o)});const diet=el('select');[['ALL','Any diet'],['VEGAN','Vegan'],['VEGETARIAN','Vegetarian'],['GLUTEN_FREE','Gluten free'],['HALAL','Halal'],['DAIRY_FREE','Dairy free']].forEach(([v,l])=>{const o=el('option',l);o.value=v;diet.append(o)});[search,cat,diet].forEach(x=>{x.style.cssText='padding:9px;margin:0 8px 10px 0;border:1px solid #bbb;border-radius:6px';panel.append(x)});const msg=el('p','Loading available food…');msg.setAttribute('role','status');panel.append(msg);const cards=el('div');cards.style.cssText='display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px';panel.append(cards);grid.before(panel);grid.hidden=true;let items=[];const draw=()=>{cards.replaceChildren();const q=search.value.toLowerCase();const found=items.filter(i=>[i.name,i.title,i.itemName,i.store?.name].some(v=>String(v||'').toLowerCase().includes(q)));found.forEach(i=>{const c=el('article');c.style.cssText='padding:16px;border:1px solid #ddd;border-radius:10px;background:#fff;color:#222';c.append(el('h3',i.name||i.title||i.itemName||'Surplus food'),el('p',i.store?.name||'Local store'),el('p',(i.category||'—')+' · '+(i.availableListingQuantity??0)+' available'),el('p',(i.dietaryPreferences||[]).join(', ')||'Diet details unavailable'),el('strong',i.discountedPrice??i.price??i.pricePerUnit??'Price shown at pickup'));const a=el('a','View offer');a.href='/ui/ClaimOffer.html?listingId='+encodeURIComponent(i.listingId||i.id||'');a.style.cssText='display:inline-block;margin-top:12px;color:#176b42;font-weight:600';c.append(a);cards.append(c)});msg.textContent=found.length?found.length+' available offer(s)':'No available offers match these filters.'};const load=async()=>{msg.textContent='Loading available food…';try{const p=new URLSearchParams({category:cat.value,dietaryPreference:diet.value});const d=await get('/listings?'+p);items=Array.isArray(d)?d:(d.items||[]);draw()}catch(e){msg.textContent='Listings could not be loaded: '+e.message}};[search].forEach(x=>x.addEventListener('input',draw));[cat,diet].forEach(x=>x.addEventListener('change',load));load()} if(location.pathname.toLowerCase().includes('claimoffer')){const p=el('section');p.style.cssText='max-width:900px;margin:22px auto;padding:18px;border:1px solid #ddd;border-radius:10px;font:14px system-ui';p.append(el('h2','Check your order status'));const f=el('form'),input=el('input');input.placeholder='Order ID';input.required=true;input.value=new URLSearchParams(location.search).get('orderId')||'';const b=el('button','Find order');b.type='submit';f.append(input,b);const out=el('p','Enter an order ID to see the latest status.');out.setAttribute('role','status');p.append(f,out);document.body.prepend(p);f.addEventListener('submit',async e=>{e.preventDefault();out.textContent='Loading order…';try{const d=await get('/orders/'+encodeURIComponent(input.value.trim()));out.textContent='Order '+(d.orderId||input.value)+' · '+(d.status||'Unknown')+' · quantity '+(d.quantity??'—')}catch(err){out.textContent='Order status unavailable: '+err.message}});if(input.value)f.requestSubmit()}}) })();

// Sprint 3 workflow forms
(() => {
  const make = (tag, text) => {
    const node = document.createElement(tag);
    if (text !== undefined) node.textContent = text;
    return node;
  };
  async function api(path, method = 'GET', body) {
    const response = await fetch('/v1' + path, {
      method, credentials: 'same-origin',
      headers: body ? {'Content-Type': 'application/json'} : {},
      body: body ? JSON.stringify(body) : undefined
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const detail = typeof data.detail === 'string' ? data.detail : data.title || 'Request failed';
      throw new Error(response.status + ' ' + (data.code ? data.code + ': ' : '') + detail);
    }
    return data;
  }
  function field(label, type = 'text') {
    const wrap = make('label', label + ' ');
    const input = make('input');
    input.type = type;
    input.className = 'form-input';
    wrap.append(input);
    return [wrap, input];
  }
  function feedback(parent) {
    const out = make('p');
    out.setAttribute('role', 'status');
    out.style.cssText = 'margin:12px 0;padding:8px;white-space:pre-wrap';
    parent.append(out);
    return (message, error = false) => {
      out.textContent = message;
      out.style.color = error ? '#b91c1c' : '#065f46';
    };
  }
  function createOffer() {
    const card = document.querySelector('.form-card');
    if (!card) return;
    const groups = [...card.querySelectorAll('.form-group')];
    const group = label => groups.find(g => g.querySelector('.form-label')?.textContent.includes(label));
    const input = label => group(label)?.querySelector('input, select');
    const [storeLabel, store] = field('Store ID');
    store.placeholder = 'STR-34-KADIKOY';
    card.querySelector('.form-head').after(storeLabel);
    const category = input('Store Food Category');
    category.replaceChildren(...['BAKERY','MEALS','GROCERY','CAFE'].map(value => {
      const option = make('option', value); option.value = value; return option;
    }));
    const rows = card.querySelector('.item-table-box');
    const add = card.querySelector('.btn-add-item');
    add.type = 'button';
    add.addEventListener('click', () => {
      const template = rows.querySelector('.item-row');
      const row = template ? template.cloneNode(true) : make('div');
      row.className = 'item-row';
      row.querySelectorAll('input').forEach(i => i.value = '');
      if (!template) {
        for (let n = 0; n < 3; n++) { const i = make('input'); i.className = 'form-input'; row.append(i); }
        row.append(make('button', '✕'));
      }
      rows.append(row);
    });
    rows.addEventListener('click', event => {
      const button = event.target.closest('.item-row button');
      if (button) { event.preventDefault(); button.closest('.item-row').remove(); }
    });
    const timeGroups = [...card.querySelectorAll('.grid-2')].at(-1).querySelectorAll('.form-group');
    timeGroups.forEach((g, index) => {
      g.querySelector('.form-label').textContent = index ? 'Delivery end' : 'Delivery start';
      const i = g.querySelector('input'); i.type = 'datetime-local'; i.value = '';
    });
    const dietLabel = make('label', 'Dietary preferences ');
    const diet = make('select'); diet.multiple = true; diet.className = 'form-select';
    ['VEGAN','VEGETARIAN','GLUTEN_FREE','HALAL','DAIRY_FREE'].forEach(v => { const o=make('option',v); o.value=v; diet.append(o); });
    dietLabel.append(diet); card.querySelector('.compliance-box').before(dietLabel);
    const notify = feedback(card.querySelector('.form-actions'));
    const submit = card.querySelector('.btn-submit');
    submit.addEventListener('click', async () => {
      const items = [...rows.querySelectorAll('.item-row')].map(row => {
        const [name, quantity, description] = [...row.querySelectorAll('input')].map(i => i.value.trim());
        return {itemName:name, quantity:parseInt((quantity || '').replace(/^Qty:\s*/i,''),10), description:description || ''};
      }).filter(item => item.itemName);
      if (!store.value.trim() || !input('Offer Bundle Title').value.trim() || !items.length || items.some(i => !Number.isInteger(i.quantity) || i.quantity < 1)) {
        notify('Enter a store ID, title and at least one item with a positive quantity.', true); return;
      }
      if (!card.querySelector('.compliance-box input').checked) { notify('Confirm the hygiene statement before publishing.', true); return; }
      const originalPrice = Number(input('Original Total Price').value);
      const discountedPrice = Number(input('Surplus Rescue Price').value);
      const quantity = Number(input('Available Bundles').value);
      if (!(originalPrice > 0 && discountedPrice > 0 && discountedPrice <= originalPrice && Number.isInteger(quantity) && quantity > 0)) {
        notify('Enter valid prices and a positive stock quantity.', true); return;
      }
      const times = [...timeGroups].map(g => g.querySelector('input').value);
      if (times[0] && times[1] && new Date(times[1]) <= new Date(times[0])) { notify('Delivery end must follow delivery start.', true); return; }
      const allergens = [...card.querySelectorAll('.allergen-check input:checked')].map(i => i.parentElement.textContent.trim());
      const payload = {storeId:store.value.trim(), title:input('Offer Bundle Title').value.trim(), category:category.value,
        items, originalPrice, discountedPrice, availableListingQuantity:quantity,
        dietaryPreferences:[...diet.selectedOptions].map(o => o.value),
        description:allergens.length ? 'Declared allergens: ' + allergens.join(', ') : '',
        deliveryStart:times[0] ? new Date(times[0]).toISOString() : null,
        deliveryEnd:times[1] ? new Date(times[1]).toISOString() : null};
      submit.disabled = true; notify('Publishing…');
      try { const result=await api('/listings','POST',payload); notify('Published listing ' + result.listingId); }
      catch (e) { notify(e.message, true); }
      finally { submit.disabled = false; }
    });
  }
  function adminPanel() {
    const panel = document.querySelector('.panel-block');
    if (!panel) return;
    const table = panel.querySelector('table');
    if (table) table.hidden = true;
    const form = make('form');
    const [label, id] = field('Store ID'); id.required = true;
    const approve = make('button', 'Approve store'); approve.type = 'submit';
    const reject = make('button', 'Reject store'); reject.type = 'button';
    form.append(label, approve, reject); panel.append(form);
    const notify = feedback(form);
    async function update(isApproved) {
      if (!id.value.trim()) { notify('Enter a store ID.', true); return; }
      approve.disabled = reject.disabled = true;
      try { const result = await api('/admin/stores/' + encodeURIComponent(id.value.trim()) + '/approve','PATCH',{isApproved});
        notify((result.storeName || result.storeId) + (result.isApproved ? ' approved.' : ' rejected.')); }
      catch(e) { notify(e.message, true); }
      finally { approve.disabled = reject.disabled = false; }
    }
    form.addEventListener('submit', e => { e.preventDefault(); update(true); });
    reject.addEventListener('click', () => update(false));
  }
  function claimOffer() {
    const id = new URLSearchParams(location.search).get('listingId');
    if (!id) return;
    const panel = make('section');
    panel.style.cssText = 'max-width:900px;margin:20px auto;padding:18px;background:white;border:1px solid #ddd;border-radius:10px';
    const title = make('h2','Loading offer…'); panel.append(title);
    const details = make('p'); panel.append(details);
    const form = make('form');
    const [label, quantity] = field('Quantity','number'); quantity.min='1'; quantity.step='1'; quantity.value='1'; quantity.required=true;
    const submit = make('button','Place order'); submit.type='submit'; submit.disabled=true;
    form.append(label,submit); panel.append(form);
    const notify = feedback(panel);
    document.body.prepend(panel);
    api('/listings/' + encodeURIComponent(id)).then(listing => {
      title.textContent = listing.title || id;
      details.textContent = 'Price: ' + listing.discountedPrice + ' · Available: ' + listing.availableListingQuantity;
      quantity.max = String(listing.availableListingQuantity || 0);
      submit.disabled = listing.status !== 'AVAILABLE' || listing.availableListingQuantity < 1;
      if (submit.disabled) notify('This offer is no longer available.',true);
    }).catch(e => { title.textContent='Offer unavailable'; notify(e.message,true); });
    form.addEventListener('submit', async e => {
      e.preventDefault(); submit.disabled=true;
      try { const result=await api('/orders','POST',{listingId:id,quantity:Number(quantity.value)});
        notify('Order ' + result.orderId + ' · ' + result.status + ' · Total ' + result.totalPrice);
        const link=make('a','View order status'); link.href='/ui/ClaimOffer.html?orderId=' + encodeURIComponent(result.orderId); panel.append(link);
        form.hidden=true;
      } catch(err) { notify(err.message,true); submit.disabled=false; }
    });
  }
  document.addEventListener('DOMContentLoaded', () => {
    const page = location.pathname.split('/').pop().toLowerCase();
    if (page === 'createoffer.html') createOffer();
    if (page === 'adminpanel.html') adminPanel();
    if (page === 'claimoffer.html') claimOffer();
  });
})();


// Live offer list
(() => {
  document.addEventListener('DOMContentLoaded', () => {
    if (!location.pathname.toLowerCase().endsWith('/offerlist.html')) return;
    const stack = document.querySelector('.cards-stack');
    const sidebar = document.querySelector('.sidebar');
    const search = document.querySelector('.nav-search input');
    const sort = document.querySelector('.sort-dropdown');
    const heading = document.querySelector('.feed-title h2');
    const make = (tag, text) => { const e=document.createElement(tag); if (text !== undefined) e.textContent=text; return e; };
    sidebar.replaceChildren();
    function select(label, values) {
      const wrap=make('div'); wrap.className='filter-group'; wrap.append(make('h4',label));
      const input=make('select'); input.setAttribute('aria-label',label);
      values.forEach(v=>{const o=make('option',v.replaceAll('_',' '));o.value=v;input.append(o)});
      wrap.append(input); sidebar.append(wrap); return input;
    }
    const category=select('Category',['ALL','BAKERY','MEALS','GROCERY','CAFE']);
    const diet=select('Dietary preference',['ALL','VEGAN','VEGETARIAN','GLUTEN_FREE','HALAL','DAIRY_FREE']);
    const locationGroup=make('div'); locationGroup.className='filter-group'; locationGroup.append(make('h4','Location filter'));
    const coords=['Latitude','Longitude','Radius (km)'].map((name,i)=>{const label=make('label',name+' ');const input=make('input');input.type='number';input.step='any';input.placeholder=name; if(i===2)input.value='5';label.append(input);locationGroup.append(label);return input});
    sidebar.append(locationGroup);
    search.value=''; search.placeholder='Search food or store';
    sort.replaceChildren(...[['expiry','Soonest delivery end'],['discount','Highest discount']].map(([v,t])=>{const o=make('option',t);o.value=v;return o}));
    const map=document.querySelector('.map-sidebar'); if(map) map.hidden=true;
    const message=make('p','Loading available offers…');message.setAttribute('role','status');stack.before(message);
    let items=[];
    const discount=i=>i.originalPrice>0 ? (i.originalPrice-i.discountedPrice)/i.originalPrice : 0;
    function render() {
      const q=search.value.trim().toLowerCase();
      const found=items.filter(i=>[i.title,i.store?.storeName,i.category].some(v=>String(v||'').toLowerCase().includes(q)));
      found.sort((a,b)=>sort.value==='discount' ? discount(b)-discount(a) : (Date.parse(a.deliveryEnd)||Infinity)-(Date.parse(b.deliveryEnd)||Infinity));
      stack.replaceChildren(); heading.textContent='Surplus Food Offers ('+found.length+' Active)';
      message.textContent=found.length ? '' : 'No available offers match these filters.';
      found.forEach(i=>{
        const card=make('article');card.className='offer-item';
        const visual=make('div',Math.round(discount(i)*100)+'% OFF');visual.className='item-visual';
        const content=make('div');content.className='item-content';
        content.append(make('p',i.store?.storeName||'Local store'),make('h3',i.title||i.listingId));
        content.append(make('p',(i.items||[]).map(x=>x.quantity+' × '+x.itemName).join(', ')));
        content.append(make('p',(i.dietaryPreferences||[]).join(', ')));
        const action=make('div');action.className='item-action';action.append(make('p','₺'+i.discountedPrice),make('p',i.availableListingQuantity+' available'));
        const link=make('a','Reserve Offer');link.href='./ClaimOffer.html?listingId='+encodeURIComponent(i.listingId);link.className='btn-select';action.append(link);
        card.append(visual,content,action);stack.append(card);
      });
    }
    let generation=0;
    async function load() {
      const current=++generation;message.textContent='Loading available offers…';
      const params=new URLSearchParams({category:category.value,dietaryPreference:diet.value});
      if(coords[0].value)params.set('latitude',coords[0].value);
      if(coords[1].value)params.set('longitude',coords[1].value);
      if(coords[2].value)params.set('radiusKm',coords[2].value);
      try {const response=await fetch('/v1/listings?'+params);const data=await response.json();if(!response.ok)throw Error(data.detail||'HTTP '+response.status);if(current!==generation)return;items=Array.isArray(data)?data:[];render();}
      catch(e){if(current===generation){items=[];stack.replaceChildren();message.textContent='Could not load offers: '+e.message;}}
    }
    [category,diet,...coords].forEach(e=>e.addEventListener('change',load));
    search.addEventListener('input',render);sort.addEventListener('change',render);load();
  });
})();
