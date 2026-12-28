import unittest
from test_ice import ice

class Learning(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.st=ice.new(self.root,'A','neutral'); self.p=ice.proj(self.root,'A')
    def tearDown(self): self.tmp.cleanup()
    def note(self,stage='script',fmt=None):
        ice.log(self.st,'feedback',note='Bớt giáo điều',stage=stage,format=fmt,active={}); ice.persist(self.p,self.st); return 'A:'+str(len(self.st['events'])-1)
    def ctx(self,stage='script',fmt=None,profile='neutral'): return ice.learning_context(self.root,profile,stage,fmt)
    def test_persistence(self):
        self.note(); self.assertEqual(self.ctx()['feedback_count'],1); self.assertEqual(len(self.ctx()['recent_feedback']),1)
    def test_scope(self):
        self.note('direction'); self.assertFalse(self.ctx()['recent_feedback'])
    def test_format(self):
        self.note(fmt='F01'); self.assertFalse(self.ctx(fmt='F02')['recent_feedback']); self.assertTrue(self.ctx(fmt='F01')['recent_feedback'])
    def test_profile(self):
        self.note(); self.assertEqual(self.ctx(profile='other')['feedback_count'],0)
    def test_confirm_revoke(self):
        e=self.note(); self.assertFalse(self.ctx()['confirmed_rules']); ice.record_lesson(self.root,self.p,self.st,'tone','confirm','script','Bớt giáo điều',[e]); self.assertEqual(len(self.ctx()['confirmed_rules']),1); ice.record_lesson(self.root,self.p,self.st,'tone','revoke','script','Bỏ',[]); self.assertFalse(self.ctx()['confirmed_rules'])
    def test_bad_evidence(self):
        with self.assertRaises(ValueError): ice.record_lesson(self.root,self.p,self.st,'tone','confirm','script','Rule',['A:999'])
    def test_bound(self):
        for _ in range(12): self.note()
        self.assertEqual(len(self.ctx()['recent_feedback']),8); self.assertEqual(self.ctx()['feedback_count'],12)
    def test_legacy(self):
        ice.log(self.st,'feedback',note='old',active={}); ice.persist(self.p,self.st); self.assertEqual(len(self.ctx()['recent_feedback']),1)
