import unittest
from experiments.icosphere_routing import mesh, route_gains, streams
import torch

class GeometryAndControls(unittest.TestCase):
 def test_all_three_icosphere_scales_and_reverse_edges(self):
    for f in (4,8,16):
      vertices,idx,mask,rev,basis=mesh(f)
      n=10*f*f+2
      self.assertEqual(vertices.shape,(n,3))
      self.assertEqual(int((mask.sum(1)==5).sum()),12)
      self.assertEqual(int((mask.sum(1)==6).sum()),n-12)
      self.assertTrue(torch.equal(idx[idx,rev][mask],torch.arange(n)[:,None].expand_as(idx)[mask]))
      torch.testing.assert_close(vertices.norm(dim=1),torch.ones(n))
 def test_skew_positive_average_one_and_cancel(self):
    b=torch.tensor([[[1.,0.,0.],[-1.,0.,0.],[0.,1.,0.]]]); m=torch.ones(1,3,dtype=torch.bool)
    drive=torch.tensor([[[1.,0.,0.]]]);g=route_gains(drive,b,m)
    self.assertGreater(float(g[0,0,0]),float(g[0,0,1]))
    self.assertTrue((g>0).all())
    torch.testing.assert_close(g.mean(-1),torch.ones(1,1))
    self.assertTrue(torch.equal(route_gains(torch.zeros_like(drive),b,m),torch.ones(1,1,3)))
 def test_all_cue_absences_are_balanced_and_do_not_change_others(self):
    a,y=streams(2,2,28);self.assertEqual(a.shape,(32,28,4))
    b=a.reshape(2,16,28,4)
    for j in range(4):
      bit=1<<j;ids=torch.arange(16)^bit
      self.assertFalse(torch.equal(y,y.reshape(2,16,4)[:,ids].reshape(32,4)))
      for k in set(range(4))-{j}:self.assertTrue(torch.equal(b[:,:,:,k],b[:,ids,:,k]))
