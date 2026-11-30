"""Import the layout-preserving text of EDVO V4/V5; no network verification."""
import re,json,sys
from pathlib import Path
from datetime import datetime
HEAD=r'^\s*([A-Z][A-Z0-9]*-\d+) \| ([^\n]+)\n'
def parse(text):
    text=re.sub(r'^\s*EDVO \|.*$|^\s*EDVO V[45] \|.*$','',text,flags=re.M).replace('\f','\n')
    matches=list(re.finditer(HEAD,text,re.M)); out={}
    for i,m in enumerate(matches):
        b=text[m.end():matches[i+1].start() if i+1<len(matches) else len(text)]
        if not re.search(r'Eligibility:|Inherited eligibility',b): continue
        def field(*names):
            for n in names:
                a=re.search(r'^\s*'+re.escape(n)+r':\s*(.*?)(?=\n\s*(?:[A-Z][^\n:]{0,55}:|https?://)|\n\s*\n|\Z)',b,re.M|re.S)
                if a:return ' '.join(a.group(1).split())
            return ''
        id,name=m.groups(); evidence=field('V5 evidence'); reason=field('Status and reason','Evidence status and reason','Reason'); inherited='Inherited eligibility' in b
        provider=field('Conducted by / source','Conducted by'); eligibility=field('Eligibility','Inherited eligibility (not verified)'); benefit=field('Benefits','Benefit / role','Inherited benefit (not verified)'); deadline=field('Deadline'); start=field('Start date','Start / notice'); application=field('Application / stage'); links=list(dict.fromkeys(re.findall(r'https?://[^\s]+',b)))
        verification='Partially verified' if evidence or (id.startswith('J-') and id!='J-10') else 'Unverified'
        if inherited or not evidence and not id.startswith('J-'):
            verification='Duplicate/overlap' if 'Alias / overlap' in reason else 'Historical' if reason.startswith('Historical') else 'Baseline information only'
        if id=='J-10':verification='Unverified'
        status='Unknown'
        if evidence:
            if 'window open' in evidence:status='Open'
            elif 'window closed' in evidence:status='Closed'
            elif 'pending' in evidence or 'not verified' in evidence:status='Not announced'
        if id=='J-01':status='Upcoming'
        def date(s):
            a=re.search(r'\b\d{1,2} [A-Za-z]+ 20\d\d\b',s)
            if a:
                for fmt in ('%d %B %Y','%d %b %Y'):
                    try:return datetime.strptime(a.group(),fmt).date().isoformat()
                    except ValueError:pass
            return None
        low=(name+' '+eligibility).lower(); title=name.lower()
        cat='Jobs' if id.startswith('J-') and id!='J-11' else 'Admissions' if re.search(r'admission|residential|hostel|kgbv|college seat',title) else 'Competitions' if re.search(r'olympiad|competition|award|exhibition|innovation|talent|quiz|vigyan',title) else 'Examinations' if re.search(r'jee|neet|exam|cet|aissee',title) else 'Learning' if re.search(r'textbook|course|learning|digital',title) else 'Financial assistance'
        # Unknown scope/provider is never interpreted as India-wide or private.
        scope='AP' if id.startswith('AP-') or id in {'J-09','J-10','J-11','V4-01','V3-03'} else 'India' if id.startswith(('CG-','PV-')) or id.startswith('J-') else 'Unknown'
        if id.startswith('PV-') and re.search(r'andhra pradesh|telangana|district|local',eligibility,re.I):scope='Unknown'
        kind='Government' if id.startswith(('AP-','CG-','J-')) else 'Unknown'
        if id=='V3-04' or 'hdfc' in title or 'tata capital' in title:kind='Private company'
        if id=='PV-03' or id=='PV-04':kind='NGO/Foundation'
        if id in {'V4-01','V3-03','V4-05','V4-06','V4-07'}:kind='Government'
        out[id]=dict(id=id,name=name.strip(),description=benefit,provider=provider,provider_type=kind,scope=scope,category=cat,eligibility=eligibility,benefits=benefit,application_status=status,verification_status=verification,deadline=date(deadline) if status in {'Open','Closed'} else None,deadline_note=deadline,start_date=date(start) if status in {'Open','Closed'} else None,start_note=start,application=application,reason=reason,source=links[0] if links else '',sources=links,last_verified='2026-11-27' if verification=='Partially verified' else None,evidence=evidence,stage='Unknown')
    return out
if __name__=='__main__':
    v4=parse(Path(sys.argv[1]).read_text()); v5=parse(Path(sys.argv[2]).read_text()); print(len(v4),len(v5)); 
    for k,r in v5.items():
        if k in v4 and not r["provider"]: r["provider"]=v4[k]["provider"]
    v4.update(v5)
    # Only explicit, curated stage tags are used for recommendations.
    tags={'AP-07':['School','Intermediate'],'AP-08':['School'],'AP-16':['Intermediate'],'AP-13':['School'],'CG-01':['School','Intermediate'],'CG-04':['School'],'CG-06':['School','Intermediate'],'CG-11':['Intermediate','Undergraduate','Postgraduate'],'CG-19':['School','Intermediate'],'CG-22':['Intermediate','Undergraduate'],'CG-24':['Intermediate'],'CG-21':['School'],'PV-03':['School','Intermediate'],'PV-04':['School','Intermediate'],'V3-03':['School'],'V3-04':['School','Intermediate','Undergraduate','Postgraduate'],'CG-27':['School'],'CG-28':['Intermediate','Undergraduate'],'V4-01':['School','Intermediate','Adult'],'J-11':['School','Intermediate','Diploma/ITI','Undergraduate','Postgraduate','Graduate','Adult']}
    for k,r in v4.items():
        if k in {'V3-04','V4-05','V4-06','V4-07','V4-04','V3-08'}: r['scope']='India'
        if k in {'V3-01','V3-02','V4-08'}: r['scope']='AP'
        if k in {'V3-01','V3-02','V3-08','V4-04','V3-05','V3-07'}: r['provider_type']='Government'
        if k in {'PV-06','PV-01'}: r['provider_type']='Private company'
        if k in {'PV-07','V4-08'}: r['provider_type']='NGO/Foundation'
        if k in {'CG-18','CG-07'}: r['provider_type']='University/Institution'
        r['stages']=tags.get(k,['Intermediate','Graduate','Adult'] if k.startswith('J-') and k!='J-11' else [])
        if k not in v5: r.update(verification_status='Baseline information only',application_status='Unknown',deadline=None,last_verified=None)
    Path(__file__).with_name('data').joinpath('opportunities.json').write_text(json.dumps(list(v4.values()),ensure_ascii=False,indent=2))
    print('Total',len(v4))
