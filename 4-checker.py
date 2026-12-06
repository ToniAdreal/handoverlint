"""Synthetic handoff completeness checker. No clinical decision support."""
from datetime import datetime
import hashlib,json
REQUIRED=('record_id','patient_alias','author','created_at','sources','items')
CATEGORIES={'allergies','medications','pending_actions'}
def stamp(s):
    d=datetime.fromisoformat(s.replace('Z','+00:00'))
    if d.tzinfo is None: raise ValueError('timezone required')
    return d

def check(doc):
    issues=[]
    def add(code,path,detail): issues.append(dict(code=code,path=path,detail=detail))
    if not isinstance(doc,dict): return {'status':'needs_review','issues':[dict(code='DOCUMENT_TYPE',path='$',detail='Expected object')],'checked_items':0}
    for key in REQUIRED:
        if key not in doc or doc[key] in ('',None) or (isinstance(doc[key],str) and not doc[key].strip()):add('REQUIRED',key,'Required field absent')
    for key in ('record_id','patient_alias','author'):
        if key in doc and not isinstance(doc[key],str):add('METADATA_TYPE',key,'Expected non-empty text')
    created=None
    try: created=stamp(doc.get('created_at',''))
    except (ValueError,TypeError,AttributeError):add('TIMESTAMP','created_at','Timezone-aware ISO timestamp required')
    sources=doc.get('sources',[])
    if not isinstance(sources,list):add('SCHEMA','sources','Expected list');sources=[]
    known={};seen=set()
    for i,s in enumerate(sources):
        p=f'sources[{i}]'
        if not isinstance(s,dict):add('SCHEMA',p,'Expected object');continue
        sid=s.get('id')
        if not isinstance(sid,str) or not sid.strip():add('SOURCE_ID',p,'Non-empty source id required');continue
        if sid in known:add('DUPLICATE_SOURCE',p,sid)
        known[sid]=s
        if not isinstance(s.get('text'),str) or not s['text'].strip():add('SOURCE_TEXT',p,'Source text missing')
    items=doc.get('items',[])
    if not isinstance(items,list):add('SCHEMA','items','Expected list');items=[]
    covered=set()
    for i,item in enumerate(items):
        p=f'items[{i}]'
        if not isinstance(item,dict):add('SCHEMA',p,'Expected object');continue
        iid=item.get('id')
        if not isinstance(iid,str) or not iid.strip():add('ITEM_ID',p,'Non-empty item id required')
        elif iid in seen:add('DUPLICATE_ITEM',p,iid)
        else:seen.add(iid)
        cat=item.get('category')
        if not isinstance(cat,str) or cat not in CATEGORIES:add('CATEGORY',p,'Unsupported category')
        else:covered.add(cat)
        if not isinstance(item.get('state'),str) or item.get('state') not in {'documented','unknown','not_recorded'}:add('STATE',p,'Explicit documented/unknown/not_recorded state required')
        if item.get('state') in ('unknown','not_recorded') and item.get('value') not in ('',None):add('STATE_VALUE_CONFLICT',p,'Unknown/not-recorded item carries an asserted value; human review needed')
        if item.get('state')=='documented':
            value=item.get('value')
            if value in ('',None):add('VALUE',p,'Documented item has no value')
            sid=item.get('source_id');src=known.get(sid) if isinstance(sid,str) else None
            if not src:add('EVIDENCE_MISSING',p,'Referenced source not found')
            elif not isinstance(item.get('quote'),str) or not item['quote'].strip() or not isinstance(src.get('text'),str) or item['quote'] not in src.get('text',''):
                add('QUOTE_MISMATCH',p,'Exact supporting quote absent; clinical entailment not assessed')
            if isinstance(value,(int,float)) and (isinstance(value,bool) or not item.get('unit')):add('UNIT_REQUIRED',p,'Numeric value requires unit')
        if cat=='pending_actions' and item.get('state')=='documented':
            if not item.get('owner'):add('OWNER_MISSING',p,'Pending action has no owner')
            try:
                due=stamp(item.get('due_at',''))
                if created and due<created:add('DUE_BEFORE_HANDOFF',p,'Due time precedes handoff timestamp')
            except (ValueError,TypeError,AttributeError):add('DUE_TIME',p,'Timezone-aware due timestamp required')
    for category in sorted(CATEGORIES-covered):add('CATEGORY_ABSENT',category,'Record explicitly as unknown/not_recorded if unavailable')
    return dict(status='needs_review' if issues else 'structural_checks_passed',issues=issues,checked_items=len(items),input_sha256=hashlib.sha256(json.dumps(doc,sort_keys=True,ensure_ascii=False).encode()).hexdigest(),limits='Synthetic demo. Structural checks only. Exact quote is not proof of clinical correctness. Human review required.')
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output');a=p.parse_args()
    r=check(json.load(open(a.input)));out=json.dumps(r,indent=2)
    if a.output:open(a.output,'w').write(out+'\n')
    else:print(out)
