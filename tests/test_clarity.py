import copy, tempfile, unittest
from pathlib import Path
from test_ice import ice, fixtures
from test_script_vo import svo_fixtures

class Clarity(unittest.TestCase):
    def setUp(self): self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.p=ice.proj(self.root,'E01'); self.st=ice.new(self.root,'E01','neutral')
    def tearDown(self): self.tmp.cleanup()
    def to_g2(self,d):
        t=fixtures()[0]; ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d)
    def test_angle_requires_clarity(self):
        _,d,_=svo_fixtures(); d['angles'][0].pop('clarity')
        with self.assertRaises(ValueError): self.to_g2(d)
    def test_angle_ease(self):
        _,d,_=svo_fixtures(); d['angles'][0]['clarity']['ease']='rất cao'
        with self.assertRaises(ValueError): self.to_g2(d)
    def g3(self,s):
        _,d,_=svo_fixtures(); self.to_g2(d); ice.approve(self.p,self.st,'direction','H01','ok'); ice.submit(self.p,self.st,'script',s)
    def test_script_requires_clarity(self):
        s=svo_fixtures()[2]; s.pop('clarity')
        with self.assertRaises(ValueError): self.g3(s)
    def test_too_many_numbers(self):
        s=svo_fixtures()[2]; s['clarity']['key_numbers']=['1','2','3','4','5','6']
        with self.assertRaises(ValueError): self.g3(s)
    def test_qa_clarity(self):
        s=svo_fixtures()[2]; s['qa']['clarity']=False
        with self.assertRaises(ValueError): self.g3(s)
    def test_review_shows_clarity(self):
        s=svo_fixtures()[2]; self.g3(s); self.assertIn('Câu hỏi của người xem',ice.scriptvo_md(s,'DRAFT'))
    def test_legacy_export_without_clarity(self):
        # approved before V1.2 (no clarity) must still export
        s=svo_fixtures()[2]; self.g3(s); ice.approve(self.p,self.st,'script','FINAL','ok')
        f=ice.path(self.p,'script',self.st['active']['script']); d=ice.load(f); d.pop('clarity'); d['qa'].pop('clarity'); ice.save(f,d); h=ice.sha(f)
        self.st['active']['script']['sha256']=h; self.st['approvals']['script']['sha256']=h; self.assertTrue(ice.export(self.p,self.st))
    def test_number_density(self):
        d={'segments':[{'id':'A','text':'chín mươi lăm nghìn bảy mươi ba nghìn ba mươi gam sáu trăm đồng hai nghìn mười phần trăm ba phần trăm','seconds':10,'on_screen':'','visual':''}]}
        self.assertTrue(any('numbers_per_minute' in f for f in ice.lint(d)['flags']))
    def test_golden_revoke(self):
        s=svo_fixtures()[2]; self.g3(s); ice.approve(self.p,self.st,'script','FINAL','ok'); ice.golden(self.p,self.st,'mẫu'); ice.golden(self.p,self.st,'khó hiểu',revoke=True)
        self.assertFalse(ice.learning_context(self.root,'neutral','script')['approved_examples'][0]['golden'])
if __name__=='__main__': unittest.main()
