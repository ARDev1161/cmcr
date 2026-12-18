import unittest


from cmcr.core import Reservoir, sphere
import torch


class ReservoirTests(unittest.TestCase):
    def setUp(self):
        self.f = torch.float64
        self.neighbors = torch.tensor([[1], [0]])
        self.w = torch.tensor([[.4], [-.2]], dtype=self.f)
        self.tau = torch.tensor([.02, 2.], dtype=self.f)
        self.x = torch.tensor([.4, -.6], dtype=self.f)

    def core(self, weight=None, gain=.8):
        return Reservoir(self.neighbors, self.w if weight is None else weight,
                         self.tau, dt=.01, gain=gain, initial=self.x)

    def test_direction_and_formula(self):
        r = self.core()
        f = torch.tensor([.15, -.2], dtype=self.f)
        a = -torch.expm1(-.01 / self.tau)
        matrix = torch.tensor([[0., .4], [-.2, 0.]], dtype=self.f)
        torch.testing.assert_close(r.step(f), (1-a)*self.x+a*torch.tanh(.8*(matrix@self.x)+f))

    def test_silence_keeps_time_and_exact_decay(self):
        r = self.core(torch.zeros_like(self.w))
        for _ in range(1000):
            r.step()
        expected = self.x*torch.exp(-10./self.tau)
        self.assertEqual(r.tick, 1000)
        torch.testing.assert_close(r.state(), expected, rtol=1e-10, atol=0)

    def test_snapshot_independence_and_resume(self):
        r, resumed = self.core(), self.core()
        for _ in range(11):
            r.step()
        s = r.state()
        resumed.reset(s, tick=r.tick)
        s.zero_()
        for _ in range(31):
            self.assertTrue(torch.equal(r.step(), resumed.step()))
        self.assertEqual(resumed.tick, 42)
        resumed.reset()
        self.assertEqual(resumed.tick, 0)
        self.assertTrue(torch.count_nonzero(resumed.state()) == 0)

    def test_invalid_input_leaves_state_and_tick_unchanged(self):
        r = self.core()
        bad = (torch.tensor([0.], dtype=self.f),
               torch.tensor([float('nan'), 0.], dtype=self.f),
               torch.tensor([0., 0.], dtype=torch.float32))
        for x in bad:
            with self.assertRaises(ValueError):
                r.step(x)
            self.assertEqual(r.tick, 0)
            self.assertTrue(torch.equal(r.state(), self.x))
        with self.assertRaises(ValueError):
            r.reset(self.x, tick=-1)

    def test_bounded_under_large_nonzero_forcing(self):
        r = self.core(gain=12)
        f = torch.tensor([70., -90.], dtype=self.f)
        for t in range(512):
            v = r.step(f if t % 7 else -f)
            self.assertTrue(bool((v.abs() <= 1).all()))

    def test_sphere_reproducible_sparse_and_local(self):
        p, idx, w = sphere(97, 8, seed=42, dtype=self.f)
        p2, idx2, w2 = sphere(97, 8, seed=42, dtype=self.f)
        self.assertTrue(all(torch.equal(a,b) for a,b in zip((p, idx, w), (p2, idx2, w2))))
        self.assertEqual(tuple(idx.shape), (97, 8))
        self.assertEqual(tuple(w.shape), (97, 8))
        self.assertFalse(bool((idx == torch.arange(97)[:,None]).any()))
        self.assertEqual(len({tuple(sorted(x.tolist())) for x in idx}), 97)
        self.assertTrue(all(len(set(x.tolist())) == 8 for x in idx))
        torch.testing.assert_close(p.norm(dim=1), torch.ones(97, dtype=self.f))
        distances = torch.cdist(p, p)
        distances.fill_diagonal_(float('inf'))
        torch.testing.assert_close(distances.gather(1, idx).sort().values,
                                   distances.sort().values[:,:8])
        self.assertAlmostEqual(w.abs().sum(dim=1).max().item(), 1.0, places=12)


if __name__ == '__main__':
    unittest.main()
