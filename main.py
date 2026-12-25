import os
import sys

sys.setrecursionlimit(10000)


def greedy_cover(masks, full, first=-1):
    """Greedy cover; optionally force masks[first] as the first pick.
    Returns (count, chosen_indices) or (inf, None) if impossible."""
    uncovered = full
    chosen = []
    if first >= 0:
        chosen.append(first)
        uncovered &= ~masks[first]
    while uncovered:
        best_i = -1
        best_gain = 0
        for i, m in enumerate(masks):
            g = (m & uncovered).bit_count()
            if g > best_gain:
                best_gain = g
                best_i = i
        if best_gain == 0:
            return 10 ** 9, None
        chosen.append(best_i)
        uncovered &= ~masks[best_i]
    # Drop redundant sets (reverse order tends to drop the weakest last picks).
    for idx in range(len(chosen) - 1, -1, -1):
        rest = 0
        for j, c in enumerate(chosen):
            if j != idx:
                rest |= masks[c]
        if rest & full == full:
            chosen.pop(idx)
    return len(chosen), chosen


def solve_one(U, raw_masks):
    if U == 0:
        return 0
    full = (1 << U) - 1
    # Dedupe, drop empties, sort by size descending.
    masks = sorted({m & full for m in raw_masks if m & full},
                   key=lambda m: -m.bit_count())
    if not masks:
        return -1
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if masks[0] == full:
        return 1
    # Drop dominated subsets: sorted by size desc, a set is useless if an
    # earlier (at-least-as-large) kept set is a superset of it.
    kept = []
    for m in masks:
        for k in kept:
            if m & k == m:
                break
        else:
            kept.append(m)
    masks = kept
    M = len(masks)

    # Per-element data.
    elem_subsets = [[] for _ in range(U)]   # subset indices containing e
    conflict = [0] * U                      # elements co-coverable with e
    for i, m in enumerate(masks):
        mm = m
        while mm:
            lsb = mm & -mm
            e = lsb.bit_length() - 1
            elem_subsets[e].append(i)
            conflict[e] |= m
            mm ^= lsb
    # Branch on the uncovered element with fewest covering subsets.
    # That count is static: a used subset cannot contain an uncovered element.
    elem_order = sorted(range(U), key=lambda e: len(elem_subsets[e]))

    # Upper bound: plain greedy + greedy with each subset forced first.
    best, _ = greedy_cover(masks, full)
    if best > 2:
        for i in range(min(M, 32)):
            c, _ = greedy_cover(masks, full, i)
            if c < best:
                best = c
                if best == 2:
                    break

    max_size = masks[0].bit_count()

    def packing_lb(uncovered, limit):
        """Greedy maximal packing of pairwise non-co-coverable elements.
        Each packed element needs its own subset, so the count is a lower
        bound. Stops early once the count exceeds limit."""
        rem = uncovered
        cnt = 0
        while rem:
            # Pick the element whose conflict set removes the fewest
            # remaining elements, to pack as many as possible.
            pick_conf = None
            pick_size = U + 1
            r = rem
            while r:
                lsb = r & -r
                e = lsb.bit_length() - 1
                c = conflict[e] & rem
                s = c.bit_count()
                if s < pick_size:
                    pick_size = s
                    pick_conf = c
                    if s == 1:
                        break
                r ^= lsb
            cnt += 1
            if cnt > limit:
                return cnt
            rem &= ~pick_conf
        return cnt

    lower = packing_lb(full, best)
    ceil_lb = -(-U // max_size)
    if ceil_lb > lower:
        lower = ceil_lb
    if lower >= best:
        return best

    # Decision search: can `uncovered` be covered with `budget` subsets?
    # failed[uncovered] = largest budget already proven impossible.
    failed = {}

    def search(uncovered, budget):
        while True:
            if not uncovered:
                return True
            if budget <= 0:
                return False
            prev = failed.get(uncovered, -1)
            if budget <= prev:
                return False
            # Lower bounds.
            if -(-uncovered.bit_count() // max_size) > budget:
                if budget > prev:
                    failed[uncovered] = budget
                return False
            if packing_lb(uncovered, budget) > budget:
                if budget > prev:
                    failed[uncovered] = budget
                return False
            # Branch element: fewest covering subsets.
            for e in elem_order:
                if uncovered >> e & 1:
                    break
            cands = elem_subsets[e]
            if len(cands) == 1:
                # Essential subset: forced move, no branching.
                uncovered &= ~masks[cands[0]]
                budget -= 1
                continue
            break
        # Candidate subsets sorted by gain descending; drop any whose
        # newly-covered part is contained in another candidate's.
        gains = []
        for i in cands:
            g = masks[i] & uncovered
            gains.append((g.bit_count(), g))
        gains.sort(key=lambda t: -t[0])
        maximal = []
        for _, g in gains:
            for h in maximal:
                if g & h == g:
                    break
            else:
                maximal.append(g)
        for g in maximal:
            if search(uncovered & ~g, budget - 1):
                return True
        if budget > failed.get(uncovered, -1):
            failed[uncovered] = budget
        return False

    for k in range(lower, best):
        if search(full, k):
            return k
    return best


def parse_instances(nums):
    """Parse T followed by T instances; fall back to a single instance
    without T if that is the only way to consume all numbers exactly."""
    n = len(nums)

    def attempt(with_t):
        pos = 0
        if with_t:
            if n == 0:
                return None
            t = nums[0]
            pos = 1
        else:
            t = 1
        instances = []
        for _ in range(t):
            if pos + 1 >= n + 1 or pos + 2 > n:
                return None
            U = nums[pos]
            M = nums[pos + 1]
            pos += 2
            if U < 0 or M < 0:
                return None
            raw = []
            lo = None
            hi = None
            elems_all = []
            for _ in range(M):
                if pos >= n:
                    return None
                k = nums[pos]
                pos += 1
                if k < 0 or pos + k > n:
                    return None
                elems = nums[pos:pos + k]
                pos += k
                elems_all.append(elems)
                for v in elems:
                    if lo is None or v < lo:
                        lo = v
                    if hi is None or v > hi:
                        hi = v
            # Detect 0-based vs 1-based element numbering.
            if lo is not None and lo == 0:
                offset = 0
            elif hi is not None and hi == U:
                offset = 1
            elif lo is not None and U > 0:
                # Elements lie in 1..U-1: one universe element is missing
                # under either numbering, so it can never be covered.
                instances.append((U, []))
                continue
            else:
                offset = 0
            for elems in elems_all:
                mask = 0
                for v in elems:
                    b = v - offset
                    if 0 <= b < U:
                        mask |= 1 << b
                raw.append(mask)
            instances.append((U, raw))
        if pos != n:
            return None
        return instances

    inst = attempt(True)
    if inst is None:
        inst = attempt(False)
    if inst is None:
        # Last resort: trust the T format even if trailing numbers exist.
        inst = attempt(True) or []
    return inst


def main():
    in_dir = "/input"
    data = None
    out_path = None
    if os.path.isdir(in_dir):
        names = [f for f in os.listdir(in_dir)
                 if os.path.isfile(os.path.join(in_dir, f))]
        if names:
            names.sort()
            name = names[0]
            with open(os.path.join(in_dir, name), "rb") as fh:
                data = fh.read()
            base = name[:-3] if name.endswith(".in") else os.path.splitext(name)[0]
            os.makedirs("/output", exist_ok=True)
            out_path = os.path.join("/output", base + ".out")
    if data is None:
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    answers = [str(solve_one(U, raw)) for U, raw in parse_instances(nums)]
    text = "\n".join(answers)
    if text:
        text += "\n"
    if out_path is not None:
        with open(out_path, "w") as fh:
            fh.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
