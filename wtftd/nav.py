"""A level's navigation mesh and routes over it (issue #30).

The game's pathfinder walks a Detour navigation mesh kept in the level file (chunk Lnav). Asked to use it on a ground
unit's route (canUsePathFinder), wheeled vehicles went round in circles; driven straight, everything went through
buildings (in game, 2026-12-18). The game's own wheeled AI follow routes its designers drew along the streets: here the
route is drawn from the mesh instead (A* over its polygons, then the funnel's corners), and driven straight."""
from __future__ import annotations

import heapq
import math
import struct
from functools import lru_cache
from pathlib import Path

MAGIC = b"VAND"  # "DNAV" as a little-endian int
VERSION = 7
HEADER = 100  # dtMeshHeader: 15 ints, walkable height / radius / climb, bmin, bmax, bvQuantFactor
POLY = 32  # dtPoly with 6 vertices: firstLink, verts[6], neis[6], flags, vertCount, areaAndtype
CLEAR = 4.0  # m a corner is moved away from what it goes round: the mesh keeps 1.25 m from walls, a tank is wider
CELL = 32.0  # m: the ground polygons by square, so a point's polygon is found among a few


class NavMesh:
    def __init__(self, data: bytes):
        if data[:4] != MAGIC or struct.unpack_from("<i", data, 4)[0] != VERSION:
            raise ValueError("not a Detour tile")
        polys, nverts = struct.unpack_from("<2i", data, 24)
        self.verts = [struct.unpack_from("<3f", data, HEADER + 12 * i) for i in range(nverts)]
        base = HEADER + 12 * nverts
        self.polys = []  # (vertex indices, neighbour poly index or -1 per edge)
        for i in range(polys):
            p = base + POLY * i
            v, nb, n = struct.unpack_from("<6H", data, p + 4), struct.unpack_from("<6H", data, p + 16), data[p + 30]
            if data[p + 31] >> 6:  # an off-mesh connection, not ground
                self.polys.append(((), ()))
                continue
            self.polys.append((v[:n], tuple(x - 1 if x and not x & 0x8000 else -1 for x in nb[:n])))
        self.centre = [(sum(self.verts[k][0] for k in v) / len(v), sum(self.verts[k][2] for k in v) / len(v)) if v else (math.inf, math.inf)
                       for v, _ in self.polys]
        # the ground: the largest set of joined polygons (roofs and closed yards are islands of their own)
        seen, self.ground = set(), set()
        for s in range(len(self.polys)):
            if s in seen or not self.polys[s][0]:
                continue
            part, todo = {s}, [s]
            while todo:
                for j in self.polys[todo.pop()][1]:
                    if j >= 0 and j not in part:
                        part.add(j)
                        todo.append(j)
            seen |= part
            if len(part) > len(self.ground):
                self.ground = part
        self.cells: dict = {}
        for i in self.ground:
            v = [self.verts[k] for k in self.polys[i][0]]
            for cx in range(math.floor(min(p[0] for p in v) / CELL), math.floor(max(p[0] for p in v) / CELL) + 1):
                for cz in range(math.floor(min(p[2] for p in v) / CELL), math.floor(max(p[2] for p in v) / CELL) + 1):
                    self.cells.setdefault((cx, cz), []).append(i)

    def _inside(self, i: int, x: float, z: float) -> bool:
        v = [self.verts[k] for k in self.polys[i][0]]
        if not v:
            return False
        sign = 0
        for a, b in zip(v, v[1:] + v[:1]):
            c = (b[0] - a[0]) * (z - a[2]) - (b[2] - a[2]) * (x - a[0])
            if c and sign and (c > 0) != (sign > 0):
                return False
            sign = sign or c
        return True

    def find(self, x: float, z: float, strict: bool = False) -> int | None:
        """The ground polygon under (x, z); else (strict off) the nearest one (a zone's centre in a ruin)."""
        for i in self.cells.get((math.floor(x / CELL), math.floor(z / CELL)), ()):
            if self._inside(i, x, z):
                return i
        if strict:
            return None
        return min(self.ground, key=lambda i: min(_seg_dist(x, z, self.verts[a], self.verts[b])
                                                   for a, b in zip(self.polys[i][0], self.polys[i][0][1:] + self.polys[i][0][:1])))

    def _corridor(self, a: int, b: int) -> list[int] | None:
        """A* over the polygons, from centre to centre."""
        dist = lambda i, j: math.dist(self.centre[i], self.centre[j])
        best, came, todo = {a: 0.0}, {}, [(dist(a, b), a)]
        while todo:
            _, i = heapq.heappop(todo)
            if i == b:
                out = [b]
                while out[-1] in came:
                    out.append(came[out[-1]])
                return out[::-1]
            for j in self.polys[i][1]:
                if j < 0:
                    continue
                g = best[i] + dist(i, j)
                if g < best.get(j, math.inf):
                    best[j], came[j] = g, i
                    heapq.heappush(todo, (g + dist(j, b), j))
        return None

    def _portal(self, i: int, j: int):
        v, nb = self.polys[i]
        e = nb.index(j)
        left, right = self.verts[v[e]], self.verts[v[(e + 1) % len(v)]]
        return (left[0], left[2]), (right[0], right[2])

    def path(self, start: tuple[float, float], end: tuple[float, float]) -> list[tuple[float, float]] | None:
        """(x, z) corners from start to end round the walls, both included; None when the mesh doesn't join them."""
        a, b = self.find(*start), self.find(*end)
        corridor = self._corridor(a, b)
        if corridor is None:
            return None
        portals = [(start, start)] + [self._portal(i, j) for i, j in zip(corridor, corridor[1:])] + [(end, end)]
        return _funnel(portals)

    def on_mesh(self, x: float, z: float) -> bool:
        return self.find(x, z, strict=True) is not None

    def clear(self, a, b) -> bool:
        """Does the straight line from a to b (x, z) stay on the ground, a metre at a time?"""
        n = max(1, int(math.dist(a, b)))
        return all(self.on_mesh(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1))


class Pathfinder:
    """The map setting AI routes: Game's pathfinder. No mesh of ours: routes straight to the zone, the game finding its
    way as the unit drives (canUsePathFinder), as before issue #30. Wheeled vehicles may go round in circles."""

    def path(self, start, end):
        return None

    def on_mesh(self, x: float, z: float) -> bool:
        return True


def _seg_dist(x: float, z: float, a, b) -> float:
    """Distance from (x, z) to the segment a-b of two mesh vertices (x, y, z)."""
    dx, dz = b[0] - a[0], b[2] - a[2]
    t = max(0.0, min(1.0, ((x - a[0]) * dx + (z - a[2]) * dz) / ((dx * dx + dz * dz) or 1.0)))
    return math.hypot(a[0] + t * dx - x, a[2] + t * dz - z)


def _area(a, b, c) -> float:
    return (c[0] - a[0]) * (b[1] - a[1]) - (b[0] - a[0]) * (c[1] - a[1])


def _funnel(portals: list) -> list:
    """The shortest way through the portals (left, right): the simple stupid funnel algorithm, as Detour's."""
    apex = left = right = portals[0][0]
    ai = li = ri = 0
    out = [apex]
    i = 1
    while i < len(portals):
        pl, pr = portals[i]
        if _area(apex, right, pr) <= 0:
            if apex == right or _area(apex, left, pr) > 0:
                right, ri = pr, i
            else:  # past the left side: its point is a corner
                out.append(left)
                apex, ai = left, li
                left = right = apex
                li = ri = ai
                i = ai + 1
                continue
        if _area(apex, left, pl) >= 0:
            if apex == left or _area(apex, right, pl) < 0:
                left, li = pl, i
            else:
                out.append(right)
                apex, ai = right, ri
                left = right = apex
                li = ri = ai
                i = ai + 1
                continue
        i += 1
    out.append(portals[-1][0])
    # portals sharing a vertex give the same corner twice (a corner of no length would turn the wrong way)
    return [p for k, p in enumerate(out) if k == 0 or math.dist(p, out[k - 1]) > 0.5]


def clear_corners(mesh: NavMesh, pts: list) -> list:
    """Each corner moved CLEAR m to the outside of its turn, off what it goes round, if still on the mesh."""
    out = [pts[0]]
    for p, c, n in zip(pts, pts[1:], pts[2:]):
        ux, uz = p[0] - c[0], p[1] - c[1]
        vx, vz = n[0] - c[0], n[1] - c[1]
        lu, lv = math.hypot(ux, uz) or 1.0, math.hypot(vx, vz) or 1.0
        bx, bz = ux / lu + vx / lv, uz / lu + vz / lv  # into the turn, towards what it goes round
        lb = math.hypot(bx, bz)
        moved = c
        if lb > 0.1:
            for d in (CLEAR, CLEAR / 2):
                q = (c[0] - bx / lb * d, c[1] - bz / lb * d)
                if mesh.on_mesh(*q):
                    moved = q
                    break
        out.append(moved)
    return out + pts[-1:] if len(pts) > 1 else out


def turn(p, c, n) -> float:
    """Degrees a route turns at c, from p to n."""
    a = math.atan2(c[1] - p[1], c[0] - p[0]) - math.atan2(n[1] - c[1], n[0] - c[0])
    return abs(math.degrees((a + math.pi) % (2 * math.pi) - math.pi))


def from_level(data: bytes) -> NavMesh | None:
    """The mesh in a level file's Lnav chunk (u32 size with flags, then one zstd frame); None if unreadable."""
    try:
        from compression.zstd import ZstdDecompressor
        return NavMesh(ZstdDecompressor().decompress(data[4:]))
    except Exception:  # no zstd (Python < 3.14), another format: the routes stay straight
        return None


@lru_cache(maxsize=4)
def load(game_dir: str, level: str) -> NavMesh | None:
    """The navigation mesh of levels/<level>.bin in the game, or None (no game, no mesh)."""
    from .terrain import TerrainError, _chunks
    path = Path(game_dir) / "levels" / f"{level}.bin"
    try:
        ofs, size = _chunks(path)[b"Lnav"]
        with path.open("rb") as f:
            f.seek(ofs)
            return from_level(f.read(size))
    except (OSError, KeyError, TerrainError):
        return None
