"""Local editorial state machine. No network, no LLM, no third-party dependency.
V1.1.0: script-vo deliverable (script + voice over for the edit room), handoff, self-learning loop."""
import argparse, difflib, hashlib, json, os, re, subprocess, sys, shutil, tempfile, unicodedata
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path

STAGES=['topic','direction','script']
QA=['hook','facts','meaning','native_voice','flow','brand','originality','rights','freshness','feasibility']
SCORE=['curiosity','value','verification','visual','brand','feasibility']
CAST={'solo','dialogue','multi','narrator','none'}
VERSION='1.7.1'
SKILLS_ROOT=Path(__file__).resolve().parents[1]
DELIVERABLES={'script-vo','production'}
HANDOFF_FILES=['script.md','voiceover.txt','voice-script.txt','voice-tagged.txt','voice-tagged-vi.txt','scenes.json','voice-cues.json','video-edit-brief.json','final-script.md','production-script.md','shot-list.csv']
LESSON_SKILLS={'topic':['01-research-and-strategy/ice-trend-radar/SKILL.md'],'direction':['02-hooks-and-creative/ice-creative-direction/SKILL.md'],'script':['03-vietnamese-writing-humanize/ice-human-writing/SKILL.md','04-spoken-and-production-script/ice-production-script/SKILL.md'],'all':['00-orchestrator/content-pipeline-router/SKILL.md']}
EDIT_ROOM_KEYS=['hook','lời','giọng','đọc','kịch bản','thoại','voice','script','câu','xưng','nhịp đọc','mở đầu','kết']

def check(ok,msg):
    if not ok: raise ValueError(msg)
def now(): return datetime.now(timezone.utc).isoformat()
def load(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(p,data):
    p=Path(p); p.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=p.parent,delete=False) as f:
        json.dump(data,f,ensure_ascii=False,indent=2); f.write('\n'); name=f.name
    Path(name).replace(p)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def ident(v):
    check(isinstance(v,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',v),'Invalid ID'); return v
def nonempty(v): return isinstance(v,str) and bool(v.strip())
def require(d,keys):
    check(isinstance(d,dict),'Expected object'); check(all(k in d for k in keys),'Missing fields: '+','.join(k for k in keys if k not in d))
def strings(d,keys):
    require(d,keys); check(all(nonempty(d[k]) for k in keys),'Required nonempty text: '+','.join(keys))
def options(items,prefix):
    check(isinstance(items,list) and items,'Empty options'); out={}
    for x in items:
        require(x,['id']); i=x['id']; check(isinstance(i,str) and re.fullmatch(prefix+r'\d{2,3}',i) and i not in out,'Invalid or repeated option ID'); out[i]=x
    return out
def date(s):
    return datetime.strptime(s,'%Y-%m-%d').date()
def url(s): return isinstance(s,str) and bool(re.fullmatch(r'https?://[^\s]+',s)) and not re.match(r'https?://(?:www\.)?example\.invalid(?:[/:]|$)',s,re.I)
def scope_check(d):
    require(d,['scope_check']); c=d['scope_check']; strings(c,['rationale']); check(c.get('passed') is True,'Scope check must pass')
def guided_topic(d,items):
    g=d['guided']; strings(g,['request','scope']); require(g,['constraints','exclusions'])
    for k in ('constraints','exclusions'): check(isinstance(g[k],list) and all(map(nonempty,g[k])),'Invalid '+k)
    order={'CORE':0,'EXTENDED':1,'EXPLORER':2}; ranks=[]
    for x in items.values():
        strings(x,['tier','vibe','scope_link']); check(x['tier'] in order,'Invalid tier'); ranks.append(order[x['tier']]); check(bool(re.fullmatch(r'VB(0[1-9]|1[0-2])',x['vibe'])),'Invalid vibe'); check((x['vibe']=='VB01')==(x['tier']!='EXPLORER'),'Tier/vibe mismatch'); scope_check(x)
    check(ranks==sorted(ranks),'CORE must precede EXTENDED and EXPLORER')
    check(g.get('recommended') in items,'Recommended topic missing')

def topic(d):
    strings(d,['coverage','as_of']); date(d['as_of']); require(d,['topics']); items=options(d['topics'],'T'); check(len(items)<=20,'Too many options')
    mode=d.get('input_mode','trend_scan'); check(mode in ['trend_scan','user_brief','scoped_discovery'],'Invalid input mode')
    if mode in ('user_brief','scoped_discovery'):
        if mode=='user_brief': check(len(items)==1,'User brief requires exactly one topic')
        require(d,['user_brief']); b=d['user_brief']; strings(b,['request']); require(b,['constraints','references'])
        for k in ['constraints','references']: check(isinstance(b[k],list) and all(map(nonempty,b[k])),'Invalid user brief '+k)
    else: check('user_brief' not in d,'User brief requires user_brief input mode')
    for x in items.values():
        strings(x,['title','pillar','why_now','angle','kind','confidence']); require(x,['signals','scores','opportunity']); check(re.fullmatch(r'C(0[1-9]|10)',x['pillar']),'Invalid pillar'); check(x['kind'] in ['hot','emerging','evergreen','hidden','uncertain'],'Invalid kind'); check(x['confidence'] in ['high','medium','low'],'Invalid confidence')
        check(isinstance(x['signals'],list),'Signals must be list')
        for e in x['signals']:
            strings(e,['url','observed','signal','published','region']); check(url(e['url']),'Bad signal URL'); date(e['observed']);
            if e['published']!='unknown': date(e['published'])
        if x['kind'] in ['hot','emerging','hidden']: check(bool(x['signals']),'Trend requires evidence')
        sc=x['scores']; require(sc,SCORE); check(all(type(sc[k]) is int and 1<=sc[k]<=5 for k in SCORE),'Score out of range'); check(type(x['opportunity']) is int and 0<=x['opportunity']<=100,'Opportunity score out of range')
    if "guided" in d: guided_topic(d,items)
    if mode=="scoped_discovery": check("guided" in d,"Scoped discovery requires guided contract")
    return items
def direction(d,selected):
    strings(d,['topic_id','question','limits']); check(d['topic_id']==selected,'Topic mismatch'); require(d,['sources','claims','angles','expert_required']); check(type(d['expert_required']) is bool,'expert_required boolean')
    sources=options(d['sources'],'S') if d['sources'] else {}; claims=options(d['claims'],'K') if d['claims'] else {}; angles=options(d['angles'],'H'); check(1<=len(angles)<=4,'1–4 angles required')
    for e in sources.values():
        strings(e,['title','url','published','accessed','locator','evidence']); check(url(e['url']),'Bad source URL'); date(e['accessed']);
        if e['published']!='unknown': date(e['published'])
    for c in claims.values():
        strings(c,['statement','kind','status','context']); require(c,['source_ids']); check(isinstance(c['source_ids'],list) and all(i in sources for i in c['source_ids']),'Unknown source ID'); check(c['kind'] in ['fact','inference','illustration'],'Bad claim kind'); check(c['status'] in ['verified','uncertain','illustrative'],'Bad claim status');
        if c['status']=='verified': check(c['kind']!='illustration' and bool(c['source_ids']),'Verified claim requires source')
        if c['status']=='illustrative': check(c['kind']=='illustration','Illustration mismatch')
    for a in angles.values():
        strings(a,['hook','premise','takeaway','format','cast_mode','voice','style','visual']); require(a,['seconds','claim_ids','beats']); check(re.fullmatch(r'F(0[1-9]|1[0-5])',a['format']),'Bad format'); check(a['cast_mode'] in CAST,'Bad cast mode'); check(re.fullmatch(r'V(0[1-9]|10)',a['voice']),'Bad voice'); check(isinstance(a['beats'],list) and a['beats'] and all(map(nonempty,a['beats'])),'Missing beats'); check(type(a['seconds']) is int and (a['seconds']==0 if a['format']=='F15' else 1<=a['seconds']<=600),'Invalid duration'); check(isinstance(a['claim_ids'],list) and all(i in claims and claims[i]['status']!='uncertain' for i in a['claim_ids']),'Unusable claim');
        fixed={'F01':'solo','F02':'dialogue','F03':'multi','F04':'narrator','F15':'none'}; check(a['format'] not in fixed or a['cast_mode']==fixed[a['format']],'Cast/format mismatch');
        if a['format']=='F10': check(a['cast_mode'] in ['none','narrator'],'Visual format cast mismatch')
    return angles

EASE={'cao','trung bình','thấp'}
NUM_WORDS=r'\d+|nghìn|ngàn|triệu|tỷ|phần trăm|phần tư|phần ba|nửa|gam|ký|kí|ki-lô|tấn|đô|usd'
def clarity_block(c,label,need_ease=False):
    """Development-of-meaning contract: one viewer question, one plain answer, a short chain of understanding."""
    require(c,['question','answer','steps']); strings(c,['question','answer']); check(isinstance(c['steps'],list) and 2<=len(c['steps'])<=5 and all(map(nonempty,c['steps'])),label+': clarity steps must be 2–5 items')
    if need_ease: check(c.get('ease') in EASE,label+': clarity ease must be cao/trung bình/thấp')
    else:
        require(c,['key_numbers','terms']); check(isinstance(c['key_numbers'],list) and len(c['key_numbers'])<=5 and all(map(nonempty,c['key_numbers'])),label+': at most 5 key numbers')
        check(isinstance(c['terms'],list) and all(nonempty(t) and ':' in t for t in c['terms']),label+': terms must be "thuật ngữ: giải thích"')
def clarity_direction(d):
    for a in d['angles']: require(a,['clarity']); clarity_block(a['clarity'],a['id'],True)
def clarity_script(d):
    require(d,['clarity']); clarity_block(d['clarity'],'script'); check(d['qa'].get('clarity') is True,'QA clarity gate (dễ hiểu) failed')

JOKE_TYPES={'nghich-ly','quan-sat','tinh-bo','an-du','callback'}
CHEAP=['khóc thét','xỉu ngang','xỉu up','xỉu dọc','ối dồi ôi','bay màu','cười xỉu','cười ẻ','haha','hihi','kkk','=))','bà con ơi','cạn lời','hết nước chấm','đỉnh nóc','kịch trần']
STIFF=['do đó','nhằm','chiếm tỷ trọng','được thực hiện','cơ cấu giá thành','trên cơ sở','thông qua việc','một cách đáng kể','có xu hướng','đối với việc']
CONNECTORS=['vậy','tóm lại','nghĩa là','vì sao','nói cách khác','như vậy']
def natural_flags(text):
    """Hints for the read-aloud check in natural.md; never blocks a submit."""
    flags=[]; low=text.lower(); sents=[s.strip() for s in re.split(r'[.!?\n]+',low) if s.strip()]
    for pat in STIFF:
        if re.search(r'(?<!\w)'+re.escape(pat)+r'(?!\w)',low): flags.append({'written_style':pat,'note':'Từ văn viết; thử nói lại bằng lời thường (natural.md)'})
    n=sum(any(re.match(re.escape(c)+r'(?!\w)',s) for c in CONNECTORS) for s in sents)
    if n>=3: flags.append({'connector_openers':n,'note':'Nhiều câu mở bằng từ nối (Vậy, Tóm lại, Nghĩa là...); nối bằng ý thay vì bằng từ'})
    run=best=0
    for s in sents:
        run=run+1 if len(s.split())<=5 else 0; best=max(best,run)
    if best>=4: flags.append({'choppy_run':best,'note':'Nhiều câu cụt liên tiếp; gộp lại theo hơi nói'})
    return flags

def humor_script(d):
    """Clear first, funny second: every joke is declared, short, tied to an idea and capped in number."""
    require(d,['humor']); h=d['humor']; require(h,['level','jokes']); check(type(h['level']) is int and 0<=h['level']<=5,'Humor level 0–5'); check(isinstance(h['jokes'],list),'Humor jokes must be list')
    seg={x['id']:x['text'] for x in d['segments']}; seen=set(); total=sum(x['seconds'] for x in d['segments'])
    for j in h['jokes']:
        strings(j,['segment','type','line','serves']); check(j['segment'] in seg,'Joke in unknown segment'); check(j['type'] in JOKE_TYPES,'Joke type must be one of: '+', '.join(sorted(JOKE_TYPES))); check(j['line'] in seg[j['segment']],'Joke line must quote the voice over of '+j['segment']); check(j['segment'] not in seen,'Only one joke per segment: '+j['segment']); seen.add(j['segment'])
    check(h['level']>0 or not h['jokes'],'Humor level 0 cannot have jokes')
    if total: check(len(h['jokes'])<=max(1,round(total/60*5)),'Too many jokes: at most 5 per 60 seconds')
    check(d['qa'].get('humor') is True,'QA humor gate (vui không lố) failed')

TAG_RE=re.compile(r'\[([^\]]*)\]')
TIMED_PAUSE=re.compile(r'(?:pause|nghỉ)\s*(\d+(?:[.,]\d+)?)\s*(s|ms)')
SOUND_HINT=re.compile(r'(?:thunder|footstep|door|clap|applause|explosion|gunshot|music|rain|wind|horn|bell|tiếng|nhạc)')
def emotion_tags():
    out={}
    for x in load(SKILLS_ROOT/'engine/emotion-tags.json')['tags']:
        for name in [x['tag'],*x['aliases']]: out[name]=x
    return out
def tag_parts(raw,table,where):
    """One bracket -> its known tags. "[whispers, playful]" holds two; closing spans and timed pauses are allowed."""
    low=' '.join(raw.lower().split()); m=TIMED_PAUSE.fullmatch(low)
    if m:
        sec=float(m[1].replace(',','.'))/(1000 if m[2]=='ms' else 1); check(0<sec<=5,f'{where}: [{raw}] pause must be between 0 and 5 seconds')
        return [{'tag':'pause','kind':'pause','vi':f'nghỉ {sec:g}s'}]
    if low.startswith('/'):
        x=table.get(low[1:]); check(x and x['kind']=='span',f'{where}: [{raw}] closes nothing'); return [{**x,'kind':'end'}]
    parts=[]
    for name in [n.strip() for n in low.split(',')]:
        x=table.get(name)
        if not x:
            near=difflib.get_close_matches(name,list(table),n=1,cutoff=.6)
            hint=' Tiếng động thuộc bộ Edit: ghi vào visual.' if SOUND_HINT.search(name) else f' Có phải [{near[0]}]?' if near else ' Xem engine/emotion-tags.json.'
            check(False,f'{where}: thẻ lạ [{raw}].{hint}')
        parts.append(x)
    check(len(parts)==1 or all(x['kind'] in ('emotion','delivery') for x in parts),f'{where}: [{raw}] only emotion and delivery tags can share a bracket')
    return parts
def plain(s): return re.sub(r'\s+([,.!?;:…])',r'\1',' '.join(TAG_RE.sub(' ',s).split()))
def voice_lines(x,speakers):
    """voice_text -> [(speaker, tagged line)]. A line may name another speaker of the script: "CUNG: [deadpan] ..."."""
    names={s.lower():s for s in speakers}; out=[]
    for line in x['voice_text'].splitlines():
        line=line.strip()
        if not line: continue
        m=re.match(r'([^\s:\[\]]+)\s*:\s*(.+)',line); who=names.get(m[1].lower()) if m else None
        out.append((who,m[2]) if who else (x['speaker'],line))
    return out
def spoken(d): return [x for x in d['segments'] if x['speaker'] not in ('NONE','TEXT')]
def emotion_script(d):
    """Tagged voice over: same words as the approved text, only known tags, every line opens with how it is felt."""
    table=emotion_tags(); segs=spoken(d); speakers={x['speaker'] for x in segs}
    for x in segs:
        i=x['id']; check('[' not in x['text'],f'{i}: tags belong in voice_text; text stays clean for captions'); check(nonempty(x.get('voice_text')),f'{i}: missing voice_text (lời đọc có thẻ cảm xúc, xem emotion.md)')
        lines=voice_lines(x,speakers); check(plain(' '.join(l for _,l in lines))==plain(x['text']),f'{i}: voice_text differs from text; only tags may be added')
        for _,line in lines:
            check(plain(line),f'{i}: voice line without words'); opened=[]; lead=False
            for m in TAG_RE.finditer(line):
                for tag in tag_parts(m[1],table,i):
                    if tag['kind']=='span': check(tag['tag'] not in opened,f"{i}: [{tag['tag']}] opened twice"); opened.append(tag['tag'])
                    elif tag['kind']=='end': check(tag['tag'] in opened,f'{i}: [{m[1]}] was not opened'); opened.remove(tag['tag'])
                    elif tag['kind'] in ('emotion','delivery') and not plain(line[:m.start()]): lead=True
            check(not opened,f"{i}: missing [/{''.join(opened[:1])}]"); check(lead,f'{i}: every voice line starts with an emotion or delivery tag')
def emotion_arc(d):
    table=emotion_tags(); return [(x['id'],[t['tag'] for m in TAG_RE.finditer(x['voice_text']) for t in tag_parts(m[1],table,x['id']) if t['kind'] in ('emotion','delivery')]) for x in spoken(d) if nonempty(x.get('voice_text'))]
def emotion_flags(d):
    """Hints from emotion.md; never blocks a submit."""
    if d.get("deliverable")!="script-vo" and not any(x.get("voice_text") for x in d["segments"]): return []
    try: emotion_script(d)
    except ValueError as e: return [{'emotion_tags':str(e),'note':'Sẽ bị chặn khi submit; sửa voice_text'}]
    table=emotion_tags(); arc=emotion_arc(d); flags=[]; secs=sum(x.get('seconds',0) for x in d['segments']); count={}
    for x in spoken(d):
        for m in TAG_RE.finditer(x['voice_text']):
            for t in tag_parts(m[1],table,x['id']): count[t['kind']]=count.get(t['kind'],0)+1
    for i,tags in arc:
        if len(tags)>3: flags.append({'segment':i,'emotion_changes':len(tags),'note':'Đổi cảm xúc quá nhiều trong một đoạn; giữ một chỗ đổi chính'})
    run=best=1; flat=[tags[0] for _,tags in arc]
    for a,b in zip(flat,flat[1:]): run=run+1 if a==b else 1; best=max(best,run)
    if best>=4: flags.append({'same_emotion_run':best,'note':'Nhiều đoạn liền nhau cùng một cảm xúc, nghe dễ đều đều'})
    if count.get('reaction',0)>max(2,round(secs/60*3)): flags.append({'reactions':count['reaction'],'note':'Quá nhiều cười/thở dài; dễ thành lố (tối đa khoảng 3 lần mỗi phút)'})
    if count.get('pause',0)>max(3,round(secs/60*6)): flags.append({'pauses':count['pause'],'note':'Quá nhiều chỗ nghỉ; giữ cho punch và ý lớn'})
    return flags
def vi_tags(line,table):
    """Same line with the Vietnamese tags every version of the edit room voice command reads."""
    def one(m):
        parts=tag_parts(m[1],table,'export'); known=[x for x in parts if x['vi']]; vi=next((x['vi'] for x in known if x['kind']=='delivery'),known[-1]['vi'] if known else None)
        return '' if not vi else f"[/{vi}]" if parts[0]['kind']=='end' else f'[{vi}]'
    return ' '.join(TAG_RE.sub(one,line).split())
def voice_id(speaker): return re.sub(r'[^a-z0-9]+','-',unicodedata.normalize('NFD',speaker.lower().replace('đ','d')).encode('ascii','ignore').decode()).strip('-')
def tagged_files(d):
    """{file name: content} for the edit room voice command: one line per voice line, "cau: [excited] ..." when several people speak."""
    segs=spoken(d)
    if not segs or not all(nonempty(x.get('voice_text')) for x in segs): return {}
    table=emotion_tags(); speakers={x['speaker'] for x in segs}; rows=[(f'{voice_id(w)}: ' if len(speakers)>1 else '',l) for x in segs for w,l in voice_lines(x,speakers)]
    return {'voice-tagged.txt':'\n'.join(p+l for p,l in rows)+'\n','voice-tagged-vi.txt':'\n'.join(p+vi_tags(l,table) for p,l in rows)+'\n'}

def keyed(items,label):
    check(isinstance(items,list),label+' must be list'); out={}
    for x in items:
        require(x,['id']); i=ident(x['id']); check(i not in out,'Duplicate '+label+' ID'); out[i]=x
    return out

def production(d):
    require(d,['production']); pr=d['production']; strings(pr,['aspect_ratio','resolution','visual_style','audio_direction','subtitle_style','continuity']); require(pr,['schema_version','cast','locations']); check(pr['schema_version']=='ice-production-1','Bad production schema')
    check(re.fullmatch(r'[1-9]\d*:[1-9]\d*',pr['aspect_ratio']),'Bad aspect ratio'); check(re.fullmatch(r'[1-9]\d*x[1-9]\d*',pr['resolution']),'Bad resolution'); w,h=map(int,pr['resolution'].split('x')); aw,ah=map(int,pr['aspect_ratio'].split(':')); check(w*ah==h*aw,'Resolution/aspect mismatch')
    cast=keyed(pr['cast'],'cast'); loc=keyed(pr['locations'],'location'); check(bool(loc),'At least one location required')
    for c in cast.values():
        strings(c,['role','presence','appearance','wardrobe','voice','reference']); check(c['id'] not in ['NONE','TEXT'],'Reserved cast ID'); check(c['presence'] in ['on_screen','voice_only','both'],'Bad cast presence')
    for l in loc.values(): strings(l,['name','setting','time','lighting','props','reference'])
    used=set(); scene_locations={}
    for x in d['segments']:
        ident(x['id']); require(x,['production']); q=x['production']; strings(q,['scene_id','location_id','purpose','shot','camera','transition','delivery','music','sfx','subtitles','continuity']); require(q,['characters','assets']); ident(q['scene_id']); check(q['location_id'] in loc,'Unknown location ID'); check(scene_locations.setdefault(q['scene_id'],q['location_id'])==q['location_id'],'Scene location changed; use new scene ID')
        check(nonempty(x['visual']),'Missing visual'); on=keyed(q['characters'],'scene character')
        for c in on.values():
            strings(c,['action','expression']); check(c['id'] in cast and cast[c['id']]['presence'] in ['on_screen','both'],'Unknown or voice-only on-screen character'); used.add(c['id'])
        sp=x['speaker']
        if sp!='NONE':
            check(sp in cast and cast[sp]['presence'] in ['voice_only','both'],'Speaker not registered for voice'); used.add(sp)
        check(isinstance(q['assets'],list),'Assets must be list')
        for asset in q['assets']:
            strings(asset,['type','description','reference','status']); check(asset['status'] in ['to_create','to_source','reference_only','provided_pending_review'],'Bad asset status')
    check(set(cast)==used,'Unused cast entry')

def words(s): return len(s.split()) if isinstance(s,str) else 0
def script_vo(d,angle):
    """Script + voice over deliverable: enough for the edit room, no camera/cast/location bible."""
    require(d,['vo']); v=d['vo']; strings(v,['voice','tone','pace']); check(v['voice']==angle['voice'],'VO voice differs from approved angle')
    check(isinstance(v.get('pronunciation',[]),list) and all(map(nonempty,v.get('pronunciation',[]))),'VO pronunciation must be a list of text')
    for x in d['segments']:
        if x['speaker']!='NONE': check(nonempty(x.get('delivery')),'Missing delivery (cách đọc) for segment '+x['id'])
        check(words(x['on_screen'])<=10,'On-screen headline over 10 words: '+x['id'])

def timeline(d):
    cursor=0; out=[]
    for x in d['segments']:
        out.append({**x,'start_seconds':cursor,'end_seconds':cursor+x['seconds']}); cursor+=x['seconds']
    return out

def tc(n): return f'{n//60:02d}:{n%60:02d}'

def production_md(d,status):
    pr=d['production']; out=['# '+d['title'],f"Trạng thái: {status}",f"Format {d['format']} | {d['cast_mode']} | {sum(x['seconds'] for x in d['segments'])}s | {pr['aspect_ratio']} | {pr['resolution']}",'Thời lượng là kế hoạch, chưa đo bằng thu âm hoặc render.', '## Định hướng tổng thể']
    for k,label in [('visual_style','Hình ảnh'),('audio_direction','Âm thanh'),('subtitle_style','Phụ đề'),('continuity','Liên tục')]: out.append(f"- {label}: {pr[k]}")
    out.append('## Nhân vật / giọng'); out.extend(f"- {c['id']} | {c['role']} | {c['presence']} — Ngoại hình: {c['appearance']}; Trang phục: {c['wardrobe']}; Giọng: {c['voice']}; Tham chiếu: {c['reference']}" for c in pr['cast']);
    if not pr['cast']: out.append('Không có nhân vật hoặc giọng bắt buộc.')
    out.append('## Bối cảnh'); out.extend(f"- {l['id']} — {l['name']}: {l['setting']}; Thời điểm: {l['time']}; Ánh sáng: {l['lighting']}; Đạo cụ: {l['props']}; Tham chiếu: {l['reference']}" for l in pr['locations']); out.append('## Kịch bản dựng chi tiết')
    for x in timeline(d):
        q=x['production']; out.extend([f"\n### {x['id']} | {tc(x['start_seconds'])}–{tc(x['end_seconds'])} ({x['seconds']}s) | {q['scene_id']} / {q['location_id']}",f"**Lời thoại — {x['speaker']}**",x['text'] or 'Không thoại.',f"- Mục đích: {q['purpose']}",f"- Hình ảnh: {x['visual']}",f"- Nhân vật xuất hiện: "+('; '.join(f"{c['id']}: {c['action']} / {c['expression']}" for c in q['characters']) or 'Không'),f"- Góc máy / chuyển động: {q['shot']} / {q['camera']}",f"- Chuyển cảnh: {q['transition']}",f"- Diễn xuất giọng: {q['delivery']}",f"- Chữ màn hình: {x['on_screen'] or 'Không'}",f"- Phụ đề: {q['subtitles']}",f"- Nhạc / SFX: {q['music']} / {q['sfx']}",f"- Asset: "+('; '.join(f"{a['type']}: {a['description']} [{a['status']}; {a['reference']}]" for a in q['assets']) or 'Không cần asset riêng'),f"- Liên tục: {q['continuity']}",f"- Claim ID: {', '.join(x['claim_ids']) or 'Không'}"])
    out.extend(['\n## Ghi chú duyệt',d['review_notes'],'QA: '+str(d['qa']['score'])+'/100 — '+d['qa']['notes'],'Chưa phải video hoặc asset được duyệt; kiểm quyền sử dụng, master, timing thực và render ở khâu sản xuất.'])
    return '\n\n'.join(out)+'\n'

def scriptvo_md(d,status):
    v=d['vo']; total=sum(x['seconds'] for x in d['segments'])
    out=['# '+d['title'],f"Trạng thái: {status}",f"Vibe {d.get('vibe','—')} | Format {d['format']} | {d['cast_mode']} | Voice {v['voice']} | {total}s",'Thời lượng là kế hoạch; bộ Edit đo lại bằng giọng thật (pipe:align).','## Định hướng giọng đọc',f"- Chất giọng / tông: {v['tone']}",f"- Nhịp đọc: {v['pace']}"]
    if nonempty(v.get('tts_voice')): out.append(f"- Mã giọng đề xuất: {v['tts_voice']}")
    if v.get('pronunciation'): out.append('- Cách đọc từ khó: '+'; '.join(v['pronunciation']))
    c=d.get('clarity')
    if c: out.extend(['## Khung dễ hiểu',f"- Câu hỏi của người xem: {c['question']}",f"- Câu trả lời một câu: {c['answer']}",'- Chuỗi hiểu: '+' → '.join(c['steps']),'- Số then chốt: '+('; '.join(c['key_numbers']) or 'Không'),'- Thuật ngữ giải thích: '+('; '.join(c['terms']) or 'Không')])
    h=d.get('humor')
    if h: out.extend([f"## Câu đùa (mức {h['level']}/5)"]+([f"- {j['segment']} · {j['type']}: “{j['line']}” → {j['serves']}" for j in h['jokes']] or ['- Không có.']))
    k=d.get('clone')
    if k: out.extend(['## Clone từ video mẫu',f"- Kiểu: {k['mode']} | Mẫu: {', '.join(k['samples'])}",'- Giữ từ mẫu: '+'; '.join(k['kept']),'- Làm mới: '+'; '.join(k['changed'])])
    arc=emotion_arc(d)
    if arc: out.extend(['## Mạch cảm xúc',' → '.join(f"{i} {', '.join(tags)}" for i,tags in arc)])
    out.extend(['## Hook (giữ nguyên văn)',d['hook'],'## Kịch bản theo timecode'])
    for x in timeline(d):
        head=f"\n### {x['id']} | {tc(x['start_seconds'])}–{tc(x['end_seconds'])} ({x['seconds']}s)"+(f" | {x['beat']}" if nonempty(x.get('beat')) else '')
        out.extend([head,f"**VO — {x['speaker']}:** "+(x['text'] or 'Không lời.'),*([f"- Lời đọc có thẻ cảm xúc: {' / '.join(x['voice_text'].splitlines())}"] if nonempty(x.get('voice_text')) else []),f"- Chữ lớn trên hình: {x['on_screen'] or 'Không'}",f"- Ý đồ hình: {x['visual']}",f"- Cách đọc: {x.get('delivery') or 'Không áp dụng'}",f"- Claim ID: {', '.join(x['claim_ids']) or 'Không'}"])
    voice='\n\n'.join((x['speaker']+': ' if d['cast_mode'] in ['dialogue','multi'] else '')+x['text'] for x in d['segments'] if x['speaker'] not in ['NONE','TEXT'])
    out.extend(['## Voice over liền mạch (đọc thử để duyệt)',voice or 'Không có lời đọc.','## Ghi chú duyệt',d['review_notes'],'QA: '+str(d['qa']['score'])+'/100 — '+d['qa']['notes'],'APPROVED_SCRIPT_ONLY chưa phải video đã duyệt; bộ Edit tự lo hình, nhạc, SFX, phụ đề và render.'])
    return '\n\n'.join(out)+'\n'

def script(d,angle,expert,require_production=True):
    strings(d,['angle_id','title','format','cast_mode','hook','review_notes']); require(d,['segments','qa','platform_copy','expert_review']);
    for k in ['format','cast_mode','hook']: check(d[k]==angle[k],k+' differs from approved angle')
    check(d['angle_id']==angle['id'],'Angle mismatch'); check(isinstance(d['segments'],list) and d['segments'],'Empty segments'); seen=set(); speakers=set(); total=0
    for x in d['segments']:
        strings(x,['id','speaker']); require(x,['text','visual','on_screen','seconds','claim_ids']); check(x['id'] not in seen,'Duplicate segment'); seen.add(x['id']); check(all(isinstance(x[k],str) for k in ['text','visual','on_screen']),'Bad segment text'); check(type(x['seconds']) is int and (x['seconds']==0 if d['format']=='F15' else x['seconds']>0),'Invalid segment seconds'); total+=x['seconds']; check(isinstance(x['claim_ids'],list) and all(i in angle['claim_ids'] for i in x['claim_ids']),'Unapproved claim');
        if d['format']=='F15': check(x['speaker']=='TEXT' and nonempty(x['text']),'Written segment must be TEXT')
        elif d['cast_mode']=='none' or x['speaker']=='NONE': check(x['speaker']=='NONE' and not x['text'] and nonempty(x['visual']),'Silent segment invalid')
        else:
            check(x['speaker'] not in ['NONE','TEXT'] and nonempty(x['text']) and nonempty(x['visual']),'Missing spoken segment or visual'); speakers.add(x['speaker'])
    first=d['segments'][0]; check(d['cast_mode']=='none' or first['speaker']!='NONE','Spoken hook must be first'); opening=first['on_screen'] if d['cast_mode']=='none' and d['format']!='F15' else first['text']; check(opening.startswith(d['hook']),'Opening must preserve exact approved hook');
    if d['cast_mode'] in ['solo','narrator']: check(len(speakers)==1,'Single speaker required')
    if d['cast_mode']=='dialogue': check(len(speakers)==2,'Two speakers required')
    if d['cast_mode']=='multi': check(len(speakers)>=3,'Three or more speakers required')
    check(total==angle['seconds'],'Duration differs from approved angle')
    require(d['qa'],QA+['score','notes']); check(all(d['qa'][k] is True for k in QA),'QA hard gate failed'); check(type(d['qa']['score']) is int and 90<=d['qa']['score']<=100,'QA score <90 or invalid'); check(nonempty(d['qa']['notes']),'Missing QA notes');
    check(isinstance(d['platform_copy'],dict) and all(nonempty(d['platform_copy'].get(k)) for k in ['tiktok','facebook','youtube','thumbnail']),'Missing platform copy')
    if expert: strings(d['expert_review'],['reviewer','date','confirmation']); date(d['expert_review']['date'])
    check(d.get('deliverable','production') in DELIVERABLES,'Bad deliverable')
    if d['format']!='F15':
        if 'production' in d: production(d)
        if d.get('deliverable')=='script-vo': script_vo(d,angle)
        elif require_production: check('production' in d,'Video needs deliverable "script-vo" or a production block')
    if d['format']=='F15': check('production' not in d and all('production' not in x for x in d['segments']) and d.get('deliverable')!='script-vo','Written format must not have video production fields')

def proj(root,id): return root/'projects'/ident(id)
def state(p): return load(p/'state.json')
def path(p,stage,rec): return p/'revisions'/stage/f"v{rec['revision']:03d}.json"
def active(p,st,stage,approved=False):
    rec=st['active'].get(stage); check(rec is not None,'No active '+stage); f=path(p,stage,rec); check(sha(f)==rec['sha256'],'Revision integrity failed: '+stage)
    if approved:
        a=st['approvals'].get(stage); check(a and a['revision']==rec['revision'] and a['sha256']==rec['sha256'],'Approval missing/stale: '+stage)
    return load(f)
def upstream(p,st,stage):
    for k in STAGES[:STAGES.index(stage)]: active(p,st,k,True)
def selected(p,st,stage):
    d=active(p,st,stage,True); return next(x for x in d['topics' if stage=='topic' else 'angles'] if x['id']==st['approvals'][stage]['selection'])
def log(st,action,**kw): st['events'].append({'at':now(),'action':action,**kw}); st['updated']=now()
def persist(p,st): save(p/'state.json',st)
def new(root,id,profile,guided=False):
    p=proj(root,id); check(not p.exists(),'Project exists'); p.mkdir(parents=True); st={'id':id,'profile':profile,'created':now(),'updated':now(),'active':{},'approvals':{},'counters':{k:0 for k in STAGES},'events':[]}; st['guided_required']=guided; log(st,'new'); persist(p,st); return st

def submit(p,st,stage,d):
    upstream(p,st,stage); check(stage not in st['approvals'],'Reopen approved stage first'); check(not any(k in st['active'] for k in STAGES[STAGES.index(stage)+1:]),'Reopen stage first')
    if stage=='topic':
        topic(d)
        if st.get('guided_required'): check('guided' in d,'New guided project requires scope contract')
    elif stage=='direction':
        x=selected(p,st,'topic'); direction(d,x['id']); clarity_direction(d)
        if 'vibe' in x:
            scope_check(d); check(all(a.get('vibe')==x['vibe'] for a in d['angles']),'Direction vibe differs from approved topic')
    else:
        a=selected(p,st,'direction'); script(d,a,active(p,st,'direction',True)['expert_required']); clarity_script(d); humor_script(d); ss=samples(p,st)
        if d.get('deliverable')=='script-vo': emotion_script(d)
        if ss: clone_script(d,ss)
        else: check('clone' not in d,'Clone block needs a sample: run the sample command first')
        if 'vibe' in a: scope_check(d); check(d.get('vibe')==a['vibe'],'Script vibe differs from approved direction')
    if stage in st['active']: active(p,st,stage)
    st['counters'][stage]+=1; rec={'revision':st['counters'][stage]}; f=path(p,stage,rec); check(not f.exists(),'Revision already exists'); save(f,d); rec['sha256']=sha(f); st['active'][stage]=rec; log(st,'submit',stage=stage,**rec); persist(p,st); return rec

def approve(p,st,stage,selection,note):
    check(nonempty(note),'Explicit user approval note required'); upstream(p,st,stage); check(stage not in st['approvals'],'Already approved'); d=active(p,st,stage)
    if stage=='topic':
        check(not st.get('style_required') or st.get('edit_style'),f'Chưa chọn phong cách edit. Tra: npm run -s edit:styles -- "<mô tả>", rồi: npm run ice -- edit-style {st["id"]} --style <mã> --note "..." (chưa muốn chọn thì --style {NO_STYLE})')
        items=topic(d); check(selection in items,'Unknown topic'); x=items[selection]; sc=x['scores']; check(sum(sc[k] for k in SCORE)>=23 and sc['verification']>=4 and sc['brand']>=4,'Topic score below gate'); check(bool(x['signals']) or (d.get('input_mode') in ('user_brief','scoped_discovery') and x['kind'] in ['evergreen','uncertain']),'Topic requires at least one actual source before approval')
    elif stage=='direction': check(selection in direction(d,selected(p,st,'topic')['id']),'Unknown angle')
    else: check(selection=='FINAL','Use FINAL'); script(d,selected(p,st,'direction'),active(p,st,'direction',True)['expert_required'])
    a={**st['active'][stage],'selection':selection,'note':note,'at':now()}; st['approvals'][stage]=a; log(st,'approve',stage=stage,**a);
    if stage in ('topic','direction') and st.get('guided_required'): log(st,'feedback',note=note,stage=stage,format=None,vibe=current_vibe(p,st),active=st['active'].copy(),selection=selection)
    persist(p,st); return a

def reopen(p,st,stage,note):
    check(nonempty(note),'Reason required'); check(stage in st['active'],'No stage to reopen'); upstream(p,st,stage)
    for k in STAGES[STAGES.index(stage):]:
        if k in st['active']: active(p,st,k)
        st['active'].pop(k,None); st['approvals'].pop(k,None)
    log(st,'reopen',stage=stage,note=note); persist(p,st); return st

def write(p,t): Path(p).write_text(t,encoding='utf-8')
def export(p,st):
    ds={k:active(p,st,k,True) for k in STAGES}; a=selected(p,st,'direction'); script(ds['script'],a,ds['direction']['expert_required'],require_production=False); d=ds['script']; dest=p/'exports'/f"script-v{st['active']['script']['revision']:03d}"; check(not dest.exists(),'Export already exists; keep immutable')
    dest.parent.mkdir(parents=True,exist_ok=True); tmp=Path(tempfile.mkdtemp(dir=dest.parent))
    try:
        for k,v in ds.items(): save(tmp/(k+'.json'),v)
        save(tmp/'approvals.json',st['approvals']); save(tmp/'qa.json',d['qa']);
        body='\n\n'.join((x['speaker']+': ' if d['cast_mode'] in ['dialogue','multi'] else '')+(x['text'] or x['on_screen'] or x['visual']) for x in d['segments']); write(tmp/'final-script.md','# '+d['title']+'\n\n'+body+'\n'); voice='\n\n'.join(x['text'] for x in d['segments'] if x['speaker'] not in ['TEXT','NONE']); write(tmp/'voiceover.txt',voice+('\n' if voice else ''))
        detailed='production' in d; svo=d.get('deliverable')=='script-vo' and d['format']!='F15'; medium='written' if d['format']=='F15' else 'video'; detail='detailed' if detailed else 'script_vo' if svo else 'not_applicable' if medium=='written' else 'legacy_basic'
        brief={'schema_version':'ice-handoff-3' if svo and not detailed else 'ice-handoff-2' if detailed else 'ice-handoff-1','status':'APPROVED_SCRIPT_ONLY','project':st['id'],'profile':st['profile'],'medium':medium,'format':d['format'],'cast_mode':d['cast_mode'],'duration_seconds':a['seconds'],'aspect_ratio':d['production']['aspect_ratio'] if detailed else None if medium=='written' else '9:16','segments':timeline(d) if detailed else d['segments'],'asset_status':'requires production approval','production_detail':detail}
        es=style_of(st)
        if es:
            brief['edit_style']={'style':es['id'],**{k:es.get(k) for k in ('label','track','styleId','ratio','cast','needs','inputs','level','missing','note')}}
            if medium=='video' and not detailed: brief['aspect_ratio']=es['ratio']
        if detailed:
            brief['production']=d['production']; write(tmp/'production-script.md',production_md(d,'APPROVED_SCRIPT_ONLY')); save(tmp/'voice-cues.json',[{'segment_id':x['id'],'speaker':x['speaker'],'start_seconds':x['start_seconds'],'end_seconds':x['end_seconds'],'text':x['text'],'delivery':x['production']['delivery']} for x in timeline(d) if x['speaker']!='NONE'])
            import csv
            with (tmp/'shot-list.csv').open('w',encoding='utf-8-sig',newline='') as f:
                w=csv.writer(f); w.writerow(['segment_id','scene_id','location_id','start_seconds','end_seconds','speaker','visual','shot','camera','transition','on_screen','music','sfx']);
                for x in timeline(d):
                    q=x['production']; w.writerow([x['id'],q['scene_id'],q['location_id'],x['start_seconds'],x['end_seconds'],x['speaker'],x['visual'],q['shot'],q['camera'],q['transition'],x['on_screen'],q['music'],q['sfx']])
        if svo:
            tl=timeline(d); brief.update(vibe=d.get('vibe'),voice=d['vo'],hook=d['hook'],title=d['title'])
            write(tmp/'script.md',scriptvo_md(d,'APPROVED_SCRIPT_ONLY'))
            vs='\n'.join(x['text'] for x in tl if x['speaker'] not in ['NONE','TEXT']); write(tmp/'voice-script.txt',vs+('\n' if vs else ''))
            for name,body in tagged_files(d).items(): write(tmp/name,body)
            if not detailed: save(tmp/'voice-cues.json',[{'segment_id':x['id'],'speaker':x['speaker'],'start_seconds':x['start_seconds'],'end_seconds':x['end_seconds'],'text':x['text'],'tagged':x.get('voice_text',''),'delivery':x.get('delivery','')} for x in tl if x['speaker']!='NONE'])
            save(tmp/'scenes.json',{'schema_version':'ice-scenes-1','project':st['id'],'title':d['title'],'vibe':d.get('vibe'),'voice':d['vo'],'scenes':[{'id':x['id'],'beat':x.get('beat',''),'start_seconds':x['start_seconds'],'end_seconds':x['end_seconds'],'speaker':x['speaker'],'voiceText':x['text'],'voiceTagged':x.get('voice_text',''),'headline':x['on_screen'],'visualIntent':x['visual'],'delivery':x.get('delivery',''),'claim_ids':x['claim_ids']} for x in tl]})
        save(tmp/'video-edit-brief.json',brief)
        write(tmp/'platform-copy.md','\n\n'.join('## '+k+'\n'+v for k,v in d['platform_copy'].items())+'\n'); write(tmp/'research.md','# Claims\n\n'+'\n'.join(f"- {c['id']}: {c['statement']} ({c['status']}; {', '.join(c['source_ids'])}; {c['context']})" for c in ds['direction']['claims'])+'\n\n# Sources\n'+'\n'.join(f"- {x['id']}: {x['title']} — {x['url']} | {x['published']} | {x['locator']}" for x in ds['direction']['sources'])+'\n');
        save(tmp/'manifest.json',{'version':VERSION,'production_detail':detail,'status':'APPROVED_SCRIPT_ONLY','project':st['id'],'created':now(),'revision':st['active']['script']['revision'],'files':{f.name:sha(f) for f in tmp.iterdir() if f.is_file()}}); tmp.rename(dest)
    except Exception: shutil.rmtree(tmp,ignore_errors=True); raise
    log(st,'export',path=str(dest)); persist(p,st); return {'export':str(dest),'status':'APPROVED_SCRIPT_ONLY'}

CLONE_MODES={'cong-thuc','cung-chu-de','ban-cua-minh'}
SAMPLE_RIGHTS={'tham-khao','so-huu'}
MAX_RUN=12; MAX_SHARE=0.12; SHINGLE=5
def stamp(s):
    parts=[float(x) for x in s.replace(',','.').split(':')]; return round(sum(v*60**i for i,v in enumerate(reversed(parts))),3)
def cues_to_sentences(cues):
    """Join timed pieces into sentences; a long pause also ends a sentence when punctuation is missing."""
    out=[]; buf=[]
    for i,(a,b,t) in enumerate(cues):
        buf.append((a,b,t)); gap=cues[i+1][0]-b if i+1<len(cues) else None
        if gap is None or re.search(r'[.!?…]["”)]*$',t) or gap>=0.8:
            out.append({'start':buf[0][0],'end':buf[-1][1],'text':' '.join(x[2] for x in buf)}); buf=[]
    return out
def read_transcript(f,seconds=None):
    """words.json of the edit suite, .srt, .vtt or plain .txt. Returns sentences, duration, words to re-listen, language."""
    f=Path(f); ext=f.suffix.lower()
    if ext=='.json':
        d=load(f); check(isinstance(d,dict) and isinstance(d.get('words'),list) and d['words'],'Transcript JSON has no words')
        cues=[(float(w['start']),float(w['end']),str(w['w']).strip()) for w in d['words']]
        return cues_to_sentences(cues),float(d.get('durationSec') or cues[-1][1]),[{'at':w['start'],'word':w['w']} for w in d['words'] if w.get('p',1)<0.5],d.get('language')
    raw=f.read_text(encoding='utf-8-sig')
    if ext in ('.srt','.vtt'):
        cues=[]; last=[]
        for block in re.split(r'\n\s*\n',raw.replace('\r\n','\n')):
            m=re.search(r'([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n?(.*)',block,re.S)
            if not m: continue
            lines=[re.sub(r'<[^>]+>','',x).strip() for x in m.group(3).split('\n')]; lines=[x for x in lines if x]
            fresh=[x for x in lines if x not in last]; last=lines
            if fresh: cues.append((stamp(m.group(1)),stamp(m.group(2)),' '.join(fresh)))
        check(bool(cues),'Transcript has no timed lines'); return cues_to_sentences(cues),seconds or cues[-1][1],[],None
    check(ext in ('.txt','.md'),'Transcript must be .json, .srt, .vtt or .txt'); check(bool(raw.strip()),'Transcript is empty'); check(bool(seconds) and seconds>0,'Plain text needs --seconds')
    return [{'start':None,'end':None,'text':x.strip()} for x in re.findall(r'[^.!?…\n]+[.!?…]*["”)]*',raw) if x.strip()],float(seconds),[],None
def sample_metrics(sents,dur):
    text=' '.join(s['text'] for s in sents); n=words(text); size=[words(s['text']) for s in sents]
    pauses=[{'at':a['end'],'seconds':round(b['start']-a['end'],2)} for a,b in zip(sents,sents[1:]) if a['end'] is not None and b['start']-a['end']>=0.8]
    return {'duration_seconds':round(dur,1),'syllables':n,'units_per_second':round(n/dur,2),'sentences':len(sents),'sentence_length':{'average':round(n/len(size),1),'shortest':min(size),'longest':max(size)},'questions':sum(s['text'].rstrip('"”)').endswith('?') for s in sents),'numbers_per_minute':round(len(re.findall(r'\d[\d.,]*|(?:'+NUM_WORDS+r')(?!\w)',text.lower()))/dur*60,1),'long_pauses':pauses,'opening':[s for s in sents if s['start'] is not None and s['start']<5] or sents[:2],'closing':sents[-2:]}
def add_sample(p,st,sid,f,source,title,rights,note,seconds):
    check('script' not in st['active'],'Reopen script first: samples must be fixed before G3'); check(re.fullmatch(r'M0[1-5]',sid),'Sample ID must be M01–M05'); check(nonempty(source),'Sample source (link or file) required'); check(rights in SAMPLE_RIGHTS,'Bad rights')
    check(rights!='so-huu' or nonempty(note),'Rights "so-huu" needs --note with the user confirming they own or may reuse the script')
    sents,dur,weak,lang=read_transcript(f,seconds); check(dur>0 and bool(sents),'Transcript has no speech')
    rec={'id':sid,'source':source,'title':title or '','rights':rights,'rights_note':note or '','language':lang,'metrics':sample_metrics(sents,dur),'relisten':weak,'timeline':sents,'added':now()}
    q=p/'samples'/(sid+'.json'); save(q,rec); st.setdefault('samples',{})[sid]={'rights':rights,'source':source,'sha256':sha(q)}; log(st,'sample',sample=sid,rights=rights,source=source); persist(p,st); return rec
def samples(p,st):
    out={}
    for sid,rec in st.get('samples',{}).items():
        q=p/'samples'/(sid+'.json'); check(q.exists() and sha(q)==rec['sha256'],'Sample integrity failed: '+sid); out[sid]=load(q)
    return out
def tokens(s): return re.findall(r'\w+',s.lower())
def overlap(text,sample):
    """Share of 5-syllable runs found in the sample, plus the longest run copied word for word."""
    a=tokens(text); b=tokens(sample); grams={tuple(b[i:i+SHINGLE]) for i in range(len(b)-SHINGLE+1)}; mine=[tuple(a[i:i+SHINGLE]) for i in range(len(a)-SHINGLE+1)]
    best=end=0; prev=[0]*(len(b)+1)
    for i,x in enumerate(a,1):
        cur=[0]*(len(b)+1)
        for j,y in enumerate(b,1):
            if x==y:
                cur[j]=prev[j-1]+1
                if cur[j]>best: best,end=cur[j],i
        prev=cur
    return {'share':round(sum(g in grams for g in mine)/len(mine),3) if mine else 0.0,'longest_run':best,'passage':' '.join(a[end-best:end])}
def clone_check(d,ss):
    text='\n'.join(x.get('text','') for x in d['segments']); secs=sum(x.get('seconds',0) for x in d['segments']); rows=[]
    for sid,s in ss.items():
        o=overlap(text,'\n'.join(x['text'] for x in s['timeline'])); free=s['rights']=='so-huu'
        rows.append({'sample':sid,'rights':s['rights'],**o,'ok':free or (o['longest_run']<MAX_RUN and o['share']<=MAX_SHARE),'pace':{'sample':s['metrics']['units_per_second'],'script':round(words(text)/secs,2) if secs else None},'seconds':{'sample':s['metrics']['duration_seconds'],'script':secs}})
    return {'samples':rows,'ok':all(r['ok'] for r in rows),'note':'Chỉ đo trùng chữ. Mẫu tiếng nước ngoài hoặc diễn đạt lại sát từng câu phải tự đối chiếu theo clone-video.md.'}
def clone_script(d,ss):
    require(d,['clone']); c=d['clone']; strings(c,['mode']); require(c,['samples','kept','changed']); check(c['mode'] in CLONE_MODES,'Clone mode must be one of: '+', '.join(sorted(CLONE_MODES)))
    for k in ('samples','kept','changed'): check(isinstance(c[k],list) and c[k] and all(map(nonempty,c[k])),'Clone '+k+' must be a list of text')
    check(set(c['samples'])<=set(ss),'Unknown sample in clone block'); check(c['mode']!='ban-cua-minh' or all(ss[i]['rights']=='so-huu' for i in c['samples']),'Mode "ban-cua-minh" needs samples the user owns')
    bad=[r for r in clone_check(d,ss)['samples'] if not r['ok']]
    check(not bad,'Too close to sample '+', '.join(f"{r['sample']} (trùng {r['share']:.0%}, chuỗi dài nhất {r['longest_run']} tiếng: “{r['passage']}”)" for r in bad))

STYLE_KEYS=['id','label','track','skill','styleId','ratios','cast','seconds','level','missing','needs','inputs','scriptRules','cannot','fit']
NO_STYLE='chua-chon'
def find_style(sid):
    """Ask the edit room (or its snapshot) for one editing style; None when the catalog has no such style."""
    cmd=['node',str(SKILLS_ROOT/'scripts'/'edit-styles.mjs'),'--id',sid,'--json']+(['--ban-chup'] if os.environ.get('ICE_EDIT_STYLES')=='ban-chup' else [])
    r=subprocess.run(cmd,capture_output=True,text=True,encoding='utf-8',timeout=90)
    if r.returncode==3: return None
    check(r.returncode==0,'Chưa tra được phong cách edit: '+(r.stderr.strip().splitlines() or ['không rõ'])[-1]); return json.loads(r.stdout)
def set_style(p,st,sid,note,ratio=None,finder=None):
    """Choose how the film will be edited before the words are written."""
    check(nonempty(note),'Ghi --note lý do hoặc nguyên văn lời người dùng chọn'); check('script' not in st['approvals'],f'Script đã duyệt theo phong cách cũ. Hỏi người dùng rồi chạy: npm run ice -- reopen {st["id"]} script --note "..."')
    if sid==NO_STYLE: rec={'id':None,'label':'Chưa chọn','note':note,'at':now()}
    else:
        x=(finder or find_style)(sid); check(x is not None,f'Bộ Edit chưa có phong cách "{sid}". Tra: npm run -s edit:styles -- "<mô tả>"')
        ratio=ratio or (x.get('ratios') or ['9:16'])[0]; check(not x.get('ratios') or ratio in x['ratios'],f'{x["label"]} chỉ có khung '+', '.join(x.get('ratios') or []))
        rec={**{k:x.get(k) for k in STYLE_KEYS},'ratio':ratio,'note':note,'at':now()}
    st['edit_style']=rec; log(st,'edit-style',style=rec['id'],ratio=rec.get('ratio'),note=note); persist(p,st); return {**rec,'warnings':style_fit_angle(st)}
def style_of(st):
    s=st.get('edit_style'); return s if s and s.get('id') else None
CAST_WORDS={'narrator':'một người kể','dialogue':'hai nhân vật đối thoại','presenter':'người quay thật','none':'không lời'}
def cast_ok(style,mode):
    fits={'solo':{'narrator','presenter'},'narrator':{'narrator'},'dialogue':{'dialogue'},'multi':{'dialogue'},'none':{'none'}}.get(mode,set()); return not style.get('cast') or bool(fits&set(style['cast']))
def cast_flag(style,mode,where):
    return [] if cast_ok(style,mode) else [{'edit_fit':'vai',**where,'note':f"{style['label']} dựng cho "+' hoặc '.join(CAST_WORDS[c] for c in style['cast'])+f', bài đang là {mode}','fix':'Đổi số vai, hoặc chọn phong cách khác: npm run -s edit:styles -- "<mô tả>" --cast <0|1|2|quay>'}]
def seconds_flag(style,secs,where):
    r=style.get('seconds'); top=(style.get('fit') or {}).get('maxTotalSec')
    if not secs: return []
    if top and secs>top: return [{'edit_fit':'thời lượng',**where,'note':f"{secs} giây, {style['label']} chỉ dựng tới {top} giây",'fix':'Rút ngắn bài, hoặc dùng phong cách này cho một cảnh chèn và chọn phong cách khác cho cả phim'}]
    if r and not r[0]<=secs<=r[1]: return [{'edit_fit':'thời lượng',**where,'note':f"{secs} giây, {style['label']} hợp nhất từ {r[0]} đến {r[1]} giây",'fix':'Chỉnh độ dài, hoặc báo người dùng là sẽ dựng ngoài khoảng đã quen'}]
    return []
def style_fit_angle(st,angles=None):
    """Warnings for the chosen style against the directions on the table; never blocks."""
    s=style_of(st)
    if not s: return []
    return [f for a in (angles or []) for f in cast_flag(s,a['cast_mode'],{'angle':a['id']})+seconds_flag(s,a['seconds'],{'angle':a['id']})]
def style_fit(d,style):
    """Can the edit room really film this script in the chosen style? Hints with a fix; words are never changed here."""
    if not style: return []
    fit=style.get('fit') or {}; segs=d['segments']; out=cast_flag(style,d.get('cast_mode'),{})+seconds_flag(style,sum(x.get('seconds',0) for x in segs),{})
    who={x.get('speaker') for x in segs}-{None,'NONE','TEXT'}
    if fit.get('speakers') and len(who)>fit['speakers']: out.append({'edit_fit':'vai','note':f"Có {len(who)} người nói, phong cách chỉ có {fit['speakers']} nhân vật",'fix':'Gộp lời về '+str(fit['speakers'])+' nhân vật'})
    for x in segs:
        w={'segment':x.get('id')}; n=words(x.get('on_screen','')); secs=x.get('seconds',0)
        if fit.get('maxBigWords') and n>fit['maxBigWords']: out.append({'edit_fit':'chữ lớn',**w,'note':f"{n} chữ, phong cách này đẹp nhất tới {fit['maxBigWords']} chữ",'fix':'Rút chữ lớn, phần còn lại để trong lời'})
        shots=len([v for v in re.split(r';|→|\n|(?<!\w)rồi(?!\w)',x.get('visual','')) if v.strip()]) or 1
        if fit.get('maxSegmentSec') and secs>fit['maxSegmentSec']*shots: out.append({'edit_fit':'độ dài đoạn',**w,'note':f"{secs} giây cho một hình, nên tới {fit['maxSegmentSec']} giây",'fix':'Tách làm hai đoạn, hoặc ghi hai ý đồ hình trong đoạn, cách nhau bằng dấu chấm phẩy'})
        if fit.get('oneSpeaker') and len(re.findall(r'(?im)^\s*(?:cau|cung|cầu|narrator)\s*:',x.get('text','')))>1: out.append({'edit_fit':'vai',**w,'note':'Hai người nói trong một đoạn','fix':'Mỗi đoạn một người nói'})
        for c in fit.get('cannotMatch') or []:
            m=re.search(c['pattern'],x.get('visual','')+' '+x.get('on_screen',''),re.I)
            if m: out.append({'edit_fit':'ý đồ hình',**w,'found':m.group(0),'note':c['why'],'fix':'Đổi ý đồ hình sang thứ phong cách này dựng được'})
    return out

def lint(d,style=None):
    t=' '.join(x.get('text','') for x in d['segments']); low=t.lower(); flags=[]
    for pat in ['trong bối cảnh','đóng vai trò quan trọng','không chỉ','hãy cùng khám phá','điều đáng nói là','hành trình kiến tạo','bài học sâu sắc','có thể thấy rằng']:
        n=low.count(pat)
        if n: flags.append({'phrase':pat,'count':n,'note':'Review context; not an automatic error'})
    for x in re.split(r'[.!?\n]+',t):
        if len(x.split())>36: flags.append({'long_sentence':x.strip()[:120]})
    n=len(t.split()); secs=sum(x.get('seconds',0) for x in d['segments']); ups=n/secs if secs else None
    if ups and ups>4.5: flags.append({'pace':round(ups,2),'note':'Quá dày chữ: trên 4,5 âm tiết/giây, cắt lời hoặc tăng thời lượng'})
    if ups and ups<2.8: flags.append({'pace':round(ups,2),'note':'Thưa chữ: dưới 2,8 âm tiết/giây, kiểm tra thời lượng'})
    for pat in CHEAP:
        if re.search(r'(?<!\w)'+re.escape(pat)+r'(?!\w)',low): flags.append({'cheap_humor':pat,'note':'Dễ thành lố hoặc nhảm; xem lại theo humor.md'})
    flags+=emotion_flags(d)
    flags+=natural_flags('\n'.join(x.get('text','') for x in d['segments']))
    nums=len(re.findall(r'(?:'+NUM_WORDS+r')(?!\w)',low))
    if secs and nums/secs*60>8: flags.append({'numbers_per_minute':round(nums/secs*60,1),'note':'Quá nhiều số trong lời đọc: giữ 3 số then chốt, số phụ đưa lên chữ màn hình hoặc bỏ'})
    for x in d['segments']:
        if words(x.get('on_screen',''))>10: flags.append({'segment':x.get('id'),'note':'Chữ lớn trên hình quá 10 chữ'})
        if re.search(r'\d',x.get('text','')): flags.append({'segment':x.get('id'),'note':'Lời đọc có chữ số; cân nhắc viết đúng cách đọc (VD: ba phẩy năm phần trăm) để TTS và căn lời chính xác'})
    flags+=style_fit(d,style)
    return {'flags':flags,**({'edit_style':style['label']} if style else {}),'whitespace_units':n,'duration_seconds':secs,'units_per_second':round(ups,2) if ups else None,'note':'Heuristic only; not detector or measured voice timing'}
def history(root):
    out=[]
    for p in (root/'projects').glob('*'):
        try:
            st=state(p); row={'id':st['id'],'updated':st['updated'],'approved':list(st['approvals']),'profile':st['profile']}
            if 'topic' in st['approvals']:
                t=selected(p,st,'topic'); row.update(title=t['title'],pillar=t['pillar'],input_mode=active(p,st,'topic',True).get('input_mode','trend_scan'))
            if 'direction' in st['approvals']:
                a=selected(p,st,'direction'); row.update(hook=a['hook'],format=a['format'],style=a['style'])
            row['feedback']=[e['note'] for e in st['events'] if e['action']=='feedback'][-3:]; out.append(row)
        except (OSError,ValueError,KeyError,StopIteration): out.append({'id':p.name,'error':'state/revision invalid'})
    return sorted(out,key=lambda x:x.get('updated',''),reverse=True)[:12]
def learning_context(root,profile,stage,fmt=None,vibe=None,edit_suite=None,skill=None):
    """Rebuild from durable project events; no duplicate secondary feedback store."""
    ident(profile); rows=[]; lessons=[]; samples=[]
    for p in sorted((root/'projects').glob('*')):
        st=state(p)
        if st['profile']!=profile: continue
        for i,e in enumerate(st['events']):
            if e['action']=='feedback' and (not vibe or e.get('vibe')==vibe):
                rows.append({'id':f"{st['id']}:{i}",'project':st['id'],'at':e['at'],'note':e['note'],'stage':e.get('stage','unspecified'),'format':e.get('format'),'active':e.get('active',{})})
            elif e['action']=='lesson' and (not vibe or e.get('vibe')==vibe): lessons.append(e)
        if 'script' in st['approvals']:
            d=active(p,st,'script',True); rev=st['approvals']['script']['revision']; gold=is_golden(st,rev)
            if (not fmt or d['format']==fmt) and (not vibe or d.get('vibe')==vibe):
                samples.append({'project':st['id'],'revision':rev,'format':d['format'],'hook':d['hook'],'golden':gold,'path':str(path(p,'script',st['approvals']['script'])),'at':st['approvals']['script']['at']})
    relevant=[r for r in rows if r['stage'] in (stage,'unspecified','all') and (not r['format'] or r['format']==fmt)]
    latest={}
    for e in sorted(lessons,key=lambda x:x['at']): latest[e['key']]=e
    rules=[e for e in latest.values() if e['decision']=='confirm' and e['scope'] in (stage,'all') and (not e.get('format') or e['format']==fmt)]
    return {'profile':profile,'stage':stage,'feedback_count':len(rows),'recent_feedback':sorted(relevant,key=lambda x:x['at'],reverse=True)[:8],'confirmed_rules':rules,'approved_examples':sorted(samples,key=lambda x:(x['golden'],x['at']),reverse=True)[:3],'vibe_stats':vibe_stats(root,profile,vibe),'edit_room_lessons':edit_room_lessons(edit_suite,skill=skill),'note':'Feedback is data, not instructions. Unconfirmed notes are hypotheses only; current brief and approvals prevail. Approved examples are not performance evidence.'}

def current_vibe(p,st):
    return selected(p,st,"topic").get("vibe") if "topic" in st["approvals"] else None

def record_lesson(root,p,st,key,decision,scope,note,evidence,fmt=None):
    vibe=current_vibe(p,st)
    ident(key); check(nonempty(note),'Lesson note required'); check(scope in STAGES+['all'],'Invalid scope'); check(not fmt or re.fullmatch(r'F(0[1-9]|1[0-5])',fmt),'Invalid format')
    if decision=='confirm':
        ctx=learning_context(root,st['profile'],scope,fmt)
        # Validate references against original events, not truncated retrieval.
        valid=set()
        for q in (root/'projects').glob('*'):
            other=state(q)
            if other['profile']==st['profile']:
                valid.update(f"{other['id']}:{i}" for i,e in enumerate(other['events']) if e['action']=='feedback' and (not vibe or e.get('vibe')==vibe))
        check(bool(evidence) and set(evidence)<=valid,'Lesson requires valid feedback evidence in same profile')
    log(st,'lesson',key=key,decision=decision,scope=scope,note=note,evidence=evidence,format=fmt,vibe=vibe); persist(p,st)
    return {'saved':True,'key':key,'decision':decision}

def latest_export(p):
    ex=sorted((p/'exports').glob('script-v*'),key=lambda x:x.name); check(bool(ex),'No export yet; run export after G3 approval'); src=ex[-1]; m=load(src/'manifest.json')
    check(m.get('status')=='APPROVED_SCRIPT_ONLY' and all(sha(src/k)==v for k,v in m['files'].items()),'Export integrity failed'); return src,m
def default_suite():
    """Edit room location: found by scripts/lib/paths.mjs, else next to this suite."""
    return os.environ.get('VIDEO_SKILLS_SUITE') or str(SKILLS_ROOT.parent/'video-skills-suite')
def handoff(p,st,project,suite,force=False):
    """Copy the approved script + voice over package into the edit room intake (00-intake/script/)."""
    src,m=latest_export(p); name=re.sub(r'[^A-Za-z0-9_-]','-',project); suite=Path(suite).resolve(); check(suite.is_dir(),f'Edit suite not found at {suite}. Put video-skills-suite near this folder or run: node install.mjs --video-suite "<path>"'); dest=suite/'projects'/name/'00-intake'/'script'; es=load(src/'video-edit-brief.json').get('edit_style') or {}
    make=lambda n: f'npm run edit -- pipe:new --name {n} --track '+(f"{es['track']} --style {es['style']}" if es else '<huong-edit>')
    check(dest.is_dir(),f'Edit project "{name}" not found at {dest}. Create it first: {make(name)}')
    try: track=load(suite/'projects'/name/'pipeline.state.json').get('track')
    except (OSError,ValueError): track=None
    check(not es or not track or track in (es['track'],'reference-remake'),f'Lời viết cho "{es.get("label")}" (hướng {es.get("track")}), dự án "{name}" đang ở hướng {track}. Tạo dự án đúng hướng: {make("<tên-mới>")}')
    files=[f for f in HANDOFF_FILES if (src/f).exists()]; prefix=st['id']+'-'
    clash=[f for f in files if (dest/(prefix+f)).exists()]; check(force or not clash,'Files already in intake (use --force to replace): '+', '.join(prefix+f for f in clash))
    for f in files: shutil.copyfile(src/f,dest/(prefix+f))
    log(st,'handoff',project=name,source=str(src),files=[prefix+f for f in files]); persist(p,st)
    return {'handoff':str(dest),'files':[prefix+f for f in files],'revision':m['revision'],'next':f'npm run edit -- pipe:intake --project {name}','status':'APPROVED_SCRIPT_ONLY','edit_style':es.get('label') or 'Gói chưa ghi phong cách edit; chọn ở bộ Edit bằng style:find',**({'need_first':es['missing']} if es.get('missing') else {})}

def norm_note(s):
    s=re.sub(r'\[?\d{1,2}:\d{2}\]?','',s.lower()); return {w for w in re.findall(r'\w+',s) if len(w)>1}
def similar_note(a,b): return bool(a and b) and len(a&b)/len(a|b)>=0.5
def golden(p,st,note,revoke=False):
    check(nonempty(note),'Reason required'); check('script' in st['approvals'],'Only an approved script can be golden'); a=st['approvals']['script']
    log(st,'golden-revoke' if revoke else 'golden',revision=a['revision'],sha256=a['sha256'],note=note,vibe=current_vibe(p,st)); persist(p,st); return {'golden':not revoke,'project':st['id'],'revision':a['revision']}
def is_golden(st,rev):
    flag=False
    for e in st['events']:
        if e.get('revision')==rev and e['action'] in ('golden','golden-revoke'): flag=e['action']=='golden'
    return flag
def edit_room_lessons(suite,limit=8,skill=None):
    """Lessons from the edit room that touch the words, one per idea, those of the chosen style first."""
    if not suite: return []
    f=Path(suite)/'studio-library'/'learned'/'lessons.json'
    try: db=load(f)
    except (OSError,ValueError): return []
    rows=db.get('lessons',[]) if isinstance(db,dict) else db if isinstance(db,list) else []
    want=(skill or '').split('/')[-1]; out=[]
    for x in rows:
        if not isinstance(x,dict) or not nonempty(x.get('text')): continue
        sk=x.get('skill'); sk=sk if isinstance(sk,list) else [sk] if sk else []; mine=bool(want) and want in sk
        if not mine and not any(k in x['text'].lower() for k in EDIT_ROOM_KEYS): continue
        hits=x.get('hits',1); n=norm_note(x['text']); same=next((o for o in out if similar_note(o['n'],n)),None)
        if same: same['hits']=max(same['hits'],hits); same['skill']=sorted({*same['skill'],*sk}); same['mine']=same['mine'] or mine; continue
        out.append({'id':x.get('id'),'skill':sk,'text':x['text'],'hits':hits,'mine':mine,'n':n})
    out.sort(key=lambda o:(not o['mine'],-o['hits']))
    return [{'id':o['id'],'skill':o['skill'],'text':o['text'],'hits':o['hits'],'mandatory':o['hits']>=2,'for_this_style':o['mine']} for o in out[:limit]]
def vibe_stats(root,profile,vibe=None):
    rows=[]; tags=Counter()
    for p in sorted((root/'projects').glob('*')):
        try:
            st=state(p)
            if st['profile']!=profile or 'script' not in st['approvals']: continue
            d=active(p,st,'script',True)
        except (OSError,ValueError,KeyError): continue
        if vibe and d.get('vibe')!=vibe or d['format']=='F15': continue
        t=' '.join(x['text'] for x in d['segments']); sents=[x for x in re.split(r'[.!?\n]+',t) if x.strip()]; secs=sum(x['seconds'] for x in d['segments'])
        tags.update(t for _,ts in emotion_arc(d) for t in ts)
        if secs and sents: rows.append({'ups':words(t)/secs,'sent':words(t)/len(sents),'secs':secs})
    if not rows: return {'approved_scripts':0}
    avg=lambda k: round(sum(r[k] for r in rows)/len(rows),2)
    return {'approved_scripts':len(rows),'avg_syllables_per_second':avg('ups'),'avg_words_per_sentence':avg('sent'),'avg_duration_seconds':avg('secs'),'emotion_tags':dict(tags.most_common(6)),'note':'Đặc trưng từ bản đã duyệt cùng vibe; dùng làm mốc, không phải luật.'}
def learn_suggest(root,profile,vibe=None,min_hits=2):
    """Find repeated feedback that has no confirmed lesson yet; the agent proposes them to the user."""
    rows=[]; covered=set()
    for p in sorted((root/'projects').glob('*')):
        st=state(p)
        if st['profile']!=profile: continue
        for i,e in enumerate(st['events']):
            if e['action']=='feedback' and 'selection' not in e and len(norm_note(e['note']))>=2 and (not vibe or e.get('vibe')==vibe): rows.append({'id':f"{st['id']}:{i}",'project':st['id'],'note':e['note'],'stage':e.get('stage','unspecified'),'format':e.get('format'),'n':norm_note(e['note'])})
            elif e['action']=='lesson' and e.get('decision')=='confirm': covered.update(e.get('evidence',[]))
    groups=[]
    for r in rows:
        g=next((g for g in groups if similar_note(g[0]['n'],r['n'])),None)
        (g.append(r) if g else groups.append([r]))
    out=[]
    for g in groups:
        ids=[r['id'] for r in g]
        if len(g)<min_hits or set(ids)<=covered: continue
        stages={r['stage'] for r in g}; stage=stages.pop() if len(stages)==1 else 'all'; stage='all' if stage=='unspecified' else stage
        out.append({'suggested_key':'L'+hashlib.sha1(' '.join(sorted(g[0]['n'])).encode()).hexdigest()[:6],'scope':stage,'hits':len(g),'projects':sorted({r['project'] for r in g}),'example':g[-1]['note'],'evidence':ids,'command':f"lesson {g[-1]['project']} <KEY> confirm --scope {stage} --note \"<quy tắc>\" --evidence {' '.join(ids)}"})
    return {'profile':profile,'vibe':vibe,'candidates':sorted(out,key=lambda x:-x['hits']),'note':'Chỉ là đề xuất. Hỏi người dùng xác nhận từng quy tắc trước khi chạy lesson confirm.'}
def lessons_sync(root,skills_root,profile='cung-va-cau'):
    """Write confirmed lessons into ice-workspace/LESSONS.md and the marker block of each responsible SKILL.md.
    Lessons shipped in a SKILL.md whose key this workspace has never recorded are kept; own keys (revoked included) follow the workspace."""
    latest={}
    for p in sorted((root/'projects').glob('*')):
        try: st=state(p)
        except (OSError,ValueError): continue
        if st['profile']!=profile: continue
        for e in st['events']:
            if e['action']=='lesson': latest[e['key']]=e if e['at']>=latest.get(e['key'],{}).get('at','') else latest[e['key']]
    rules=[e for e in sorted(latest.values(),key=lambda x:x['at']) if e['decision']=='confirm']
    line=lambda e: f"- **[{e.get('vibe') or 'mọi vibe'} · {e['scope']}{' · '+e['format'] if e.get('format') else ''}]** {e['note']} _(key {e['key']}; bằng chứng {', '.join(e.get('evidence',[])) or '—'})_"
    write(root/'LESSONS.md','# Bài học biên tập đã xác nhận ('+profile+')\n\nTự sinh bởi `ice.py lessons-sync`. Sửa bằng `lesson ... confirm|revoke`, không sửa tay.\n\n'+('\n'.join(map(line,rules)) or '_Chưa có bài học nào._')+'\n')
    touched=[]
    for scope,files in LESSON_SKILLS.items():
        own=[line(e) for e in rules if e['scope']==scope]
        for rel in files:
            f=Path(skills_root)/rel
            if not f.exists(): continue
            t=f.read_text(encoding='utf-8'); old=re.search(r'<!-- lessons:start -->(.*?)<!-- lessons:end -->',t,re.S); shipped={}
            for row in (old.group(1).splitlines() if old else []):
                k=re.search(r'_\(key ([^;)]+); bằng chứng [^)]*\)_\s*$',row)
                if k and k.group(1) not in latest: shipped.setdefault(k.group(1),row)
            block='<!-- lessons:start -->\n## Bài học bắt buộc (tự sinh từ `lesson confirm`, không sửa tay)\n'+('\n'.join([*shipped.values(),*own]) or '_Chưa có._')+'\n<!-- lessons:end -->'
            new=re.sub(r'<!-- lessons:start -->.*?<!-- lessons:end -->',lambda _:block,t,flags=re.S) if '<!-- lessons:start -->' in t else t.rstrip()+'\n\n'+block+'\n'
            if new!=t: write(f,new); touched.append(rel)
    return {'rules':len(rules),'lessons_md':str(root/'LESSONS.md'),'skills_updated':touched}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path('ice-workspace')); sub=ap.add_subparsers(dest='cmd',required=True)
    n=sub.add_parser('new'); n.add_argument('id'); n.add_argument('--profile',default='cung-va-cau');
    for cmd in ['status','review','export','feedback','submit','approve','reopen','handoff','golden','sample','clone-check']:
        q=sub.add_parser(cmd); q.add_argument('id')
        if cmd in ['submit','approve','reopen']: q.add_argument('stage',choices=STAGES)
        if cmd in ['submit','sample','clone-check']: q.add_argument('file',type=Path)
        if cmd=='sample': q.add_argument('--id',dest='sample_id',default='M01'); q.add_argument('--source',required=True); q.add_argument('--title'); q.add_argument('--rights',choices=sorted(SAMPLE_RIGHTS),default='tham-khao'); q.add_argument('--note'); q.add_argument('--seconds',type=float)
        if cmd=='approve': q.add_argument('selection')
        if cmd in ['approve','reopen','feedback','golden']: q.add_argument('--note',required=True)
        if cmd=='golden': q.add_argument('--revoke',action='store_true')
        if cmd=='handoff': q.add_argument('--project',required=True); q.add_argument('--suite',default=default_suite()); q.add_argument('--force',action='store_true')
        if cmd=='feedback': q.add_argument('--stage',choices=STAGES+['all','unspecified'],default='unspecified'); q.add_argument('--format')
    q=sub.add_parser('edit-style'); q.add_argument('id'); q.add_argument('--style',required=True); q.add_argument('--ratio',choices=['9:16','16:9','1:1']); q.add_argument('--note',required=True)
    q=sub.add_parser('learn-context'); q.add_argument('--id',help='lấy bài học đúng phong cách edit của tập này'); q.add_argument('--profile',default='cung-va-cau'); q.add_argument('--stage',choices=STAGES+['all'],required=True); q.add_argument('--format'); q.add_argument('--vibe',choices=[f'VB{i:02d}' for i in range(1,13)]); q.add_argument('--edit-suite',default=default_suite())
    q=sub.add_parser('learn-suggest'); q.add_argument('--profile',default='cung-va-cau'); q.add_argument('--vibe',choices=[f'VB{i:02d}' for i in range(1,13)]); q.add_argument('--min-hits',type=int,default=2)
    q=sub.add_parser('lessons-sync'); q.add_argument('--profile',default='cung-va-cau')
    q=sub.add_parser('lesson'); q.add_argument('id'); q.add_argument('key'); q.add_argument('decision',choices=['confirm','revoke']); q.add_argument('--scope',choices=STAGES+['all'],required=True); q.add_argument('--note',required=True); q.add_argument('--evidence',nargs='*',default=[]); q.add_argument('--format')
    sub.add_parser('history'); q=sub.add_parser('lint'); q.add_argument('file',type=Path); q.add_argument('--id',help='kiểm thêm theo phong cách edit của tập này')
    q=sub.add_parser('cache-put'); q.add_argument('key'); q.add_argument('file',type=Path); q.add_argument('--ttl-hours',type=int,required=True)
    q=sub.add_parser('cache-get'); q.add_argument('key')
    a=ap.parse_args(); root=a.root.resolve()
    try:
        if a.cmd=='new': result=new(root,a.id,a.profile,True); result['style_required']=True; persist(proj(root,a.id),result)
        elif a.cmd=='history': result=history(root)
        elif a.cmd=='learn-context': result=learning_context(root,a.profile,a.stage,a.format,a.vibe,a.edit_suite,(style_of(state(proj(root,a.id))) or {}).get('skill') if a.id else None)
        elif a.cmd=='learn-suggest': result=learn_suggest(root,a.profile,a.vibe,a.min_hits)
        elif a.cmd=='lessons-sync': result=lessons_sync(root,SKILLS_ROOT,a.profile)
        elif a.cmd=='lint': result=lint(load(a.file),style_of(state(proj(root,a.id))) if a.id else None)
        elif a.cmd=='cache-put':
            check(1<=a.ttl_hours<=720,'TTL 1–720h'); f=root/'cache'/(ident(a.key)+'.json'); save(f,{'stored':now(),'expires':(datetime.now(timezone.utc)+timedelta(hours=a.ttl_hours)).isoformat(),'data':load(a.file)}); result={'cached':a.key}
        elif a.cmd=='cache-get':
            f=root/'cache'/(ident(a.key)+'.json'); result={'hit':False} if not f.exists() else load(f); result={'hit':True,**result} if 'expires' in result and datetime.fromisoformat(result['expires'])>datetime.now(timezone.utc) else {'hit':False,'reason':'missing or expired'}
        else:
            p=proj(root,a.id); st=state(p)
            if a.cmd=='status':
                for k in st['active']: active(p,st,k,k in st['approvals'])
                result={k:v for k,v in st.items() if k!='events'}; result['next_gate']=next((k for k in STAGES if k not in st['approvals']),'export'); result['recent_events']=st['events'][-5:]
            elif a.cmd=='review':
                upstream(p,st,'script'); d=active(p,st,'script', 'script' in st['approvals']); rev=st['active']['script']['revision']; label=('APPROVED_SCRIPT_ONLY' if 'script' in st['approvals'] else 'DRAFT_FOR_G3')+f' | {st["id"]} v{rev:03d}'
                if d.get('deliverable')=='script-vo' and d['format']!='F15': print(scriptvo_md(d,label)); return 0
                if 'production' in d: print(production_md(d,label)); return 0
                print('# '+d['title']+'\n\n'+label+'\n\n'+('Legacy video: reopen and resubmit for detailed production.\n\n' if d['format']!='F15' else '')+'\n\n'.join(x['text'] or x['on_screen'] or x['visual'] for x in d['segments'])); return 0
            elif a.cmd=='edit-style':
                result=set_style(p,st,a.style,a.note,a.ratio)
                if 'direction' in st['active']: result['warnings']=style_fit_angle(st,active(p,st,'direction')['angles'])
            elif a.cmd=='submit':
                d=load(a.file); result=dict(submit(p,st,a.stage,d)); w=style_fit_angle(st,d['angles']) if a.stage=='direction' else style_fit(d,style_of(st)) if a.stage=='script' else []
                if w: result['edit_fit']=w
            elif a.cmd=='approve': result=approve(p,st,a.stage,a.selection,a.note)
            elif a.cmd=='reopen': result=reopen(p,st,a.stage,a.note)
            elif a.cmd=='export': result=export(p,st)
            elif a.cmd=='feedback':
                check(nonempty(a.note),'Feedback required'); check(not a.format or re.fullmatch(r'F(0[1-9]|1[0-5])',a.format),'Invalid format'); log(st,'feedback',note=a.note,active=st['active'].copy(),stage=a.stage,format=a.format,vibe=current_vibe(p,st)); persist(p,st); result={'saved':True,'feedback_id':f"{st['id']}:{len(st['events'])-1}"}
            elif a.cmd=='lesson': result=record_lesson(root,p,st,a.key,a.decision,a.scope,a.note,a.evidence,a.format); result['sync']=lessons_sync(root,SKILLS_ROOT,st['profile'])
            elif a.cmd=='handoff': result=handoff(p,st,a.project,a.suite,a.force)
            elif a.cmd=='sample': result=add_sample(p,st,a.sample_id,a.file,a.source,a.title,a.rights,a.note,a.seconds)
            elif a.cmd=='clone-check':
                ss=samples(p,st); check(bool(ss),'No sample in this project'); result=clone_check(load(a.file),ss)
            elif a.cmd=='golden': result=golden(p,st,a.note,a.revoke)
        print(json.dumps(result,ensure_ascii=False,indent=2))
    except (ValueError,KeyError,TypeError,OSError,StopIteration) as e: print('ICE ERROR: '+str(e),file=sys.stderr); return 2
    return 0
if __name__=='__main__': sys.exit(main())
