import unittest,tempfile,copy
from pathlib import Path
from test_ice import ice,fixtures
class Guided(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory(); self.root=Path(self.tmp.name); self.p=ice.proj(self.root,'G1'); self.st=ice.new(self.root,'G1','cung-va-cau',True); self.t,self.d,self.s=fixtures(); self.t['input_mode']='scoped_discovery'; self.t['user_brief']={'request':'Cà phê','constraints':[],'references':[]}; self.t['guided']={'request':'Cà phê','scope':'Cà phê','constraints':[],'exclusions':['Không liên quan'],'recommended':'T01'}; self.t['topics'][0].update(tier='CORE',vibe='VB01',scope_link='Fixture',scope_check={'passed':True,'rationale':'Fixture'}); self.d['scope_check']=self.s['scope_check']={'passed':True,'rationale':'Fixture'}; self.d['angles'][0]['vibe']=self.s['vibe']='VB01'
 def tearDown(self): self.tmp.cleanup()
 def topic(self): ice.submit(self.p,self.st,'topic',self.t); ice.approve(self.p,self.st,'topic','T01','Synthetic choice')
 def test_full(self):
  self.topic(); ice.submit(self.p,self.st,'direction',self.d); ice.approve(self.p,self.st,'direction','H01','Synthetic choice'); ice.submit(self.p,self.st,'script',self.s); ice.approve(self.p,self.st,'script','FINAL','Synthetic approval'); self.assertTrue(ice.export(self.p,self.st)); self.assertEqual(len(ice.learning_context(self.root,'cung-va-cau','topic',vibe='VB01')['recent_feedback']),1)
 def test_missing_contract(self):
  with self.assertRaises(ValueError): ice.submit(self.p,self.st,'topic',fixtures()[0])
 def test_scope_fail(self):
  self.t['topics'][0]['scope_check']['passed']=False
  with self.assertRaises(ValueError): self.topic()
 def test_tier(self):
  self.t['topics'][0]['vibe']='VB02'
  with self.assertRaises(ValueError): self.topic()
 def test_order(self):
  x=copy.deepcopy(self.t['topics'][0]); x.update(id='T02',tier='EXPLORER',vibe='VB02'); self.t['topics'].insert(0,x)
  with self.assertRaises(ValueError): self.topic()
 def test_multiple(self):
  x=copy.deepcopy(self.t['topics'][0]); x.update(id='T02',tier='EXPLORER',vibe='VB02'); self.t['topics'].append(x); self.topic()
 def test_direction_vibe(self):
  self.topic(); self.d['angles'][0]['vibe']='VB02'
  with self.assertRaises(ValueError): ice.submit(self.p,self.st,'direction',self.d)
 def test_script_vibe(self):
  self.topic(); ice.submit(self.p,self.st,'direction',self.d); ice.approve(self.p,self.st,'direction','H01','Synthetic choice'); self.s['vibe']='VB02'
  with self.assertRaises(ValueError): ice.submit(self.p,self.st,'script',self.s)
 def test_memory_isolation(self):
  self.topic(); self.assertEqual(ice.learning_context(self.root,'cung-va-cau','topic',vibe='VB02')['recent_feedback'],[])
