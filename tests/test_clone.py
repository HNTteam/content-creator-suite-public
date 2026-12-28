import json, tempfile, unittest
from pathlib import Path
from test_ice import ice
from test_script_vo import svo_fixtures
class Clone(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.r=Path(self.tmp.name); self.p=ice.proj(self.r,'E01'); self.st=ice.new(self.r,'E01','neutral'); t,d,self.s=svo_fixtures()
        ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok')
        self.s['clone']={'mode':'cong-thuc','samples':['M01'],'kept':['kiểu hook'],'changed':['câu chữ']}
    def tearDown(self): self.tmp.cleanup()
    def file(self,name,text): f=self.r/name; f.write_text(text,encoding='utf-8'); return f
    def add(self,text='Một video hoàn toàn khác nói về chuyện trồng rau.',rights='tham-khao',note=None,sid='M01'): return ice.add_sample(self.p,self.st,sid,self.file('a.txt',text),'https://mau.vn/1','Mẫu',rights,note,20)
    def go(self):
        for x in self.s['segments']: x['voice_text']='[curious] '+x['text']
        return ice.submit(self.p,self.st,'script',self.s)
    def voice(self):
        self.s['segments'][0]['text']+=' Sáng nay ra chợ mua một ký cà chua mà giá đã tăng gấp đôi so với tuần trước rồi.'; return self.s['segments'][0]['text']
    def test_formula_ok(self): self.add(); self.go(); self.assertIn('Clone từ video mẫu',ice.scriptvo_md(self.s,'DRAFT'))
    def test_copy_blocked(self):
        self.add(self.voice())
        with self.assertRaisesRegex(ValueError,'Too close to sample M01'): self.go()
    def test_owned_copy_allowed(self):
        self.add(self.voice(),'so-huu','Video của kênh mình'); self.s['clone']['mode']='ban-cua-minh'; self.go()
    def test_owned_needs_note(self):
        with self.assertRaises(ValueError): self.add(rights='so-huu')
    def test_owned_mode_needs_rights(self):
        self.add(); self.s['clone']['mode']='ban-cua-minh'
        with self.assertRaises(ValueError): self.go()
    def test_unlisted_sample_still_checked(self):
        self.add(); self.add(self.voice(),sid='M02')
        with self.assertRaisesRegex(ValueError,'M02'): self.go()
    def test_block_required(self):
        self.add(); self.s.pop('clone')
        with self.assertRaises(ValueError): self.go()
    def test_block_without_sample(self):
        with self.assertRaises(ValueError): self.go()
    def test_tampered_sample(self):
        self.add(); (self.p/'samples/M01.json').write_text('{}',encoding='utf-8')
        with self.assertRaisesRegex(ValueError,'integrity'): self.go()
    def test_locked_after_script(self):
        self.add(); self.go()
        with self.assertRaises(ValueError): self.add(sid='M02')
    def test_words_json(self):
        w=[{'w':'Giá','start':0.0,'end':0.3,'p':0.9},{'w':'giảm.','start':0.3,'end':0.6,'p':0.4},{'w':'Vì','start':2.0,'end':2.2,'p':0.9},{'w':'sao?','start':2.2,'end':2.5,'p':0.9}]
        s,dur,weak,lang=ice.read_transcript(self.file('w.json',json.dumps({'durationSec':3,'language':'vi','words':w})))
        m=ice.sample_metrics(s,dur); self.assertEqual([x['text'] for x in s],['Giá giảm.','Vì sao?']); self.assertEqual(weak[0]['word'],'giảm.'); self.assertEqual((m['questions'],m['syllables'],len(m['long_pauses']),lang),(1,4,1,'vi'))
    def test_srt(self):
        s,dur,_,_=ice.read_transcript(self.file('a.srt','1\n00:00:01,000 --> 00:00:02,500\nGiá cà phê\n\n2\n00:00:02,500 --> 00:01:04,000\ngiảm rồi.\n'))
        self.assertEqual((s[0]['start'],dur,s[0]['text']),(1.0,64.0,'Giá cà phê giảm rồi.'))
    def test_vtt_rolling_captions(self):
        s,_,_,_=ice.read_transcript(self.file('a.vtt','WEBVTT\n\n00:01.000 --> 00:02.000\ngiá <c>cà phê</c>\n\n00:02.000 --> 00:03.000\ngiá cà phê\ngiảm rồi\n'))
        self.assertEqual(s[0]['text'],'giá cà phê giảm rồi')
    def test_txt_needs_seconds(self):
        with self.assertRaises(ValueError): ice.read_transcript(self.file('b.txt','Xin chào.'))
if __name__=='__main__': unittest.main()
