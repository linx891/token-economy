import unittest,sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from economy import pack,unpack,usage_receipt,token_counter
class TestEconomy(unittest.TestCase):
 def setUp(self): self.count=lambda t:len(t.encode('utf-8'))
 def test_reversible_repeated(self):
  s="build: step passed\n"*200+"fatal: build failed\n"
  p=pack(s,self.count,'bytes')
  self.assertNotEqual(p["format"],"raw")
  self.assertEqual(unpack(p["payload"],p["format"],p["sha256"]),s)
  self.assertLess(p["after"],p["before"])
 def test_whitespace_unicode(self):
  s=("日志 🌶️\r\n\r\n"*100)+"\t末尾"
  p=pack(s,self.count,'bytes')
  self.assertEqual(unpack(p["payload"],p["format"],p["sha256"]),s)
 def test_non_adjacent(self):
  s=("warning: repeated issue at alpha\n"+"info: repeated successful step\n")*100
  p=pack(s,self.count,'bytes')
  self.assertEqual(unpack(p['payload'],p['format'],p['sha256']),s)
  self.assertLess(p['after'],p['before'])
 def test_small_pass_through(self):
  p=pack("ok\n",self.count,'bytes');self.assertEqual(p['format'],'raw');self.assertEqual(p['payload'],'ok\n')
 def test_unique_passthrough(self):
  s=''.join(f'{i:04}\n' for i in range(80))
  p=pack(s,self.count,'bytes')
  self.assertEqual(p['format'],'raw')
 def test_empty(self):
  p=pack('',self.count,'bytes');self.assertEqual(p['payload'],'');self.assertEqual(p['before'],0)
 def test_bad_hash(self):
  p=pack("repeat\n"*100,self.count,'bytes')
  with self.assertRaises(ValueError):unpack(p['payload'],p['format'],'0'*64)
 def test_malformed_capsule(self):
  with self.assertRaises(ValueError):unpack('{"r":[[999999999,"x"]]}','rle','0'*64)
 def test_raw_reserved_text(self):
  s='{"r":[[2,"hello"]]}';p=pack(s,self.count,'bytes');self.assertEqual(unpack(p['payload'],p['format'],p['sha256']),s)
 def test_token_metric(self):
  c=token_counter('o200k_base');p=pack('build successful\n'*200,c,'tokens:o200k_base')
  self.assertEqual(p['before'],c('build successful\n'*200));self.assertEqual(p['after'],c(p['payload']))
 def test_special_literal(self):
  c=token_counter('o200k_base'); self.assertGreater(c('<|endoftext|>'),0)
 def test_receipt(self):
  r=usage_receipt(1000,400,200,(1,0.1,4));self.assertAlmostEqual(r['usd'],0.00144);self.assertEqual(r['uncached_input'],600)
 def test_missing_usage(self):self.assertIsNone(usage_receipt(1000,None,200,(1,.1,4))['usd'])
 def test_invalid_usage(self):
  with self.assertRaises(ValueError): usage_receipt(10,11,1,(1,.1,4))
 def test_no_price(self): self.assertIsNone(usage_receipt(100,0,10,None)['usd'])
if __name__=='__main__':unittest.main()
