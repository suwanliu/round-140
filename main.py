"""Minimum pushes for a batch of walled Sokoban levels."""
import os


# Translate the seven input symbols directly to binary strings.
BOX, GOAL, PLAYER, FLOOR = [
    bytes.maketrans(b'#.BP*+G', bits)
    for bits in (b'0010100', b'0000111', b'0001010', b'0111111')
]


def solve(board, width):
    # One bit per cell, including the outer wall to separate successive rows.
    boxes = int(board.translate(BOX), 2)
    goals = int(board.translate(GOAL), 2)
    if not boxes & ~goals:
        return 0
    count = boxes.bit_count()
    if count > goals.bit_count():
        return -1
    player = int(board.translate(PLAYER), 2)
    floor = int(board.translate(FLOOR), 2)

    # Pull backwards with other boxes removed. Each predecessor needs
    # ground both for the box and for the player standing behind it.
    # Only balanced two- and three-box boards use one table per goal.
    # Otherwise a single multi-source wave gives nearest-goal distances.
    match = count == goals.bit_count() and count in (2, 3)
    distance = []
    live = bound = 0
    while goals:
        area = frontier = (goals & -goals) if match else goals
        goals ^= frontier
        # A single set bit's bit_length gives a 1-based square index.
        # A cost of 41 rules this assignment out under the contest bound.
        dist = [41] * (len(board) + 1)
        distance.append(dist)
        steps = 0
        while frontier:
            if not match:
                bound += steps * (frontier & boxes).bit_count()
            while frontier:
                bit = frontier & -frontier
                frontier ^= bit
                dist[bit.bit_length()] = steps
            frontier = (floor ^ area) & (
                ((area << 1) & (floor >> 1)) | ((area >> 1) & (floor << 1)) |
                ((area << width) & (floor >> width)) | ((area >> width) & (floor << width)))
            area |= frontier
            steps += 1
        live |= area
    if boxes & ~live:
        return -1

    def assignment(layout):
        # Enumerate the 2! or 3! ways of matching boxes to distinct goals.
        i = layout.bit_length()
        j = (layout & -layout).bit_length()
        u = distance[0]
        v = distance[1]
        if count == 2:
            return min(u[i] + v[j], u[j] + v[i])
        rest = layout & (layout - 1)
        k = (rest & -rest).bit_length()
        w = distance[2]
        return min(u[i]+v[j]+w[k], u[i]+v[k]+w[j], u[j]+v[i]+w[k],
                   u[j]+v[k]+w[i], u[k]+v[i]+w[j], u[k]+v[j]+w[i])

    # A push shortens one box's optimistic distance by at most one.
    # Thus f = pushes + sum of distances never decreases along a path.
    # Use a stack per integer f to prefer deeper paths on ties.
    if match:
        bound = assignment(boxes)
        costs = {boxes: bound}
    # The contest guarantees that every solvable board needs at most 40 pushes.
    if bound > 40:
        return -1
    seen = {}
    buckets = [[] for _ in range(41)]
    buckets[bound].append((boxes, player, 0))
    for score, stack in enumerate(buckets):
        while stack:
            boxes, reach, depth = stack.pop()
            if depth == score:
                return depth
            # The first expansion of a component is optimal by consistency.
            # For this layout we can remember all closed components as a union.
            old = seen.get(boxes, 0)
            if reach & old:
                continue
            free = floor ^ boxes
            # Reuse cells found vertically in the same horizontal sweep.
            # Mask each step separately so no walk can cut through a corner.
            before = 0
            while before != reach:
                before = reach
                reach |= free & ((reach << width) | (reach >> width))
                reach |= free & ((reach << 1) | (reach >> 1))
            seen[boxes] = old | reach
            targets = live & free
            depth += 1
            for step in (1, width):
                pos = (reach << step) & boxes & (targets >> step)
                neg = (reach >> step) & boxes & (targets << step)
                for movable, forward in ((pos, True), (neg, False)):
                    while movable:
                        box = movable & -movable
                        movable ^= box
                        to = box << step if forward else box >> step
                        moved = boxes ^ box ^ to
                        if match:
                            h = costs.get(moved)
                            if h is None:
                                costs[moved] = h = assignment(moved)
                            cost = depth + h
                        else:
                            cost = score + 1 + dist[to.bit_length()] - dist[box.bit_length()]
                        if cost <= 40:
                            buckets[cost].append((moved, box, depth))
    return -1


if __name__ == '__main__':
    src = os.getenv('MAKEFUN_INPUT_DIR', '/input') + '/'
    dst = os.getenv('MAKEFUN_OUTPUT_DIR', '/output') + '/'
    name = os.listdir(src)[0]  # The harness mounts exactly one input file.
    with open(src + name, 'rb') as f:
        lines = f.read().splitlines()
    answers = []
    i = 1
    for _ in range(int(lines[0])):
        rows, width = map(int, lines[i].split())
        end = i + 1 + rows
        answers.append(str(solve(b''.join(lines[i+1:end]), width)))
        i = end
    with open(dst + name[:-3] + '.out', 'wb') as f:
        f.write(('\n'.join(answers) + '\n').encode())
    # All files are closed. This single-use process needs no shutdown hooks.
    os._exit(0)
