import unittest
import numpy as np
from policy_audit import threshold_counts,signed_loss
class TestPolicy(unittest.TestCase):
 def test_threshold_equality(self):
  self.assertEqual(threshold_counts([79,79,80,81],[79,80,79,80],80),dict(tp=1,tn=1,fp=1,fn=1))
 def test_asymmetric(self):
  np.testing.assert_array_equal(signed_loss(np.array([-3,0,2]),2,5),[15,0,4])
 def test_symmetric(self):
  e=np.array([-4.,0,2.5]);np.testing.assert_array_equal(signed_loss(e,1,1),abs(e))
if __name__=='__main__':unittest.main()
