import unittest

import numpy as np
from scipy.sparse.csgraph import connected_components
from experiments.strata import build


class StrataTest(unittest.TestCase):
    def test_budget_and_locality(self):
        base, ports = build("aligned", 0)
        self.assertEqual(len(np.unique(ports)), 28)
        for mode in ("aligned", "distributed", "hubs"):
            graph, actual = build(mode, 0)
            np.testing.assert_array_equal(actual, ports)
            self.assertEqual(graph.shape, (2568, 2568))
            self.assertEqual(graph.nnz, 15744)
            self.assertEqual((graph != graph.T).nnz, 0)
            self.assertTrue((graph.data == 1).all())
            self.assertEqual(connected_components(graph)[0], 1)
            for i in range(4):
                region = slice(i*642, (i+1)*642)
                self.assertEqual((graph[region, region] != base[region, region]).nnz, 0)
                cross = np.diff(graph[region].indptr) - np.diff(graph[region, region].indptr)
                self.assertEqual(cross.sum(), 96)
                self.assertEqual(np.count_nonzero(cross), 32 if mode == "hubs" else 96)
