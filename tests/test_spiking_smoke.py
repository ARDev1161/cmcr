import unittest


from experiments.spiking_smoke import LIFSphere, HardSpike, episodes
import torch


class SpikingTests(unittest.TestCase):
    def test_hard_forward_nonzero_backward(self):
        x = torch.tensor([-0.2, 0., 0.3], requires_grad=True)
        z = HardSpike.apply(x)
        self.assertTrue(torch.equal(z, torch.tensor([0., 0., 1.])))
        z.sum().backward()
        self.assertTrue(bool((x.grad > 0).all()))

    def test_one_modality_alone_balanced_for_every_stimulus(self):
        stream, y = episodes(42, 12)
        y = y.reshape(12,4)
        a = stream[:,:,0].reshape(12,4,-1)
        b = stream[:,:,1].reshape(12,4,-1)
        self.assertTrue(torch.equal(a[:,0],a[:,1]) and torch.equal(a[:,2],a[:,3]))
        self.assertTrue(torch.equal(b[:,0],b[:,2]) and torch.equal(b[:,1],b[:,3]))
        self.assertTrue(torch.equal(y[:,0],y[:,3]) and torch.equal(y[:,1],y[:,2]))
        self.assertTrue(bool((y[:,0] != y[:,1]).all()))

    def test_same_topology_initial_weights_and_only_recurrence_differs(self):
        a,b = LIFSphere(4,False),LIFSphere(4,True)
        for k,v in a.state_dict().items():
            self.assertTrue(torch.equal(v,b.state_dict()[k]), k)
        self.assertFalse(a.rec.requires_grad)
        self.assertTrue(b.rec.requires_grad)
        self.assertFalse(bool(torch.isin(a.taps,a.ports.flatten()).any()))

    def test_zero_drive_without_bias_produces_no_spikes(self):
        a = LIFSphere(0,False,bias_level=0.)
        _, activity = a(torch.zeros(2,14,2), stats=True)
        self.assertEqual(activity['spike_rate'],0.)
        self.assertEqual(activity['active_neuron_fraction'],0.)
