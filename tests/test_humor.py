import tempfile, unittest
from pathlib import Path
from test_ice import ice
from test_script_vo import svo_fixtures
class Humor(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); r=Path(self.tmp.name); self.p=ice.proj(r,'E01'); self.st=ice.new(r,'E01','neutral'); t,d,self.s=svo_fixtures()
        ice.submit(self.p,self.st,'topic',t); ice.approve(self.p,self.st,'topic','T01','ok'); ice.submit(self.p,self.st,'direction',d); ice.approve(self.p,self.st,'direction','H01','ok')
        self.j={'segment':self.s['segments'][0]['id'],'type':'nghich-ly','line':'câu kiểm thử','serves':'Nhớ ý chính'}
    def tearDown(self): self.tmp.cleanup()
    def go(self): return ice.submit(self.p,self.st,'script',self.s)
    def bad(self):
        with self.assertRaises(ValueError): self.go()
    def test_ok(self): self.s['humor']={'level':3,'jokes':[self.j]}; self.go(); self.assertIn('Nhớ ý chính',ice.scriptvo_md(self.s,'DRAFT'))
    def test_missing(self): self.s.pop('humor'); self.bad()
    def test_stacked(self): self.s['humor']={'level':3,'jokes':[self.j,self.j]}; self.bad()
    def test_type(self): self.j['type']='meme'; self.s['humor']={'level':3,'jokes':[self.j]}; self.bad()
    def test_line(self): self.j['line']='không có trong lời'; self.s['humor']={'level':3,'jokes':[self.j]}; self.bad()
    def test_serves(self): self.j['serves']=''; self.s['humor']={'level':3,'jokes':[self.j]}; self.bad()
    def test_qa(self): self.s['qa']['humor']=False; self.bad()
    def test_lint(self):
        f=lambda t: [x for x in ice.lint({'segments':[{'id':'A','text':t,'seconds':3}]})['flags'] if 'cheap_humor' in x]
        self.assertTrue(f('Ví tôi khóc thét')); self.assertFalse(f('Chưa đủ mua cái ly nhựa đựng nó'))
if __name__=='__main__': unittest.main()
