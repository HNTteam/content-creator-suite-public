import copy, tempfile, unittest
from pathlib import Path
from test_ice import ice
from test_script_vo import svo_fixtures

def seg(voice,text=None,speaker='CAU',i='SC01'): return {'id':i,'speaker':speaker,'seconds':10,'text':text or ice.plain(voice),'voice_text':voice,'on_screen':'','visual':'x'}
def doc(*segs): return {'deliverable':'script-vo','segments':list(segs)}

class EmotionTags(unittest.TestCase):
    def bad(self,part,*segs):
        with self.assertRaises(ValueError) as e: ice.emotion_script(doc(*segs))
        self.assertIn(part,str(e.exception))
    def test_accepts_supported_syntax(self):
        ice.emotion_script(doc(seg('[pause] [whispers, playful] Nghe nè, [emph]ba mươi nghìn[/emph] thôi. [laughs] [vui] Rẻ mà!')))
        ice.emotion_script(doc(seg('[tỉnh bơ] Ừ. [pause 0.7s] [slow]Từ từ[/slow] đã.')))
    def test_words_must_match(self): self.bad('differs from text',seg('[happy] Giá tăng mạnh.','Giá tăng.'))
    def test_unknown_tag_suggests(self): self.bad('Có phải [excited]',seg('[excitd] Trời ơi!','Trời ơi!'))
    def test_sound_belongs_to_edit(self): self.bad('visual',seg('[footsteps] [happy] Chào.','Chào.'))
    def test_line_opens_with_emotion(self): self.bad('starts with',seg('Chào [happy] bạn.','Chào bạn.'))
    def test_clean_text_has_no_tag(self): self.bad('stays clean',seg('[happy] Chào.','[happy] Chào.'))
    def test_unclosed_span(self): self.bad('missing [/emph]',seg('[happy] Rẻ [emph]lắm.','Rẻ lắm.'))
    def test_missing_voice_text(self): self.bad('missing voice_text',seg('','Chào.'))
    def test_two_speakers_in_one_segment(self):
        d=doc(seg('CAU: [surprised] Ủa, hai mươi mà?\nCUNG: [deadpan] Ừ, hồi nãy chưa mưa.','Ủa, hai mươi mà? Ừ, hồi nãy chưa mưa.'),seg('[deadpan] Giờ ba mươi.',speaker='CUNG',i='SC02'))
        ice.emotion_script(d); f=ice.tagged_files(d)
        self.assertEqual(f['voice-tagged.txt'].splitlines(),['cau: [surprised] Ủa, hai mươi mà?','cung: [deadpan] Ừ, hồi nãy chưa mưa.','cung: [deadpan] Giờ ba mươi.'])
        self.assertEqual(f['voice-tagged-vi.txt'].splitlines()[0],'cau: [ngạc nhiên] Ủa, hai mươi mà?')
    def test_colon_in_speech_is_not_a_speaker(self): ice.emotion_script(doc(seg('[happy] Mình nói: rẻ lắm.')))
    def test_fallback_keeps_delivery_then_last_emotion(self):
        t=ice.emotion_tags(); self.assertEqual(ice.vi_tags('[whispers, playful] A',t),'[thì thầm] A'); self.assertEqual(ice.vi_tags('[happy, sad] A',t),'[buồn] A'); self.assertEqual(ice.vi_tags('[shouts] A',t),'A')
    def test_every_tag_has_unique_name(self):
        rows=ice.load(ice.SKILLS_ROOT/'engine/emotion-tags.json')['tags']; names=[n for x in rows for n in [x['tag'],*x['aliases']]]; self.assertEqual(len(names),len(set(names)))
    def test_lint_hints(self):
        keys=lambda d:{k for f in ice.lint(d)['flags'] for k in f}
        self.assertIn('same_emotion_run',keys(doc(*[seg('[happy] Chào bạn.',i=f'SC{i}') for i in range(4)])))
        self.assertIn('emotion_changes',keys(doc(seg('[happy] A. [sad] B. [angry] C. [curious] D.'))))
        self.assertIn('emotion_tags',keys(doc(seg('[zzz] A.','A.'))))

class EmotionFlow(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.p=ice.proj(self.root,'E01'); self.st=ice.new(self.root,'E01','neutral')
    def tearDown(self): self.tmp.cleanup()
    def upto_script(self):
        t,d,s=svo_fixtures(); ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok'); return s
    def test_submit_requires_tags(self):
        s=self.upto_script(); s['segments'][0].pop('voice_text')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',s)
    def test_package_and_learning(self):
        s=self.upto_script(); ice.submit(self.p,self.st,'script',s); ice.approve(self.p,self.st,'script','FINAL','ok'); out=Path(ice.export(self.p,self.st)['export'])
        self.assertTrue((out/'voice-tagged.txt').read_text(encoding='utf-8').startswith('[curious] ')); self.assertNotIn('[',(out/'voiceover.txt').read_text(encoding='utf-8'))
        self.assertNotIn('[',(out/'voice-script.txt').read_text(encoding='utf-8')); self.assertIn('Mạch cảm xúc',(out/'script.md').read_text(encoding='utf-8'))
        self.assertEqual(ice.vibe_stats(self.root,'neutral')['emotion_tags'],{'curious':1})
    def test_old_approved_script_still_exports(self):
        s=copy.deepcopy(self.upto_script()); keep=ice.emotion_script
        for x in s['segments']: x.pop('voice_text')
        try: ice.emotion_script=lambda d:None; ice.submit(self.p,self.st,'script',s)
        finally: ice.emotion_script=keep
        ice.approve(self.p,self.st,'script','FINAL','ok'); out=Path(ice.export(self.p,self.st)['export']); self.assertFalse((out/'voice-tagged.txt').exists()); self.assertTrue((out/'voice-script.txt').exists())
if __name__=='__main__': unittest.main()
