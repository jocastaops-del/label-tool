import fs from 'node:fs';
const html=fs.readFileSync(new URL('./index.html',import.meta.url),'utf8');
const data=JSON.parse(fs.readFileSync(new URL('./specs.json',import.meta.url),'utf8'));
const match=html.match(/const SPECS=(\[[\s\S]*?\n\]);/);
if(!match) throw new Error('SPECS not found');
const specs=eval(match[1]);
const assert=(c,m)=>{if(!c)throw new Error(m)};
assert(specs.length===12,'expected 12 specs');
assert(JSON.stringify(specs)===JSON.stringify(data.specs),'embedded specs differ from specs.json');
assert(new Set(specs.map(s=>s.id)).size===12,'duplicate ids');
for(const s of specs){
 assert(s.ml+(s.cols-1)*s.px+s.w<=210.01,`${s.id} width overflow`);
 assert(s.mt+(s.rows-1)*s.py+s.h<=297.01,`${s.id} height overflow`);
 assert(s.uses.length>0,`${s.id} no uses`);
 assert(s.sourceUrl.startsWith('https://itemplus.plus.co.jp/'),`${s.id} source`);
 assert(s.lineupUrl.startsWith('https://bungu.plus.co.jp/'),`${s.id} lineup`);
 assert(s.checkedAt==='2026-12-15',`${s.id} checkedAt`);
 assert(s.productCode.startsWith('ME-'),`${s.id} productCode`);
}
for(const token of ['規格検索','配置プレビュー','印刷／PDF保存','@page{size:A4','CSV／改行貼り付け','印刷開始位置','出典確認日']) assert(html.includes(token),`missing ${token}`);
assert(!html.includes('サンプルデータ'),'sample data wording remains');
assert(html.includes('name="description"'),'meta description missing');
assert(!html.includes('外部公開されていません'),'stale unpublished claim in hub');
assert(!/fetch\(|XMLHttpRequest|sendBeacon/.test(html),'network sending code found');
assert(html.includes('href="labels/"'),'model hub link missing');
assert(html.includes('URLSearchParams(location.search).get("spec")'),'spec query selection missing');

const hub=fs.readFileSync(new URL('./labels/index.html',import.meta.url),'utf8');
const sitemap=fs.readFileSync(new URL('./sitemap.xml',import.meta.url),'utf8');
assert(hub.includes('全12規格'),'hub count missing');
assert(hub.includes('出典と免責'),'hub disclaimer missing');
assert((sitemap.match(/<url>/g)||[]).length===15,'sitemap must contain top, hub, FAQ, and 12 model pages');
assert(sitemap.includes('https://jocastaops-del.github.io/label-tool/'),'sitemap base missing');
for(const [name,text] of [['hub',hub],['sitemap',sitemap],['index',html]]){
 assert(!text.includes('example.invalid'),`${name} stale example.invalid base`);
 assert(!text.includes('noindex'),`${name} stale noindex`);
 assert(!text.includes('Draft only'),`${name} stale draft comment`);
}

for(const s of specs){
 const page=fs.readFileSync(new URL(`./labels/${s.id}/index.html`,import.meta.url),'utf8');
 for(const token of [`PLUS ${s.productCode}`,`${s.cols*s.rows}面`,`${s.w}×${s.h}mm`,'出典と免責','提携・推奨を意味しません',`../../?spec=${s.id}`,'href="../"','近い規格・同じ用途の型番',s.sourceUrl.replaceAll('&','&amp;'),s.lineupUrl,s.checkedAt]) assert(page.includes(token),`${s.id} page missing ${token}`);
 const related=[...page.matchAll(/href="\.\.\/(plus-me\d+)\/"/g)].map(m=>m[1]);
 assert(related.length===4,`${s.id} expected 4 related links`);
 assert(!related.includes(s.id),`${s.id} links to itself as related`);
 for(const id of related) assert(fs.existsSync(new URL(`./labels/${id}/index.html`,import.meta.url)),`${s.id} broken related link ${id}`);
 assert(hub.includes(`href="${s.id}/"`),`hub missing ${s.id}`);
 assert(sitemap.includes(`labels/${s.id}/`),`sitemap missing ${s.id}`);
 assert(!/fetch\(|XMLHttpRequest|sendBeacon/.test(page),`${s.id} network sending code found`);
 assert(!page.includes('外部公開されていません'),`${s.id} stale unpublished claim`);
 assert(!page.includes('example.invalid')&&!page.includes('noindex'),`${s.id} stale draft base/noindex`);
}
console.log(`PASS ${specs.length} source-checked specs; geometry, source metadata, UI tokens, no network-send code`);
const faq=fs.readFileSync(new URL('./faq/index.html',import.meta.url),'utf8');
for(const token of ['印刷がずれます','混同しやすい組','12面は2種','18面は2種','24面は2種','未収録の型番を推測で案内しません','提携・推奨を意味しません','FAQPage','href="../labels/"']) assert(faq.includes(token),`faq missing ${token}`);
assert(sitemap.includes('faq/'),'sitemap missing faq');
assert(hub.includes('href="../faq/"'),'hub missing faq link');
assert(html.includes('href="faq/"'),'index missing faq link');
assert(!/fetch\(|XMLHttpRequest|sendBeacon/.test(faq),'faq network sending code found');
assert(!faq.includes('example.invalid')&&!faq.includes('noindex'),'faq stale draft base/noindex');
console.log('PASS SEO hub + 12 model pages + FAQ; internal links, source/disclaimer, published sitemap');
