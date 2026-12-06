"""Separately authored synthetic challenge cases, not a clinical benchmark."""
import copy,json
from pathlib import Path
from checker import check
BASE=json.loads(Path(__file__).with_name('fixtures').joinpath('clean.json').read_text())
def build():
 cases=[]
 def add(name,edit,expected):
  d=copy.deepcopy(BASE);edit(d);cases.append((name,d,set(expected)))
 add('Whitespace author',lambda d:d.update(author='   '),['REQUIRED'])
 add('Nontext record id',lambda d:d.update(record_id=[]),['METADATA_TYPE'])
 add('Unsupported array category',lambda d:d['items'][0].update(category=[]),['CATEGORY','CATEGORY_ABSENT'])
 add('Array state',lambda d:d['items'][1].update(state=[]),['STATE'])
 add('Array source reference',lambda d:d['items'][2].update(source_id=[]),['EVIDENCE_MISSING'])
 add('Numeric source text',lambda d:d['sources'][0].update(text=99),['SOURCE_TEXT','QUOTE_MISMATCH'])
 add('Unknown carries asserted value',lambda d:d['items'][1].update(value='A drug assertion'),['STATE_VALUE_CONFLICT'])
 add('Not recorded carries asserted value',lambda d:d['items'][0].update(value='none'),['STATE_VALUE_CONFLICT'])
 add('Empty evidence quote',lambda d:d['items'][2].update(quote='  '),['QUOTE_MISMATCH'])
 add('Source id blank',lambda d:d['sources'][0].update(id=' '),['SOURCE_ID','EVIDENCE_MISSING'])
 add('Invalid due date',lambda d:d['items'][2].update(due_at='2026-02-30T10:00:00Z'),['DUE_TIME'])
 add('Timezone offset same instant',lambda d:d['items'][2].update(due_at='2026-11-07T17:00:00+08:00'),[])
 add('Explicit unknown stays unknown',lambda d:None,[])
 add('HTML-shaped quote treated as data',lambda d:(d['sources'][0].update(text='<script>alert(1)</script>'),d['items'][2].update(quote='<script>alert(1)</script>')),[])
 add('Unrelated exact quote accepted structurally',lambda d:d['items'][2].update(value='Unsupported clinical assertion'),[])
 add('Composite provenance/time fault',lambda d:d['items'][2].update(source_id='none',due_at='2026-11-06T01:00:00Z',owner=''),['EVIDENCE_MISSING','DUE_BEFORE_HANDOFF','OWNER_MISSING'])
 return cases
if __name__=='__main__':
 import sys
 out=[]
 for name,d,expected in build():
  try:
   r=check(d);codes={i['code'] for i in r['issues']};ok=(codes==expected);out.append(dict(case=name,expected=sorted(expected),actual=sorted(codes),pass_case=ok))
  except Exception as e:out.append(dict(case=name,expected=sorted(expected),error=type(e).__name__,pass_case=False))
 result=dict(label='Separately authored synthetic adversarial checks; not an external or clinical benchmark',passed=sum(x['pass_case'] for x in out),total=len(out),cases=out)
 Path(sys.argv[1] if len(sys.argv)>1 else 'outputs/adversarial-results.json').write_text(json.dumps(result,indent=2))
 print(result['passed'],'/',result['total'])
