import tempfile, unittest
from pathlib import Path
import numpy as np
import pandas as pd
from coverage_stress import envelope, analyze
class Tests(unittest.TestCase):
    def test_envelope_crossing(self):
        q=pd.DataFrame([["a","baseline",1.,4.],["a","ridge",2.,3.],["a","dominated",4.,5.]],columns=["design","method","macro_mae","worst_country_mae"])
        e=envelope(q)
        self.assertEqual(e.interior_minimizer.tolist(),["baseline","ridge"])
        self.assertTrue(np.allclose(e.weight_from,[0,.5]))
        self.assertTrue(np.allclose(e.weight_to,[.5,1]))
    def test_parallel_ties(self):
        q=pd.DataFrame([["a","x",1.,2.],["a","y",1.,2.]],columns=["design","method","macro_mae","worst_country_mae"])
        self.assertEqual(envelope(q).interior_minimizer.tolist(),["x;y"])
if __name__=="__main__":unittest.main()
