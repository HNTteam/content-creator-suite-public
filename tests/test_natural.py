import re, unittest
from pathlib import Path
from test_ice import ice
GUIDE=Path(__file__).resolve().parents[1]/'00-orchestrator/ice-guided-workflow/references/natural.md'
class Natural(unittest.TestCase):
    def keys(self,t): return {k for f in ice.lint({'segments':[{'id':'A','text':t,'seconds':10}]})['flags'] for k in f}
    def test_written_style(self): self.assertIn('written_style',self.keys('Chi phí thấp, do đó giá bán ít đổi.'))
    def test_connectors(self): self.assertIn('connector_openers',self.keys('Vậy tiền đi đâu? Nghĩa là quán giữ. Tóm lại bạn trả cho quán.'))
    def test_one_connector_ok(self): self.assertNotIn('connector_openers',self.keys('Vậy tiền đi đâu? Phần lớn là để nuôi cái quán.'))
    def test_choppy(self): self.assertIn('choppy_run',self.keys('Không nằm trong hạt. Nằm ở mặt bằng. Lương. Điện.'))
    def test_connector_needs_whole_word(self): self.assertNotIn('connector_openers',self.keys('Vậyx một. Vậyx hai. Vậyx ba.'))
    def test_guide_sample_is_clean(self):
        t=' '.join(re.findall(r'^> (.+)$',GUIDE.read_text(encoding='utf-8'),re.M)); self.assertGreater(len(t.split()),100)
        self.assertFalse(self.keys(t)&{'written_style','connector_openers','choppy_run','cheap_humor','long_sentence'})
if __name__=='__main__': unittest.main()
