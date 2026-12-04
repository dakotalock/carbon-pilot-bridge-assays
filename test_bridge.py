import random
import unittest
from fractions import Fraction as Q

from bridge import HISTORY, Pilot


class BridgeTests(unittest.TestCase):
    def test_decision_flip(self):
        p=Pilot(HISTORY)
        self.assertEqual(p.bounds("A","B"),(-7,Q("17.2")))
        self.assertEqual(p.predata_width("A","B","A","lot2","2.5"),7)
        self.assertEqual(p.predata_width("A","B","R","lot2",1),8)
        self.assertEqual(p.design("A","B","A","lot2","2.5").width,7)
        self.assertEqual(p.design("A","B","R","lot2",1).width,Q("6.2"))
        self.assertEqual(Pilot(HISTORY+[("R","lot2",15,1)]).bounds("A","B"), (2,Q("8.2")))

    def test_bridge_disconnected(self):
        p=Pilot([("A","1",11,1),("B","2",7,2)])
        self.assertEqual(p.bounds("A","B"),(None,None))
        self.assertIsNone(p.design("A","B","A","fresh",1).width)
        q=p.design("A","B","A","2",1)
        self.assertEqual(q.width,6)
        self.assertEqual(q.worst_reading,0)

    def test_unobserved_target_can_connect(self):
        p=Pilot([("A","1",11,1)])
        self.assertEqual(p.design("B","A","B","1",0).width,2)
        self.assertEqual(p.design("B","B","B","1",0).width,0)

    def test_old_conflicts_rejected(self):
        with self.assertRaises(ValueError):
            Pilot([("X","a",1,0),("X","b",0,0),("Y","a",0,0),("Y","b",0,0)])

    def test_radius_never_worse_than_predata(self):
        p=Pilot(HISTORY)
        r=p.design("A","B","R","lot2",1)
        lo,hi=Pilot(HISTORY+[("R","lot2",r.worst_reading,1)]).bounds("A","B")
        self.assertEqual(hi-lo,r.width)
        for j in range(-30,50):
            try:
                a,b=Pilot(HISTORY+[("R","lot2",Q(j,2),1)]).bounds("A","B")
            except ValueError:
                continue
            self.assertLessEqual(b-a,r.width)

    def test_random_worst_readings_against_fresh_closure(self):
        rng=random.Random(3941)
        for _ in range(200):
            truth = {r:rng.randrange(-4,5) for r in "ABR"}
            offsets = {b:rng.randrange(-4,5) for b in "123"}
            r,b=rng.choice("ABR"),rng.choice("123")
            h=[]
            for j in "ABR":
                for k in "123":
                    if rng.random()<0.6:
                        e0=rng.randrange(5)
                        h.append((j,k,truth[j]+offsets[k]+rng.randrange(-e0,e0+1),e0))
            p=Pilot(h)
            e=rng.randrange(5)
            best=p.design("A","B",r,b,e)
            for z in tuple(range(-12,13,2))+(best.worst_reading,):
                if z is None:
                    continue
                try:
                    lo,hi=Pilot(h+[(r,b,z,e)]).bounds("A","B")
                except ValueError:
                    self.assertNotEqual(z,best.worst_reading)
                    continue
                if best.width is None:
                    self.assertEqual((lo,hi),(None,None))
                elif z == best.worst_reading:
                    self.assertEqual(hi-lo,best.width)
                else:
                    self.assertLessEqual(hi-lo,best.width)


if __name__ == "__main__":
    unittest.main()
