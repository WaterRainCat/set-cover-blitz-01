import os
import sys
sys.setrecursionlimit(10000)

PACK_ORDERS = 24


def solve_one(U, raw_masks):
    full = (1 << U) - 1
    masks = list({m for m in raw_masks if m})
    union = 0
    for m in masks:
        union |= m
    if union != full:
        return -1
    if U == 0:
        return 0

    # Domination: a set contained in another is never needed (swap it for
    # the larger set in any cover).  A superset of m must contain m's
    # lowest element, so only kept sets indexed under that element can
    # dominate m; this avoids the quadratic all-pairs check.
    masks.sort(key=int.bit_count, reverse=True)
    kept = []
    kept_by_elem = [[] for _ in range(U)]
    for m in masks:
        e = (m & -m).bit_length() - 1
        for k in kept_by_elem[e]:
            if m | k == k:
                break
        else:
            kept.append(m)
            x = m
            while x:
                b = x & -x
                kept_by_elem[b.bit_length() - 1].append(m)
                x ^= b
    masks = kept
    maxsz = masks[0].bit_count()
    if maxsz == U:
        return 1

    # Relabel elements by increasing degree: rarest element becomes bit 0.
    # Then the lowest set bit of any uncovered mask is its rarest element,
    # which is both the packing choice and the branching choice.
    degree = [0] * U
    for m in masks:
        x = m
        while x:
            b = x & -x
            degree[b.bit_length() - 1] += 1
            x ^= b
    order = sorted(range(U), key=degree.__getitem__)
    perm = [0] * U
    for new, old in enumerate(order):
        perm[old] = new
    relabeled = []
    for m in masks:
        nm = 0
        x = m
        while x:
            b = x & -x
            nm |= 1 << perm[b.bit_length() - 1]
            x ^= b
        relabeled.append(nm)
    masks = relabeled

    # Per element: covering sets (largest first) and the co-occurrence
    # mask (union of all sets containing it; packing bound).  Sorting the
    # masks once up front makes every per-element list largest-first
    # without sorting each list separately.
    masks.sort(key=int.bit_count, reverse=True)
    elem_sets = [[] for _ in range(U)]
    co = [0] * U
    for m in masks:
        x = m
        while x:
            b = x & -x
            e = b.bit_length() - 1
            elem_sets[e].append(m)
            co[e] |= m
            x ^= b
    elem_sets = [tuple(lst) for lst in elem_sets]
    co = tuple(co)
    masks_t = tuple(masks)

    # Greedy upper bound (max new coverage each step).
    uncovered = full
    ub = 0
    while uncovered:
        best = 0
        best_new = -1
        for m in masks_t:
            new = (m & uncovered).bit_count()
            if new > best_new:
                best_new = new
                best = m
        uncovered &= ~best
        ub += 1

    # Lower bound 1: the d largest sets must be able to hold U elements.
    # pref_sums[d] (sum of the d largest set sizes) is reused in the DFS
    # as a strictly stronger form of bits > d * maxsz at the same cost;
    # d there is always < ub <= len(masks), so the index is in range.
    sizes = sorted((m.bit_count() for m in masks), reverse=True)
    pref_sums = [0]
    for s in sizes:
        pref_sums.append(pref_sums[-1] + s)
    pref_sums = tuple(pref_sums)
    lb = 0
    pref = 0
    for i, s in enumerate(sizes, 1):
        pref += s
        if pref >= U:
            lb = i
            break
    # Lower bound 2: packing (elements pairwise sharing no set).
    avail = full
    pack = 0
    while avail:
        e = (avail & -avail).bit_length() - 1
        pack += 1
        avail &= ~co[e]
    if pack > lb:
        lb = pack
    if lb >= ub:
        return ub

    # Lower bound 3: packing in other element orders.  (An earlier
    # "fractional dual" version saturated each weight to 0 or 1, which is
    # exactly a packing, at O(U * degree) per order; the co-mask form
    # below computes the same bound with bit operations, so many more
    # orders fit in the same time.)  However the candidates are chosen,
    # the greedily selected elements pairwise share no set, so the count
    # is a valid lower bound.  Raising lb by one
    # skips a whole infeasible IDA* level, which is where the time goes.
    # Each trial jumps: rotate avail so the next candidate at or after
    # pos is its lowest set bit, take it, then jump pos ahead by a
    # stride.  That is one iteration per packed element (~lb) instead
    # of one per element, so dozens of trials cost little.
    steps = (7, 11, 13, 17, 19, 23, 29, 31, 37, 3, 9, 21, 27, 33, 39, 15)
    for trial in range(PACK_ORDERS + 1):
        avail = full
        pack = 0
        if trial == 0:
            for e in range(U - 1, -1, -1):
                if avail >> e & 1:
                    pack += 1
                    avail &= ~co[e]
                    if not avail:
                        break
        else:
            step = steps[(trial - 1) % len(steps)] % U or 1
            pos = (trial * 13 + 5) % U
            while avail:
                rot = ((avail >> pos) | (avail << (U - pos))) & full if pos else avail
                e = pos + (rot & -rot).bit_length() - 1
                if e >= U:
                    e -= U
                pack += 1
                avail &= ~co[e]
                pos = e + step
                if pos >= U:
                    pos -= U
        if pack > lb:
            lb = pack
            if lb >= ub:
                return ub

    failed = {}

    def dfs(uncovered, d, bits):
        if not uncovered:
            return True
        if d == 0:
            return False
        if bits > pref_sums[d]:
            return False
        if d <= 4:
            prev = failed.get(uncovered, -1)
            if prev >= d:
                return False
        else:
            prev = -1
        # Packing bound, rarest element first (lowest set bit).
        avail = uncovered
        cnt = 0
        while avail:
            cnt += 1
            if cnt > d:
                if d <= 4 and d > prev:
                    failed[uncovered] = d
                return False
            e = (avail & -avail).bit_length() - 1
            avail &= ~co[e]
        e = (uncovered & -uncovered).bit_length() - 1
        if d == 1:
            for m in elem_sets[e]:
                if m & uncovered == uncovered:
                    return True
            if d > prev:
                failed[uncovered] = d
            return False
        # Branch on the rarest uncovered element: every cover must use
        # one of the sets containing it.  A child must cover at least
        # `need` new elements or the remaining sets cannot hold the rest.
        # Try larger new coverage first and drop children whose new
        # coverage is contained in another child's.
        need = bits - pref_sums[d - 1]
        nd = d - 1
        children = []
        for m in elem_sets[e]:
            new = m & uncovered
            nb = new.bit_count()
            if nb >= need:
                children.append((-nb, new, uncovered & ~m, bits - nb))
        children.sort()
        kept_new = []
        for _, new, child, cb in children:
            for other in kept_new:
                if new | other == other:
                    break
            else:
                kept_new.append(new)
                if dfs(child, nd, cb):
                    return True
        if d <= 4 and d > prev:
            failed[uncovered] = d
        return False

    for d in range(lb, ub):
        if dfs(full, d, U):
            return d
    return ub


def solve(data):
    nums = list(map(int, data.split()))
    if not nums:
        return ""
    t = nums[0]
    i = 1
    out = []
    n = len(nums)
    for _ in range(t):
        if i + 1 >= n:
            break
        U = nums[i]
        M = nums[i + 1]
        i += 2
        masks = []
        for _ in range(M):
            k = nums[i]
            i += 1
            m = 0
            for _ in range(k):
                m |= 1 << nums[i]
                i += 1
            masks.append(m)
        out.append(str(solve_one(U, masks)))
    return "\n".join(out) + ("\n" if out else "")


def main():
    # Graders give /input/<id>.in and expect /output/<id>.out; the kit's
    # local process driver instead hands those directories over as
    # MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR (opening /input there scores
    # 0), so honour the variables first.  Fall back to stdin/stdout for
    # local use.  Names are sorted so the choice is deterministic.
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(in_dir, name), "rb") as fh:
            data = fh.read()
        result = solve(data)
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(solve(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
