#!/usr/bin/env python3
"""
Enumerate all 8x8 {0,1} symmetric matrices with zero diagonal and
row/column sums equal to 3 (i.e., adjacency matrices of 3-regular graphs on 8 labeled vertices).
Streams results to stdout or to a JSONL.gz file to avoid RAM issues.
"""

import json, gzip
from typing import List, Iterator, Tuple, Optional

N = 8
DEG = 3

def generate_matrices(n: int = N, k: int = DEG) -> Iterator[List[List[int]]]:
    """
    Backtracks over upper-triangular entries, enforcing:
      - symmetry
      - zero diagonal
      - degree (row/col sum) == k
    Yields each matrix as a list of lists of ints (0/1).
    """
    # adjacency matrix
    A = [[0]*n for _ in range(n)]
    deg = [0]*n

    # all upper-triangle pairs (i<j)
    pairs: List[Tuple[int,int]] = [(i, j) for i in range(n) for j in range(i+1, n)]
    m = len(pairs)

    # Precompute, for each position idx, how many remaining potential incident edges each vertex could still take
    rem_cache = []
    rem = [[0]*n for _ in range(m+1)]
    # rem[idx][v] = number of pairs from idx..end that include vertex v
    counts = [0]*n
    for idx in range(m-1, -1, -1):
        u, v = pairs[idx]
        counts[u] += 1
        counts[v] += 1
        rem[idx] = counts.copy()
    rem[m] = [0]*n

    def feasible_from(idx: int) -> bool:
        # quick feasibility: deg[v] <= k and deg[v] + rem[idx][v] >= k for all v
        for v in range(n):
            if deg[v] > k:
                return False
            if deg[v] + rem[idx][v] < k:
                return False
        return True

    def backtrack(idx: int):
        if idx == m:
            if all(d == k for d in deg):
                # produce a deep copy
                yield [row[:] for row in A]
            return

        i, j = pairs[idx]

        # Option 1: place edge 1 if both degrees allow it
        if deg[i] < k and deg[j] < k:
            A[i][j] = A[j][i] = 1
            deg[i] += 1; deg[j] += 1
            if feasible_from(idx+1):
                yield from backtrack(idx+1)
            deg[i] -= 1; deg[j] -= 1
            A[i][j] = A[j][i] = 0

        # Option 2: no edge
        if feasible_from(idx+1):
            yield from backtrack(idx+1)

    # Zero diagonal enforced by construction; matrix starts with zeros.
    yield from backtrack(0)


def verify(A: List[List[int]], n: int = N, k: int = DEG) -> bool:
    # symmetry and zero diagonal
    for i in range(n):
        if A[i][i] != 0:
            return False
        for j in range(i+1, n):
            if A[i][j] != A[j][i]:
                return False
    # row/col sums
    for i in range(n):
        if sum(A[i]) != k:
            return False
    return True


def main(out_path: Optional[str] = "cubic_n8.jsonl.gz", show_first: int = 3):
    count = 0
    gz = gzip.open(out_path, "wt") if out_path else None
    try:
        for A in generate_matrices():
            # sanity check in case you tweak the generator later
            assert verify(A), "Generated matrix failed verification."
            if gz:
                gz.write(json.dumps(A) + "\n")
            if count < show_first:
                print(f"Example #{count+1}:")
                for row in A:
                    print(" ".join(str(x) for x in row))
                print()
            count += 1
    finally:
        if gz:
            gz.close()
    print(f"Total matrices found: {count}")

if __name__ == "__main__":
    # Set out_path=None if you don't want to write a file.
    main(out_path="cubic_n8.jsonl.gz", show_first=2)

