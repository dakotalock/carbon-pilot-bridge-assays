"""Sharp additive batch adjustment and one-assay design under hard intervals."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import combinations, product


def exact(x):
    if not isinstance(x, (str, int, Q)) or isinstance(x, bool):
        raise TypeError("Use exact int, decimal string, or Fraction")
    return Q(x)


def route(x):
    return ("route",x)


def batch(x):
    return ("batch",x)


@dataclass(frozen=True)
class Design:
    # None means an infinite width / no attaining center required.
    width: Q | None
    worst_reading: Q | None


class Pilot:
    """Assay rows: (route, batch, reading, error radius)."""
    def __init__(self, assays):
        self.assays = [(r,b,exact(y),exact(e)) for r,b,y,e in assays]
        if any(e < 0 for _,_,_,e in self.assays):
            raise ValueError("Negative error radius")
        self.nodes = tuple(dict.fromkeys(v for r,b,_,_ in self.assays
                                        for v in (route(r), batch(b))))
        self.d = {(v,v): Q(0) for v in self.nodes}
        for r,b,y,e in self.assays:
            for u,v,w in [(batch(b),route(r),y+e),(route(r),batch(b),-y+e)]:
                if (u,v) not in self.d or w < self.d[u,v]:
                    self.d[u,v] = w
        for k,i,j in product(self.nodes, repeat=3):
            if (i,k) in self.d and (k,j) in self.d:
                w = self.d[i,k]+self.d[k,j]
                if (i,j) not in self.d or w < self.d[i,j]:
                    self.d[i,j] = w
        if any(self.d[v,v] < 0 for v in self.nodes):
            raise ValueError("Assays are jointly incompatible with the hard intervals")

    def distance(self, u, v):
        return Q(0) if u == v else self.d.get((u,v))

    def bounds(self, target, reference):
        """Sharp lower, upper for target-reference. None is the corresponding infinity."""
        lo = self.distance(route(target),route(reference))
        return (None if lo is None else -lo, self.distance(route(reference),route(target)))

    def design(self, target, reference, added_route, added_batch, radius):
        """Worst remaining contrast width conditional on all existing readings."""
        e = exact(radius)
        if e < 0:
            raise ValueError("Negative error radius")
        u,v = batch(added_batch),route(added_route)
        s,t = route(reference),route(target)
        d = self.distance
        upper, lower = d(u,v), d(v,u)
        upper = None if upper is None else upper+e
        lower = None if lower is None else -lower-e

        def lines(i,j):
            candidates = []
            if d(i,j) is not None:
                candidates.append((0,d(i,j)))
            for sign,k,l in ((1,u,v),(-1,v,u)):
                x,y = d(i,k),d(l,j)
                if x is not None and y is not None:
                    candidates.append((sign,x+y+e))
            return candidates

        envelope = [(a+c,b+h) for (a,b),(c,h) in product(lines(s,t),lines(t,s))]
        if not envelope or (upper is None and min(a for a,_ in envelope)>0) or (
            lower is None and max(a for a,_ in envelope)<0):
            return Design(None,None)
        centers = [z for z in (lower,upper) if z is not None]
        centers += [(d-b)/(a-c) for (a,b),(c,d) in combinations(envelope,2) if a != c]
        centers = [z for z in centers if (lower is None or z>=lower)
                   and (upper is None or z<=upper)]
        if not centers:
            centers = [Q(0)]  # Entire line, no breakpoints or finite endpoints.
        width, z = max((min(a*z+b for a,b in envelope),z) for z in centers)
        return Design(width,z)

    def predata_width(self, target, reference, added_route, added_batch, radius):
        """Worst width before any centers are known, for this graph of assay radii."""
        symmetric = Pilot((r,b,0,e) for r,b,_,e in self.assays)
        return symmetric.design(target,reference,added_route,added_batch,radius).width


HISTORY = [("A","lot1",44,1), ("R","lot1",35,1), ("R","lot1","36.8",1),
           ("B","lot2",18,1), ("B","lot3",8,1), ("R","lot3",5,10)]
OPTIONS = [("A","lot2","2.5"), ("R","lot2",1), ("A","fresh",1)]

if __name__ == "__main__":
    p = Pilot(HISTORY)
    print("Original A−B bounds:", tuple(map(str,p.bounds("A","B"))))
    for r,b,e in OPTIONS:
        print(f"{r} in {b}: predata width {p.predata_width('A','B',r,b,e)}; "
              f"conditional worst width {p.design('A','B',r,b,e).width}")
    print("If the reference assay reports 15:",
          tuple(map(str,Pilot(HISTORY+[("R","lot2",15,1)]).bounds("A","B"))))
