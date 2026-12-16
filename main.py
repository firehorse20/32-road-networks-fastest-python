import os
from _heapq import heappop, heappush, heapify

INF = 1 << 62
SENT = 1 << 30  # matrix sentinel: larger than any road length


def solve_heap(adj, hubs, N):
    dist = [INF] * N
    h = []
    for s in hubs:
        if dist[s] != 0:
            dist[s] = 0
            h.append(s)
    heapify(h)
    pop = heappop
    push = heappush
    settled = 0
    total = 0
    while h:
        e = pop(h)
        d = e >> 13
        v = e & 8191
        if d != dist[v]:
            continue
        settled += 1
        total += d
        if settled == N:
            break
        for ed in adj[v]:
            nd = d + (ed & 1048575)
            w = ed >> 20
            if nd < dist[w]:
                dist[w] = nd
                push(h, (nd << 13) | w)
    return settled, total


def solve_bucket(adj, hubs, N):
    # Dijkstra over distance buckets: a heap of distinct distances, each
    # holding the nodes currently known at that distance. Wins when many
    # pushes share a distance (small road lengths).
    dist = [INF] * N
    buckets = {0: []}
    b0 = buckets[0]
    for s in hubs:
        if dist[s] != 0:
            dist[s] = 0
            b0.append(s)
    keys = [0]
    pop = heappop
    push = heappush
    bget = buckets.get
    bpop = buckets.pop
    settled = 0
    total = 0
    while keys:
        d = pop(keys)
        b = bpop(d)
        for v in b:
            if dist[v] != d:
                continue
            settled += 1
            total += d
            if settled == N:
                return settled, total
            for ed in adj[v]:
                nd = d + (ed & 1048575)
                w = ed >> 20
                if nd < dist[w]:
                    dist[w] = nd
                    bb = bget(nd)
                    if bb is None:
                        buckets[nd] = [w]
                        push(keys, nd)
                    else:
                        bb.append(w)
    return settled, total


def solve_zero(adj, hubs, N):
    seen = bytearray(N)
    stack = []
    for s in hubs:
        seen[s] = 1
        stack.append(s)
    cnt = 0
    while stack:
        v = stack.pop()
        cnt += 1
        for ed in adj[v]:
            w = ed >> 20
            if not seen[w]:
                seen[w] = 1
                stack.append(w)
    return cnt, 0


def solve_matrix(mat, hubs, N):
    dist = [INF] * N
    for s in hubs:
        dist[s] = 0
    done = bytearray(N)
    settled = 0
    total = 0
    for _ in range(N):
        bd = min(dist)
        if bd == INF:
            break
        bv = dist.index(bd)
        dist[bv] = INF
        done[bv] = 1
        settled += 1
        total += bd
        row = mat[bv]
        for i, w in enumerate(row):
            if w != SENT and not done[i]:
                nd = bd + w
                if nd < dist[i]:
                    dist[i] = nd
    return settled, total


def main():
    idir = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    odir = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = ''
    for fn in os.listdir(idir):
        if fn.endswith('.in'):
            name = fn
            break
    with open(idir + '/' + name, 'rb') as f:
        data = f.read()
    try:
        parts = data.replace(b'\n', b' ').split(b' ')
        if parts[-1] == b'':
            parts.pop()
        nums = list(map(int, parts))
    except ValueError:
        nums = list(map(int, data.split()))
    out = []
    T = nums[0]
    p = 1
    for _ in range(T):
        N = nums[p]
        M = nums[p + 1]
        S = nums[p + 2]
        p += 3
        hubs = nums[p:p + S]
        p += S
        es = p
        ee = p + 3 * M
        p = ee
        if M == 0:
            out.append(f'{S} 0')
            continue
        if S == N:
            out.append(f'{N} 0')
            continue
        if 4 * M > 5 * N * N:
            # dense small map: collapse parallel roads into a matrix
            mat = [[SENT] * N for _ in range(N)]
            it = iter(nums[es:ee])
            for u, v, w in zip(it, it, it):
                row = mat[u]
                if w < row[v]:
                    row[v] = w
            cnt, tot = solve_matrix(mat, hubs, N)
        else:
            adj = [[] for _ in range(N)]
            it = iter(nums[es:ee])
            maxw = 0
            for u, v, w in zip(it, it, it):
                if w > maxw:
                    maxw = w
                adj[u].append((v << 20) | w)
            if maxw == 0:
                cnt, tot = solve_zero(adj, hubs, N)
            elif maxw <= 2048:
                cnt, tot = solve_bucket(adj, hubs, N)
            else:
                cnt, tot = solve_heap(adj, hubs, N)
        out.append(f'{cnt} {tot}')
    with open(odir + '/' + name[:-2] + 'out', 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode())


main()
