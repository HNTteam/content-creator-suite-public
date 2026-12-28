import copy, json, re, tempfile, unittest
from pathlib import Path
from test_ice import ice, fixtures

def svo_fixtures(cast='narrator',fmt='F04'):
    t,d,s=fixtures(fmt,cast); s=copy.deepcopy(s); s.pop('production',None)
    for x in s['segments']: x.pop('production',None); x['delivery']='Chậm, nhấn chữ cuối'; x['beat']='Hook'; x['on_screen']='Chữ lớn ngắn'; x['voice_text']='[curious] '+x['text']
    s['deliverable']='script-vo'; s['vo']={'voice':'V01','tone':'Ấm, tỉnh','pace':'3.8 âm tiết/giây','tts_voice':'vieneu-nam-01','pronunciation':['MXV: em-ích-vê']}
    return t,d,s

class ScriptVO(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.p=ice.proj(self.root,'E01'); self.st=ice.new(self.root,'E01','neutral')
    def tearDown(self): self.tmp.cleanup()
    def through(self,data):
        for i,k in enumerate(ice.STAGES): ice.submit(self.p,self.st,k,data[i]); ice.approve(self.p,self.st,k,['T01','H01','FINAL'][i],'Synthetic test')
    def test_export_package(self):
        data=svo_fixtures(); self.through(data); out=Path(ice.export(self.p,self.st)['export'])
        for f in ['script.md','voiceover.txt','voice-script.txt','scenes.json','voice-cues.json','video-edit-brief.json','manifest.json']: self.assertTrue((out/f).exists(),f)
        self.assertFalse((out/'production-script.md').exists())
        b=ice.load(out/'video-edit-brief.json'); self.assertEqual(b['schema_version'],'ice-handoff-3'); self.assertEqual(b['production_detail'],'script_vo')
        sc=ice.load(out/'scenes.json')['scenes']; self.assertEqual(sc[0]['voiceText'],data[2]['segments'][0]['text']); self.assertEqual(sc[0]['headline'],'Chữ lớn ngắn')
        self.assertIn('Voice over liền mạch',(out/'script.md').read_text(encoding='utf-8'))
    def test_dialogue_vo(self):
        self.through(svo_fixtures('dialogue','F02')); out=Path(ice.export(self.p,self.st)['export']); self.assertEqual(len(ice.load(out/'voice-cues.json')),2)
    def test_requires_delivery(self):
        t,d,s=svo_fixtures(); s['segments'][0]['delivery']=''
        ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',s)
    def test_headline_limit(self):
        t,d,s=svo_fixtures(); s['segments'][0]['on_screen']='một hai ba bốn năm sáu bảy tám chín mười mười một'
        ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',s)
    def test_voice_must_match(self):
        t,d,s=svo_fixtures(); s['vo']['voice']='V02'
        ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',s)
    def test_video_needs_deliverable(self):
        t,d,s=svo_fixtures(); s.pop('deliverable')
        ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',s)
    def test_handoff(self):
        self.through(svo_fixtures()); ice.export(self.p,self.st); suite=self.root/'vss'
        with self.assertRaises(ValueError): ice.handoff(self.p,self.st,'tap-01',suite)
        (suite/'projects'/'tap-01'/'00-intake'/'script').mkdir(parents=True)
        r=ice.handoff(self.p,self.st,'tap-01',suite); self.assertIn('E01-voiceover.txt',r['files']); self.assertTrue((suite/'projects/tap-01/00-intake/script/E01-scenes.json').exists())
        with self.assertRaises(ValueError): ice.handoff(self.p,self.st,'tap-01',suite)
        self.assertTrue(ice.handoff(self.p,self.st,'tap-01',suite,force=True))
    def test_golden_first(self):
        self.through(svo_fixtures()); ice.golden(self.p,self.st,'Mẫu chuẩn vibe'); ctx=ice.learning_context(self.root,'neutral','script')
        self.assertTrue(ctx['approved_examples'][0]['golden']); self.assertEqual(ctx['vibe_stats']['approved_scripts'],1)
    def test_lint_pace(self):
        d={'segments':[{'id':'A','text':' '.join(['chữ']*60),'seconds':10,'on_screen':'','visual':''}]}
        self.assertTrue(any('pace' in f for f in ice.lint(d)['flags']))
        d={'segments':[{'id':'A','text':'Giá tăng 3,5%','seconds':2,'on_screen':'','visual':''}]}
        self.assertTrue(any('chữ số' in f.get('note','') for f in ice.lint(d)['flags']))

class SelfLearning(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name)
    def tearDown(self): self.tmp.cleanup()
    def fb(self,pid,note,stage='script'):
        p=ice.proj(self.root,pid); st=ice.state(p) if p.exists() else ice.new(self.root,pid,'neutral'); ice.log(st,'feedback',note=note,stage=stage,format=None,active={}); ice.persist(p,st); return p,st,f"{pid}:{len(st['events'])-1}"
    def test_suggest_repeated(self):
        self.fb('A','[00:05] Hook dài quá, cắt ngắn lại'); self.fb('B','Hook dài quá cắt ngắn lại nhé'); self.fb('B','Thích giọng kết')
        c=ice.learn_suggest(self.root,'neutral')['candidates']; self.assertEqual(len(c),1); self.assertEqual(c[0]['hits'],2); self.assertEqual(c[0]['scope'],'script')
    def test_suggest_covered(self):
        p,st,e1=self.fb('A','Hook dài quá cắt ngắn'); _,_,e2=self.fb('A','Hook dài quá cắt ngắn'); st=ice.state(p)
        ice.record_lesson(self.root,p,st,'hook-short','confirm','script','Hook dưới 12 chữ',[e1,e2]); self.assertFalse(ice.learn_suggest(self.root,'neutral')['candidates'])
    def test_lessons_sync(self):
        p,st,e=self.fb('A','Bớt giáo điều'); st=ice.state(p); ice.record_lesson(self.root,p,st,'tone','confirm','script','Không kết bằng bài học đạo lý',[e])
        skills=self.root/'skills'; f=skills/'03-vietnamese-writing-humanize/ice-human-writing/SKILL.md'; f.parent.mkdir(parents=True); f.write_text('# Skill\n',encoding='utf-8')
        r=ice.lessons_sync(self.root,skills,'neutral'); t=f.read_text(encoding='utf-8'); self.assertIn('Không kết bằng bài học đạo lý',t); self.assertIn('lessons:end',t)
        self.assertIn('Không kết bằng',(self.root/'LESSONS.md').read_text(encoding='utf-8'))
        st=ice.state(p); ice.record_lesson(self.root,p,st,'tone','revoke','script','Bỏ',[]); ice.lessons_sync(self.root,skills,'neutral'); t=f.read_text(encoding='utf-8')
        self.assertNotIn('Không kết bằng',t); self.assertEqual(t.count('lessons:start'),1)
    def test_lessons_sync_keeps_shipped(self):
        rels=ice.LESSON_SKILLS['script']; skills=self.root/'skills'; src=Path(ice.__file__).resolve().parents[1]
        for rel in rels: (skills/rel).parent.mkdir(parents=True); (skills/rel).write_bytes((src/rel).read_bytes())
        keys=lambda rel: re.findall(r'_\(key ([^;]+);',(skills/rel).read_text(encoding='utf-8'))
        shipped=keys(rels[0]); self.assertEqual(len(shipped),4)
        r=ice.lessons_sync(self.root,skills,'neutral'); self.assertEqual(r['skills_updated'],[]) # workspace trống: không đổi gì
        p,st,e=self.fb('A','Bớt giáo điều'); st=ice.state(p); ice.record_lesson(self.root,p,st,'tone','confirm','script','Luật một',[e]); ice.lessons_sync(self.root,skills,'neutral')
        for rel in rels: self.assertEqual(keys(rel),shipped+['tone'])
        st=ice.state(p); ice.record_lesson(self.root,p,st,'tone','confirm','script','Luật hai',[e]); ice.lessons_sync(self.root,skills,'neutral'); ice.lessons_sync(self.root,skills,'neutral')
        t=(skills/rels[0]).read_text(encoding='utf-8'); self.assertEqual(keys(rels[0]),shipped+['tone']); self.assertIn('Luật hai',t); self.assertNotIn('Luật một',t)
        st=ice.state(p); ice.record_lesson(self.root,p,st,shipped[0],'revoke','script','Không hợp kênh',[])
        st=ice.state(p); ice.record_lesson(self.root,p,st,'tone','revoke','script','Bỏ',[]); ice.lessons_sync(self.root,skills,'neutral')
        for rel in rels: self.assertEqual(keys(rel),shipped[1:])
    def test_edit_room(self):
        f=self.root/'vss/studio-library/learned/lessons.json'; f.parent.mkdir(parents=True)
        f.write_text(json.dumps({'lessons':[{'id':'x','skill':'auto-sound-design','text':'Nhạc nền to quá','hits':3},{'id':'y','skill':'vieneu-tts-voice','text':'Giọng đọc nhanh quá ở hook','hits':2}]}),encoding='utf-8')
        r=ice.edit_room_lessons(self.root/'vss'); self.assertEqual([x['id'] for x in r],['y']); self.assertTrue(r[0]['mandatory'])
        self.assertEqual(ice.edit_room_lessons(self.root/'missing'),[])
if __name__=='__main__': unittest.main()
