import unittest
import numpy as np
from run import simulate, cohort, analyze, estimate


class Tests(unittest.TestCase):
    def test_replay(self):
        db = simulate(500)
        before = cohort(db)
        db.execute('INSERT INTO events SELECT * FROM events')
        np.testing.assert_array_equal(before, cohort(db))
        self.assertEqual(before.shape, (6, 500))

    def test_late(self):
        db = simulate(1000)
        self.assertLess(cohort(db, 6)[3].sum(), cohort(db, 8)[3].sum())

    def test_known(self):
        self.assertEqual(estimate(np.array([0,0,0,1]), np.array([0,0,1,1]))[0], 50)

    def test_imbalance(self):
        data = cohort(simulate(500))
        data[1] = 1
        with self.assertRaises(ValueError):
            analyze(data)
