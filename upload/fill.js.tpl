const d = __DATA__;
function setv(id,v){const e=document.getElementById(id);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}
setv('creation_name',d.title); setv('creation_description',d.desc); setv('creation_details',d.det); setv('creation_flat_keywords',d.tags);
const ts=(id,v)=>{const e=document.getElementById(id); if(e.tomselect) e.tomselect.setValue(v); else {[...e.options].forEach(o=>o.selected=[].concat(v).includes(o.value)); e.dispatchEvent(new Event('change',{bubbles:true}));}};
ts('creation_category_id','31'); await new Promise(r=>setTimeout(r,1200)); ts('creation_sub_category_ids',[d.sub]); ts('creation_meta_tags',d.meta);
const ai=document.getElementById('creation_made_with_ai'); if(!ai.checked) ai.click();
document.activeElement.blur(); [document.getElementById('creation_name').value.slice(0,40), document.getElementById('creation_category_id').value, [...document.getElementById('creation_sub_category_ids').selectedOptions].map(o=>o.value)].join(' | ')
