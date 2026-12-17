const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {JSDOM}=require('jsdom');

const doc=fs.readFileSync(path.join(__dirname,'../catalogo/index.html'),'utf8');
const dom=new JSDOM(doc,{runScripts:'dangerously',url:'https://bonvimercat.com.ar/catalogo/'});
const el=id=>dom.window.document.getElementById(id);
const get=key=>dom.window.document.querySelector('[data-gift="'+key+'"]');
const amount=()=>parseInt(el('count').textContent.match(/^\d+/)?.[0]||0,10);
const catalog=JSON.parse(doc.match(/const products=(\[.*?\]);\s*(?=const aliases=)/s)[1]);

const version=JSON.parse(fs.readFileSync(path.join(__dirname,'../catalogo/version-l7.json'),'utf8'));
const audit=JSON.parse(fs.readFileSync(path.join(__dirname,'../scripts/catalog_gift_presentations.json'),'utf8'));
const actualBoxes=catalog.filter(p=>audit.estuches[p.codigo]).length;
assert.equal(catalog.length,version.publicables);
assert.ok(actualBoxes>0);
assert.match(el('count').textContent,/Buscá/);
assert.equal(el('results').children.length,0);
assert.equal(parseInt(el('giftEstuchesCount').textContent,10),actualBoxes);
const actualGifts=parseInt(el('giftRegalosCount').textContent,10);
assert.ok(actualGifts>=actualBoxes);

get('estuches').click();
assert.equal(amount(),actualBoxes);
assert.equal(get('estuches').getAttribute('aria-pressed'),'true');
assert.equal(el('results').children.length,Math.min(80,actualBoxes));
assert.ok(el('results').querySelector('.gift-note'));
assert.ok(el('results').textContent.includes('Precio bulto x'));
assert.ok(el('results').textContent.includes('Referencia por unidad:'));

el('search').value='CATENA';
el('search').dispatchEvent(new dom.window.Event('input',{bubbles:true}));
assert.ok(amount()<=16,'catena should search by name/brand only, not supplier family');
el('clear').click();
assert.equal(get('estuches').getAttribute('aria-pressed'),'false');
assert.equal(amount(),0);

get('regalos').click();
assert.equal(amount(),actualGifts);
assert.equal(el('results').children.length,80);
assert.equal(get('regalos').getAttribute('aria-pressed'),'true');
el('category').value='WHISKYS';
el('category').dispatchEvent(new dom.window.Event('input',{bubbles:true}));
assert.ok(amount()>0&&amount()<actualGifts);
el('range').value='HASTA $10.000';
el('range').dispatchEvent(new dom.window.Event('input',{bubbles:true}));
assert.ok(amount()>=0&&amount()<actualGifts);
el('clear').click();
assert.equal(get('regalos').getAttribute('aria-pressed'),'false');
assert.equal(amount(),0);
console.log('OK: botones 47/545, notas, búsqueda Catena, categorías, precios, paginación y limpiar.');
