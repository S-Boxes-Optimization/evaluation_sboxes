import unittest
import numpy as np
from evaluation.loader import load
from evaluation.sbox import SBox
from evaluation.boomerang import bct, get_bct
from evaluation.extended_metrics import evaluate_sbox
from evaluation.markov_chains.convergence import graph_period, convergence_metrics

class ExtendedTests(unittest.TestCase):
    def test_aes(self):
        s=load("data/clasics/aes.json")
        B=get_bct(s)
        self.assertIsInstance(B,np.ndarray)
        self.assertTrue(np.all(B[0]==256) and np.all(B[:,0]==256))
        d=evaluate_sbox(s,markov=False)
        self.assertEqual((d["non_linearity"],d["uniformity"],d["boomerang_uniformity"],d["algebraic_degree"]),(112,4,6,7))
    def test_bct_definition(self):
        s=[3,0,6,2,7,1,5,4]
        inv=np.argsort(s)
        expected=[[sum((int(inv[s[x]^b])^int(inv[s[x^a]^b]))==a for x in range(8)) for b in range(8)] for a in range(8)]
        np.testing.assert_array_equal(bct([hex(x) for x in s]),expected)
    def test_identity(self):
        d=evaluate_sbox(SBox(3,3,list(range(8)),"identity"))
        self.assertEqual((d["non_linearity"],d["uniformity"],d["boomerang_uniformity"]),(0,8,8))
        self.assertEqual(d["markov_status"],"nonergodic")
        self.assertIsNone(d["mixing_time_025"])
    def test_rectangular(self):
        d=evaluate_sbox(SBox(2,1,[0,1,1,0],"linear"))
        self.assertEqual(d["non_linearity"],0)
        self.assertIsNone(d["boomerang_uniformity"])
        self.assertEqual(d["markov_status"],"not_applicable")
    def test_markov(self):
        P=np.full((4,4),.25)
        d=convergence_metrics(P)
        self.assertEqual(d["mixing_time_025"],1)
        self.assertAlmostEqual(d["markov_tv_1"],0)
        self.assertEqual(graph_period(np.array([[0.,1.],[1.,0.]])),(True,2))
        self.assertEqual(graph_period(np.eye(3)),(False,None))
        with self.assertRaises(ValueError): convergence_metrics(np.array([[1.,0.],[1.,0.]]))

if __name__=="__main__": unittest.main()
