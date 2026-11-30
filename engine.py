"""Evidence-bound retrieval and conversational discovery. No external model required."""
import json,re
from datetime import date,datetime,timezone,timedelta
from pathlib import Path
DATA=json.loads(Path(__file__).with_name('data').joinpath('opportunities.json').read_text(encoding='utf-8'))
STAGES=['School','Intermediate','Diploma/ITI','Undergraduate','Postgraduate','Graduate','Adult']
LOCATIONS=['AP','TS','India']
TOPICS={'coding':['coding','computer','technology','engineering','innovation','science','programming','hackathon','python','java','javascript','c++','cpp','html','css','sql','software','developer','web development','data structures'], 'science':['science','research','physics','biology','chemistry','innovation','olympiad'], 'financial':['scholarship','financial','income','fee','funding','assistance'], 'career':['job','career','recruitment','employment','apprentice','internship'], 'admissions':['admission','college','university','entrance','exam','degree'], 'arts':['art','painting','essay','poetry','culture'], 'math':['math','mathematics','olympiad'], 'exams':['exam','examination','entrance','competitive','neet','jee','cuet','eapcet','upsc','ssc'], 'jobs':['job','jobs','recruitment','vacancy','employment','career'], 'internships':['internship','intern','training','apprenticeship'], 'courses':['course','courses','learn','learning','skill','skills','certification','swayam','nptel'], 'schemes':['scheme','schemes','government','welfare','benefit','support'], 'competitions':['competition','competitions','contest','olympiad','hackathon']}
TRUSTED={'Officially verified','Partially verified'}

DISTRICT_PROFILES={'AP':True,'TS':True}
def inferred_stages(r):
    explicit=r.get('stages') or []
    if explicit:return explicit
    text=' '.join(str(r.get(k,'')) for k in ('name','description','eligibility','benefits')).lower()
    out=set()
    if re.search(r'\b(class vi|class vii|class viii|class ix|class x|class 6|class 7|class 8|class 9|class 10|pre-matric|pre matric|school student|school students)\b',text):out.add('School')
    if re.search(r'\b(class xi|class xii|class 11|class 12|intermediate|10\+2|junior college|post-matric|post matric)\b',text):out.add('Intermediate')
    if any(x in r.get('id','') for x in ('CG-25','CG-26')) or any(x in r.get('name','').lower() for x in ('neet ug','cuet ug','eapcet','jee main')):
        out.discard('Undergraduate');out.add('Intermediate')
    elif re.search(r'\b(undergraduate|under graduate|degree course|b\.tech|btech|b\.e\.|b\.sc|b\.com|bba|bca|college and university students|technical degree|college student|university student)\b',text):out.add('Undergraduate')
    if re.search(r'\b(postgraduate|post graduate|master degree|masters|pg students)\b',text):out.add('Postgraduate')
    if re.search(r'\b(graduate|graduation|degree holders|bachelor degree)\b',text) and 'undergraduate' not in text:out.add('Graduate')
    if r.get('id','').startswith('PORTAL-') and not out:out.update(['School','Intermediate','Diploma/ITI','Undergraduate','Postgraduate','Graduate','Adult'])
    return sorted(out)

def eligibility_check(r,p,stage):
    text=' '.join(str(r.get(k,'')) for k in ('name','description','eligibility')).lower()
    if stage and stage not in inferred_stages(r):return 'Not a match: education level is outside the stated scope'
    c=r.get('criteria') or {}; notes=[]
    category=str(p.get('category','')).strip()
    if c.get('nationality')=='Indian':
        if p.get('nationality')=='No': return 'Not a match: this opportunity requires Indian nationality'
        if p.get('nationality')!='Yes': notes.append('confirm Indian nationality')
    if c.get('categories'):
        if category and category not in c['categories']:
            return 'Not a match: selected category is not listed in the recorded scheme criteria'
        if not category:notes.append('confirm social category')
    if c.get('girl_student') is True:
        if p.get('girl_student')=='No':return 'Not a match: this scholarship is for girl students'
        if p.get('girl_student')!='Yes':notes.append('confirm girl-student criterion')
    if c.get('disability') is True:
        if p.get('disability')=='No':return 'Not a match: scheme requires disability eligibility'
        if p.get('disability')!='Yes':notes.append('confirm benchmark-disability criterion and certificate')
    if c.get('pm_usp_csss'):
        year=str(p.get('class_year',''))
        mode=c.get('pm_usp_mode','fresh')
        if mode=='fresh':
            if year!='1st year degree': return 'Not a match: fresh PM-USP CSSS is only for students entering the first year of a degree'
            if p.get('xii_pass_year') and p.get('xii_pass_year')!='2025-26':
                return 'Not a match: fresh applications require Class XII completion in 2025-26 for AY 2026-27'
            if not p.get('xii_pass_year'): notes.append('confirm Class XII passing year (must be 2025-26 for fresh AY 2026-27)')
            if p.get('xii_percentile')=='No': return 'Not a match: fresh applicants must be in the relevant Board/stream Top 20th percentile'
            if p.get('xii_percentile')!='Yes': notes.append('confirm inclusion in the relevant Board/stream Top 20th percentile list')
            if p.get('regular_course')=='No': return 'Not a match: fresh applicants must pursue a regular (not distance/correspondence) degree'
            if p.get('regular_course')!='Yes': notes.append('confirm regular full-time degree mode')
            if p.get('xii_gap')=='Yes': return 'Not a match: fresh applicants with a gap after Class XII are not eligible'
            if p.get('xii_gap')!='No': notes.append('confirm there was no gap after Class XII')
            if p.get('other_scholarship')=='Yes': return 'Not a match: PM-USP CSSS does not permit another scholarship or fee reimbursement'
            if p.get('other_scholarship')!='No': notes.append('confirm no other scholarship or fee reimbursement')
        else:
            if year=='1st year degree' or not year: return 'Not a match: PM-USP renewal applies to continuing degree-year students, not fresh first-year applicants'
            if p.get('pm_usp_awardee')!='Yes': return 'Not a match: PM-USP renewal is only for students previously selected for this scholarship'
            if p.get('renewal_marks')=='No': return 'Not a match: renewal requires at least 50% marks'
            if p.get('renewal_marks')!='Yes': notes.append('confirm at least 50% marks for renewal')
            if p.get('attendance_75')=='No': return 'Not a match: renewal requires at least 75% attendance'
            if p.get('attendance_75')!='Yes': notes.append('confirm at least 75% attendance for renewal')
            if p.get('other_scholarship')=='Yes': return 'Not a match: another scholarship/fee reimbursement is not permitted'
            if p.get('other_scholarship')!='No': notes.append('confirm no other scholarship or fee reimbursement')
    if c.get('min_previous_marks'):
        if p.get('previous_marks_55')=='No': return 'Not a match: previous qualifying examination marks are below 55%'
        if p.get('previous_marks_55')!='Yes': notes.append('confirm at least 55% in the previous qualifying examination')
    if c.get('max_income'):
        bands={'Below ₹1 lakh':(0,100000),'₹1–2.5 lakh':(100000,250000),'₹2.5–5 lakh':(250000,500000),'₹5–8 lakh':(500000,800000),'Above ₹8 lakh':(800000,None)}
        band=bands.get(str(p.get('income','')))
        if not band:notes.append('confirm annual family income against ₹{:,.0f} ceiling'.format(c['max_income']))
        elif band[0]>c['max_income']:return 'Not a match: selected income range is above the recorded scheme ceiling'
        elif band[1] is None or band[1]>c['max_income']:notes.append('income range overlaps the ceiling; exact income is needed')
    institution_type=p.get('institution_type') or p.get('institution')
    if institution_type and institution_type in c.get('excluded_institution_types',[]):
        return 'Not a match: institution type is excluded by the recorded rule'
    if c.get('institution_requirement'):
        notes.append('confirm '+c['institution_requirement'])
    if c.get('academic_requirement'):
        notes.append('confirm '+c['academic_requirement'])
    if c.get('attendance_min_percent'):
        notes.append('confirm minimum attendance of {}%'.format(c['attendance_min_percent']))
    if p.get('course'):notes.append('confirm exact course and year')
    if p.get('institution'):notes.append('confirm institution affiliation/approval and admission quota')
    if r.get('verification_status') not in TRUSTED:return 'Not currently recommended: source verification is insufficient'
    return 'Potential match — ' + '; '.join(dict.fromkeys(notes)) if notes else 'Potential match — verify the exact age, category, income, course and institution rules in the official notice'

def today():return datetime.now(timezone(timedelta(hours=5,minutes=30))).date()
def status(r,now=None):
    now=now or today(); s=r['application_status']
    if r['verification_status'] not in TRUSTED:return 'Unknown'
    if r.get('deadline') and date.fromisoformat(r['deadline'])<now:return 'Closed'
    if s=='Open' and not r.get('deadline'):return 'Unknown'
    if r.get('start_date') and date.fromisoformat(r['start_date'])>now:return 'Upcoming'
    if s=='Upcoming' and r['id']=='J-01' and now>=date(2026,12,2):return 'Unknown'
    return s

def tokens(s):return set(re.findall(r'[a-z0-9]+',str(s).lower()))
def expand(s):
    t=tokens(s)-{'school','telangana','andhra','pradesh','india','ts','ap','i','am','in','the','a','and','want','interested','class','student','studying'}; more=set(t)
    for key,words in TOPICS.items():
        if t.intersection(words+[key]):more.update(words)
    return more

def search(profile=None,filters=None,now=None):
    p=profile or {}; f=filters or {}; rows=[]
    for r in DATA:
        loc=p.get('location'); scope=f.get('scope')
        if loc in ('AP','TS') and r['scope'] not in (loc,'India'):continue
        if loc=='India' and r['scope']!='India':continue
        if scope and r['scope']!=scope:continue
        if f.get('provider') and r['provider_type']!=f['provider']:continue
        if f.get('category') and r['category']!=f['category']:continue
        stage=f.get('stage') or p.get('stage')
        eligible_stages=inferred_stages(r)
        if stage and stage not in eligible_stages:continue
        if not f.get('archive') and r['verification_status'] not in TRUSTED:continue
        current=status(r,now)
        if f.get('status') and current!=f['status']:continue
        body=' '.join(str(r.get(k,'')) for k in ['name','category','description','eligibility','provider'])
        q=tokens(f.get('q',''))
        if q and not q.issubset(tokens(body)):continue
        interests=expand(' '.join(str(p.get(k,'')) for k in ['interests','skills','goals']))
        match=interests.intersection(tokens(body)); score=len(match)
        why=[]
        if loc in ('AP','TS'):why.append('Location scope matches '+loc+' or India-wide coverage')
        if stage:why.append('Education stage is a possible match; exact qualification must be checked')
        if match:why.append('Related to '+', '.join(sorted(match)[:5]))
        eligibility_result=eligibility_check(r,p,stage)
        if eligibility_result.startswith('Not a match'):continue
        item=dict(r,application_status=current,match_score=score,match_reason='; '.join(why) or 'Explore this record; eligibility not assessed',eligibility_result=eligibility_result)
        course=str(p.get('course','')).lower().replace(' ','')
        if r.get('id')=='HDFC-UG':
            professional=any(x in course for x in ('b.tech','btech','b.e','be ','mbbs','llb','b.arch','barch','nursing','engineering'))
            item['benefits']='Professional undergraduate course: ₹50,000' if professional else ('General undergraduate course: ₹30,000' if any(x in course for x in ('b.a','ba','b.sc','bsc','b.com','bcom','bba','bca')) else 'General UG: ₹30,000; professional UG: ₹50,000 (confirm your course category)')
        elif r.get('id')=='HDFC-PG':
            professional=any(x in course for x in ('m.tech','mtech','mba','m.e','me ','m.arch','march'))
            item['benefits']='Professional postgraduate course: ₹75,000' if professional else ('General postgraduate course: ₹35,000' if any(x in course for x in ('m.a','ma ','m.com','mcom','m.sc','msc')) else 'General PG: ₹35,000; professional PG: ₹75,000 (confirm your course category)')
        elif r.get('id')=='V3-04':
            cl=str(p.get('class_year','')).lower()
            item['benefits']='Class 1–6: ₹15,000' if any(x in cl for x in ('class vi','class 6')) else ('Class 7–12: ₹18,000' if cl else 'Class 1–6: ₹15,000; Class 7–12: ₹18,000')
        rows.append(item)
    return sorted(rows,key=lambda r:(r['eligibility_result'].startswith('Not a match'),r['eligibility_result'].startswith('Not currently'),0 if r['verification_status']=='Officially verified' and 'portal' not in str(r.get('record_type','')).lower() else 1 if r['verification_status']=='Officially verified' else 2 if r['verification_status']=='Partially verified' else 3,-r['match_score'],r['name']))

def chat(message,profile=None,selected=None):
    p={k:(v if isinstance(v,list) else str(v)[:500]) for k,v in (profile or {}).items() if k in ['stage','location','interests','skills','goals','age','district','class_year','stream','board','institution','institution_type','category','ews','income','language','interest_categories','course','specialization','girl_student','disability','class_year','xii_pass_year','xii_percentile','regular_course','xii_gap','other_scholarship','pm_usp_awardee','renewal_marks','attendance_75','previous_marks_55']}; m=message.strip(); low=m.lower()
    if selected:
        r=next((r for r in DATA if r['id']==selected),None)
        if r:
            if p.get('location') in ('AP','TS') and r['scope'] not in (p['location'],'India'):return {'reply':'This record is not established as available in your location.','profile':p,'ids':[],'chips':[]}
            return {'reply':f"{r['name']} — {r['verification_status']}. Application: {status(r)}. Eligibility: {r['eligibility'] or 'Information unavailable'}. Benefits: {r['benefits'] or 'Information unavailable'}. Deadline: {r['deadline'] or 'Not officially confirmed'}. Application guidance: {r['application'] or 'Check the organizer source.'} Individual eligibility is not confirmed. Source: {r['source'] or 'Information unavailable'}",'profile':p,'ids':[r['id']],'chips':[]}
    stage_alias={'school':'School','class':'School','intermediate':'Intermediate','inter':'Intermediate','diploma':'Diploma/ITI','iti':'Diploma/ITI','btech':'Undergraduate','b.tech':'Undergraduate','undergraduate':'Undergraduate','postgraduate':'Postgraduate','graduate':'Graduate','adult':'Adult','working':'Adult'}
    for a,b in stage_alias.items():
        if re.search(r'\b'+re.escape(a)+r'\b',low):p['stage']=b;break
    if re.search(r'\b(telangana|hyderabad|ts)\b',low):p['location']='TS'
    elif re.search(r'\b(andhra pradesh|ap|vizag|vijayawada)\b',low):p['location']='AP'
    elif low in ('india','india-wide'):p['location']='India'
    if low.startswith('skills:'):p['skills']=m[7:].strip()
    elif low.startswith('goals:'):p['goals']=m[6:].strip()
    elif low.startswith('interests:'):p['interests']=m[10:].strip()
    elif any(tokens(low).intersection(words+[k]) for k,words in TOPICS.items()):p['interests']=m
    if not p.get('stage'):reply='What are you currently studying or doing?'; chips=STAGES
    elif not p.get('location'):reply='Where are you from? This prevents state-restricted opportunities being suggested incorrectly.';chips=['Andhra Pradesh','Telangana','India-wide']
    elif not p.get('interests') and low!='skip' and not any(term in low for term in ['opportunit','everything','all options','show me all','list all','browse all','all available']):reply='What interests you? You can also tell me your skills or career goals, or ask me to show all opportunities.';chips=['Science','Coding','Financial assistance','Careers','Admissions','Arts','Show all opportunities']
    else:
        rows=search(p,{'scope':'India'} if p.get('location')=='India' else {}); matches=[r for r in rows if r['match_score']>0] if p.get('interests') else rows
        if not matches:reply='I could not find an evidence-screened record matching your profile in this dataset. Try another interest or browse the research archive. I will not invent an opportunity.'
        else:reply=f'I found {len(matches)} possible matches in the imported evidence register. These are not eligibility approvals. Open a record and check its official source before applying. You can ask about a selected opportunity or refine your interests.'
        return {'reply':reply,'profile':p,'ids':[r['id'] for r in matches],'chips':['Scholarships and schemes','Government schemes','Entrance exams','Jobs and internships','Courses and skills']}
    return {'reply':reply,'profile':p,'ids':[],'chips':chips}
