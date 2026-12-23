"""Exhaustive check on a miniature task, including a preservation and an extra ID."""
from score_mask import compare
from itertools import product
import unittest
class TestProjection(unittest.TestCase):
    row={'FAIL_TO_PASS':['a','b'],'PASS_TO_PASS':['k']}
    def test_scores(self):
        for outcomes in product(['PASSED','FAILED','SKIPPED'],repeat=4):
            log='\n'.join(s+' '+t for s,t in zip(outcomes,'abkx'))
            passes={k for s,k in zip(outcomes,'abkx') if s=='PASSED'}
            for q in [[],['a'],['b']]:
                r=compare(self.row,log,q)
                self.assertEqual(r['original'],passes==set('abk'))
                self.assertEqual(r['list_only'],passes==set('abk')-set(q))
                self.assertEqual(r['symmetric'],passes-set(q)==set('abk')-set(q))
    def test_inputs(self):
        for mask in [['k'],['a','b'],['x']]:
            with self.assertRaises(ValueError):compare(self.row,'PASSED a',mask)
        with self.assertRaises(ValueError):compare(self.row,'',[])
if __name__=='__main__':unittest.main()
