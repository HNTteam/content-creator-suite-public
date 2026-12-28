import copy, importlib.util, json, subprocess, sys, tempfile, unittest
from pathlib import Path
ENGINE=Path(__file__).resolve().parents[1]/'engine/ice.py'
spec=importlib.util.spec_from_file_location('ice',ENGINE); ice=importlib.util.module_from_spec(spec); spec.loader.exec_module(ice)

def fixtures(fmt='F01',cast='solo',expert=False):
    # Synthetic test data only; never a real source or an actual editorial approval.
    source='https://fixture.test/evidence'
    t={'as_of':'2026-12-17','coverage':'SYNTHETIC TEST','topics':[{'id':'T01','title':'Chủ đề kiểm thử','pillar':'C01','why_now':'Fixture','angle':'Fixture','kind':'evergreen','confidence':'medium','signals':[{'url':source,'observed':'2026-12-17','published':'unknown','signal':'Fixture','region':'VN'}],'scores':dict.fromkeys(ice.SCORE,5),'opportunity':90}]}
    hook='Đây là câu kiểm thử.'; sec=0 if fmt=='F15' else 60
    a={'id':'H01','hook':hook,'premise':'Fixture','takeaway':'Fixture','format':fmt,'cast_mode':cast,'voice':'V01','style':'fixture','visual':'Fixture','seconds':sec,'claim_ids':['K01'],'beats':['Fixture'],'clarity':{'question':'Vì sao?','answer':'Vì thế này.','steps':['Bước 1','Bước 2'],'ease':'cao'}}
    d={'topic_id':'T01','question':'Fixture','limits':'Synthetic','expert_required':expert,'sources':[{'id':'S01','title':'Fixture','url':source,'published':'unknown','accessed':'2026-12-17','locator':'Fixture','evidence':'Fixture'}],'claims':[{'id':'K01','statement':'Ví dụ giả định','kind':'illustration','status':'illustrative','source_ids':[],'context':'Fixture'}],'angles':[a]}
    speakers={'solo':['HOST'],'narrator':['NARRATOR'],'dialogue':['A','B'],'multi':['A','B','C'],'none':['TEXT' if fmt=='F15' else 'NONE']}[cast]
    ss=[{'id':f'SC{i+1}','speaker':sp,'seconds':sec//len(speakers),'text':'' if sp=='NONE' else hook if i==0 else 'Câu tiếp.','visual':'Fixture','on_screen':hook if sp=='NONE' else '', 'claim_ids':['K01']} for i,sp in enumerate(speakers)]
    script={'angle_id':'H01','title':'Fixture','format':fmt,'cast_mode':cast,'hook':hook,'review_notes':'Fixture','segments':ss,'qa':{**dict.fromkeys(ice.QA,True),'clarity':True,'humor':True,'score':90,'notes':'Synthetic QA'},'clarity':{'question':'Vì sao?','answer':'Vì thế này.','steps':['Bước 1','Bước 2'],'key_numbers':['23%'],'terms':['cà phê nhân: hạt chưa rang']},'humor':{'level':0,'jokes':[]},'expert_review':{'reviewer':'Fixture','date':'2026-12-17','confirmation':'Synthetic approval'} if expert else None,'platform_copy':dict.fromkeys(['tiktok','facebook','youtube','thumbnail'],'Fixture')}
    if fmt!='F15':
        script['production']={'schema_version':'ice-production-1','aspect_ratio':'9:16','resolution':'1080x1920','visual_style':'Fixture','audio_direction':'Fixture','subtitle_style':'Fixture','continuity':'Fixture','cast':[{'id':sp,'role':'Fixture','presence':'voice_only' if cast=='narrator' else 'both','appearance':'Fixture','wardrobe':'Fixture','voice':'Fixture','reference':'Pending'} for sp in speakers if sp!='NONE'],'locations':[{'id':'L01','name':'Fixture','setting':'Fixture','time':'Fixture','lighting':'Fixture','props':'Fixture','reference':'Pending'}]}
        for x in ss:
            x['production']={'scene_id':'S01','location_id':'L01','purpose':'Fixture','characters':[{'id':x['speaker'],'action':'Fixture','expression':'Fixture'}] if cast not in ['narrator','none'] else [],'shot':'Fixture','camera':'Fixture','transition':'Fixture','delivery':'Fixture','music':'None','sfx':'None','subtitles':'Fixture','continuity':'Fixture','assets':[]}
    return t,d,script

class Workflow(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.p=ice.proj(self.root,'E01'); self.st=ice.new(self.root,'E01','neutral')
    def tearDown(self): self.tmp.cleanup()
    def through(self,fmt='F01',cast='solo',expert=False,stage=2):
        data=fixtures(fmt,cast,expert)
        for i in range(stage+1):
            k=ice.STAGES[i]; ice.submit(self.p,self.st,k,data[i]); ice.approve(self.p,self.st,k,['T01','H01','FINAL'][i],'Synthetic test')
        return data
    def test_solo(self):
        _,_,d=self.through(); p=Path(ice.export(self.p,self.st)['export']); self.assertEqual((p/'voiceover.txt').read_text().strip(),d['segments'][0]['text']); self.assertEqual(ice.load(p/'manifest.json')['status'],'APPROVED_SCRIPT_ONLY'); self.assertTrue(all(ice.sha(p/k)==v for k,v in ice.load(p/'manifest.json')['files'].items()))
    def test_dialogue(self): self.through('F02','dialogue'); self.assertTrue(ice.export(self.p,self.st))
    def test_multi(self): self.through('F03','multi'); self.assertTrue(ice.export(self.p,self.st))
    def test_narrator(self): self.through('F04','narrator'); self.assertTrue(ice.export(self.p,self.st))
    def test_written(self):
        self.through('F15','none'); p=Path(ice.export(self.p,self.st)['export']); self.assertEqual((p/'voiceover.txt').read_text(),''); self.assertEqual(ice.load(p/'video-edit-brief.json')['medium'],'written')
    def test_silent(self):
        self.through('F10','none'); p=Path(ice.export(self.p,self.st)['export']); self.assertEqual((p/'voiceover.txt').read_text(),'')
    def test_skip_gate(self):
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'direction',fixtures()[1])
    def test_export_unapproved(self):
        self.through(stage=1); ice.submit(self.p,self.st,'script',fixtures()[2]);
        with self.assertRaises(ValueError): ice.export(self.p,self.st)
    def test_approval_note(self):
        ice.submit(self.p,self.st,'topic',fixtures()[0]);
        with self.assertRaises(ValueError): ice.approve(self.p,self.st,'topic','T01',' ')
    def test_topic_threshold(self):
        t=fixtures()[0]; t['topics'][0]['scores']['brand']=3; ice.submit(self.p,self.st,'topic',t);
        with self.assertRaises(ValueError): ice.approve(self.p,self.st,'topic','T01','test')
    def test_no_evidence_hot(self):
        t=fixtures()[0]; t['topics'][0].update(kind='hot',signals=[])
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'topic',t)
    def test_no_evidence_evergreen_approval(self):
        t=fixtures()[0]; t['topics'][0]['signals']=[]; ice.submit(self.p,self.st,'topic',t)
        with self.assertRaises(ValueError): ice.approve(self.p,self.st,'topic','T01','test')
    def test_uncertain_claim(self):
        self.through(stage=0); d=fixtures()[1]; d['claims'][0]['status']='uncertain'
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'direction',d)
    def test_verified_claim_requires_source(self):
        self.through(stage=0); d=fixtures()[1]; d['claims'][0].update(kind='fact',status='verified')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'direction',d)
    def test_hook_mismatch(self):
        self.through(stage=1); d=fixtures()[2]; d['segments'][0]['text']='Changed hook'
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_claim_mismatch(self):
        self.through(stage=1); d=fixtures()[2]; d['segments'][0]['claim_ids']=['K99']
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_cast_mismatch(self):
        self.through(stage=1); d=fixtures()[2]; d['segments'][0]['seconds']=30; d['segments'].append({**d['segments'][0],'id':'SC02','speaker':'OTHER'})
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_duration_mismatch(self):
        self.through(stage=1); d=fixtures()[2]; d['segments'][0]['seconds']=61
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_qa_fail(self):
        self.through(stage=1); d=fixtures()[2]; d['qa']['facts']=False; d['qa']['score']=100
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_expert(self):
        self.through(expert=True,stage=1); d=fixtures(expert=True)[2]; d['expert_review']=None
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
        ice.submit(self.p,self.st,'script',fixtures(expert=True)[2])
    def test_tamper(self):
        self.through(); f=ice.path(self.p,'script',self.st['active']['script']); f.write_text('{}')
        with self.assertRaises(ValueError): ice.export(self.p,self.st)
    def test_reopen_invalidates_downstream(self):
        t,d,s=self.through(); ice.reopen(self.p,self.st,'direction','change angle'); self.assertEqual(list(self.st['approvals']),['topic']); self.assertTrue((self.p/'revisions/script/v001.json').exists()); ice.submit(self.p,self.st,'direction',d); self.assertEqual(self.st['active']['direction']['revision'],2)
        with self.assertRaises(ValueError): ice.export(self.p,self.st)
    def test_approved_immutable(self):
        self.through();
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',fixtures()[2])
    def test_export_immutable(self):
        self.through(); ice.export(self.p,self.st)
        with self.assertRaises(ValueError): ice.export(self.p,self.st)
    def test_resume_history(self):
        self.through(); st=ice.state(self.p); self.assertEqual(st['approvals']['script']['selection'],'FINAL'); self.assertEqual(ice.history(self.root)[0]['format'],'F01')
    def test_cache_cli(self):
        f=self.root/'d.json'; ice.save(f,{'test':True}); base=[sys.executable,str(ENGINE),'--root',str(self.root)]
        subprocess.run(base+['cache-put','example',str(f),'--ttl-hours','1'],check=True,capture_output=True); result=json.loads(subprocess.check_output(base+['cache-get','example'])); self.assertTrue(result['hit']); p=self.root/'cache/example.json'; d=ice.load(p); d['expires']='2000-01-01T00:00:00+00:00'; ice.save(p,d); self.assertFalse(json.loads(subprocess.check_output(base+['cache-get','example']))['hit'])
    def test_lint_non_mutating(self):
        d=fixtures()[2]; d['segments'][0]['text']='Trong bối cảnh thử.'; snapshot=copy.deepcopy(d); self.assertTrue(ice.lint(d)['flags']); self.assertEqual(snapshot,d)
    def test_path_id(self):
        with self.assertRaises(ValueError): ice.proj(self.root,'../escape')
    def brief(self):
        t=fixtures()[0]; t.update(input_mode='user_brief',user_brief={'request':'Làm video về cà phê, độc thoại','constraints':['Độc thoại'],'references':[]}); t['topics'][0].update(signals=[],kind='uncertain'); return t
    def test_direct_brief_full_flow(self):
        t=self.brief(); _,d,s=fixtures(); ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','Đúng ý'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','Chốt'); ice.submit(self.p,self.st,'script',s); ice.approve(self.p,self.st,'script','FINAL','Duyệt'); out=Path(ice.export(self.p,self.st)['export']); self.assertEqual(ice.load(out/'topic.json')['user_brief'],t['user_brief']); self.assertEqual(ice.history(self.root)[0]['input_mode'],'user_brief')
    def test_brief_requires_request(self):
        t=self.brief(); t['user_brief']['request']=' '
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'topic',t)
    def test_brief_requires_one_topic(self):
        t=self.brief(); t['topics'].append({**t['topics'][0],'id':'T02'})
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'topic',t)
    def test_brief_hot_requires_signal(self):
        t=self.brief(); t['topics'][0]['kind']='hot'
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'topic',t)
    def test_brief_quality_gate_unchanged(self):
        t=self.brief(); t['topics'][0]['scores']['verification']=3; ice.submit(self.p,self.st,'topic',t)
        with self.assertRaises(ValueError): ice.approve(self.p,self.st,'topic','T01','test')
    def test_switch_to_brief(self):
        self.through(); ice.reopen(self.p,self.st,'topic','Change to own brief'); ice.submit(self.p,self.st,'topic',self.brief()); self.assertEqual(self.st['active']['topic']['revision'],2); self.assertEqual(self.st['approvals'],{}); self.assertTrue((self.p/'revisions/script/v001.json').exists())
        with self.assertRaises(ValueError): ice.export(self.p,self.st)
    def test_brief_still_requires_approval(self):
        ice.submit(self.p,self.st,'topic',self.brief())
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'direction',fixtures()[1])
    def test_brief_verified_claim_still_requires_source(self):
        ice.submit(self.p,self.st,'topic',self.brief()); ice.approve(self.p,self.st,'topic','T01','test'); d=fixtures()[1]; d['claims'][0].update(kind='fact',status='verified')
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'direction',d)
    def test_detailed_export_and_review(self):
        _,_,d=self.through('F02','dialogue'); out=Path(ice.export(self.p,self.st)['export']); brief=ice.load(out/'video-edit-brief.json'); self.assertEqual(brief['schema_version'],'ice-handoff-2'); self.assertEqual(brief['segments'][1]['start_seconds'],30); self.assertEqual(brief['segments'][1]['end_seconds'],60); self.assertEqual(brief['production'],d['production']); self.assertEqual(ice.load(out/'voice-cues.json')[1]['speaker'],'B'); self.assertIn('00:30–01:00',(out/'production-script.md').read_text()); self.assertTrue((out/'shot-list.csv').exists()); self.assertTrue(all(ice.sha(out/k)==v for k,v in ice.load(out/'manifest.json')['files'].items()))
    def test_missing_production(self):
        self.through(stage=1); d=fixtures()[2]; del d['production']
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_missing_segment_production(self):
        self.through(stage=1); d=fixtures()[2]; del d['segments'][0]['production']
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_unknown_location(self):
        self.through(stage=1); d=fixtures()[2]; d['segments'][0]['production']['location_id']='L99'
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_unknown_character(self):
        self.through(stage=1); d=fixtures()[2]; d['segments'][0]['production']['characters'][0]['id']='UNKNOWN'
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_voice_only_not_visible(self):
        self.through('F04','narrator',stage=1); d=fixtures('F04','narrator')[2]; d['segments'][0]['production']['characters']=[{'id':'NARRATOR','action':'Fixture','expression':'Fixture'}]
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_bad_ratio(self):
        self.through(stage=1); d=fixtures()[2]; d['production']['resolution']='1920x1080'
        with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',d)
    def test_silent_cutaway_in_spoken_script(self):
        self.through(stage=1); d=fixtures()[2]; x=d['segments'][0]; x['seconds']=55; y=copy.deepcopy(x); y.update(id='SC02',speaker='NONE',text='',seconds=5); y['production']['characters']=[]; d['segments'].append(y); ice.submit(self.p,self.st,'script',d); ice.approve(self.p,self.st,'script','FINAL','Synthetic'); out=Path(ice.export(self.p,self.st)['export']); self.assertEqual(len(ice.load(out/'voice-cues.json')),1)
    def test_draft_review_no_approval(self):
        self.through(stage=1); ice.submit(self.p,self.st,'script',fixtures()[2]); output=subprocess.check_output([sys.executable,str(ENGINE),'--root',str(self.root),'review','E01'],encoding='utf-8'); self.assertIn('DRAFT_FOR_G3',output); self.assertIn('SC1',output); self.assertNotIn('script',ice.state(self.p)['approvals'])
    def test_legacy_approval_export(self):
        from unittest.mock import patch
        self.through(stage=1); d=fixtures()[2]; del d['production']; del d['segments'][0]['production']; validate=ice.script
        with patch.object(ice,'script',side_effect=lambda d,a,e:validate(d,a,e,False)):
            ice.submit(self.p,self.st,'script',d); ice.approve(self.p,self.st,'script','FINAL','Synthetic legacy')
        out=Path(ice.export(self.p,self.st)['export']); self.assertEqual(ice.load(out/'manifest.json')['production_detail'],'legacy_basic'); self.assertFalse((out/'production-script.md').exists())
    def test_written_no_video_files(self):
        self.through('F15','none'); out=Path(ice.export(self.p,self.st)['export']); self.assertFalse((out/'production-script.md').exists()); self.assertFalse((out/'shot-list.csv').exists())
if __name__=='__main__': unittest.main()
