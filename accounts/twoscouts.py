# TwoScouts - TCS CodeVita Season 13
# Find the minimum total number of towns visited by two scouts
# who must reach the outpost using disjoint simple paths (except at the outpost)

def mask_is_path(mask, s, t, adj_mask, N):
    if not ((mask >> s) & 1): 
        return False
    if not ((mask >> t) & 1): 
        return False

    count_nodes = mask.bit_count()
    total_deg = 0
    deg_s = deg_t = -1

    for v in range(N):
        if (mask >> v) & 1:
            deg = (adj_mask[v] & mask).bit_count()
            total_deg += deg
            if v == s:
                deg_s = deg
            if v == t:
                deg_t = deg
            if deg > 2:
                return False

    edges = total_deg // 2
    if edges != count_nodes - 1:
        return False
    if deg_s != 1 or deg_t != 1:
        return False

    for v in range(N):
        if (mask >> v) & 1 and v != s and v != t:
            if (adj_mask[v] & mask).bit_count() != 2:
                return False
    return True


def main():
    N, M = map(int, input().split())
    adj_mask = [0] * N
    for _ in range(M):
        a, b = map(int, input().split())
        a -= 1
        b -= 1
        adj_mask[a] |= (1 << b)
        adj_mask[b] |= (1 << a)

    s1, s2 = map(int, input().split())
    t = int(input())
    s1 -= 1
    s2 -= 1
    t -= 1

    full = 1 << N
    paths1 = []
    paths2 = []

    for mask in range(full):
        if not ((mask >> t) & 1):
            continue
        if (mask >> s1) & 1:
            if mask_is_path(mask, s1, t, adj_mask, N):
                paths1.append(mask)
        if (mask >> s2) & 1:
            if mask_is_path(mask, s2, t, adj_mask, N):
                paths2.append(mask)

    best = None
    tbit = 1 << t

    for m1 in paths1:
        for m2 in paths2:
            if (m1 & m2) == tbit:
                total = m1.bit_count() + m2.bit_count() - 1
                if best is None or total < best:
                    best = total

    if best is None:
        print("Impossible")
    else:
        print(best)


# Run the main function
main()
