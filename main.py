"""Minimum pushes for a batch of walled Sokoban levels."""
import os


# Translate the seven input symbols directly to binary strings.
TABLES = [
    bytes.maketrans(b'#.BP*+G', bits)
    for bits in (b'0010100', b'0000111', b'0001010', b'0111111')
]


def solve(board, width):
    # One bit per cell, including the outer wall to separate successive rows.
    boxes, goals, player, floor = [int(board.translate(t), 2) for t in TABLES]
    if not boxes & ~goals:
        return 0
    count = boxes.bit_count()
    goal_count = goals.bit_count()
    if count > goal_count:
        return -1

    # Pull backwards with other boxes removed. Each predecessor needs
    # ground both for the box and for the player standing behind it.
    # Only balanced two- and three-box boards use one table per goal.
    # Otherwise a single multi-source wave gives nearest-goal distances.
    match = count == goal_count and count in (2, 3)
    # Support squares for reverse pulls depend only on the walls.
    left, right = floor >> 1, floor << 1
    above, below = floor >> width, floor << width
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
                ((area << 1) & left) | ((area >> 1) & right) |
                ((area << width) & above) | ((area >> width) & below))
            area |= frontier
            steps += 1
        live |= area
    if boxes & ~live:
        return -1

    def assignment(layout):
        # Enumerate the 2! or 3! ways of matching boxes to distinct goals.
        i = layout.bit_length()
        j = (layout & -layout).bit_length()
        if count == 2:
            return min(u[i] + v[j], u[j] + v[i])
        rest = layout & (layout - 1)
        k = (rest & -rest).bit_length()
        return min(u[i]+v[j]+w[k], u[i]+v[k]+w[j], u[j]+v[i]+w[k],
                   u[j]+v[k]+w[i], u[k]+v[i]+w[j], u[k]+v[j]+w[i])

    # A push shortens one box's optimistic distance by at most one.
    # Thus f = pushes + sum of distances never decreases along a path.
    # Use a stack per integer f to prefer deeper paths on ties.
    if match:
        u, v = distance[:2]
        w = dist  # The last table is needed only for the third goal.
        bound = assignment(boxes)
        costs = {boxes: bound}
    # The contest guarantees that every solvable board needs at most 40 pushes.
    if bound > 40:
        return -1
    # In small rooms, finishing the walk usually costs less than computing
    # a separate stopping mask. This threshold only chooses the walk method.
    early_stop = count <= 2 and floor.bit_count() > 42
    directions = ((1, True), (1, False), (width, True), (width, False))
    seen = {}
    buckets = [[] for _ in range(41)]
    buckets[bound].append((boxes, player, 0))
    for score, stack in enumerate(buckets):
        while stack:
            boxes, reach, depth = stack.pop()
            if depth == score:
                return depth
            # Consistency makes the first expansion of each component optimal.
            # Save only player positions whose pushes are accounted for.
            old = seen.get(boxes, 0)
            if reach & old:
                continue
            free = floor ^ boxes
            # All pushes start and end next to a box.
            needed = early_stop and free & (
                (boxes << width) | (boxes >> width) | (boxes << 1) | (boxes >> 1))
            # Reuse cells found vertically in the same horizontal sweep.
            # Mask each step separately so no walk can cut through a corner.
            before = 0
            while before != reach:
                before = reach
                reach |= free & ((reach << width) | (reach >> width))
                reach |= free & ((reach << 1) | (reach >> 1))
                if needed and reach & needed == needed:
                    break
            seen[boxes] = old | reach
            # The initial boxes and every subsequent destination are live.
            targets = live ^ boxes
            depth += 1
            for step, forward in directions:
                if forward:
                    movable = (reach << step) & boxes & (targets >> step)
                else:
                    movable = (reach >> step) & boxes & (targets << step)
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
    f = open(src + name, 'rb')
    lines = f.read().splitlines()
    f.close()
    answers = []
    i = 1
    for _ in range(int(lines[0])):
        rows, width = map(int, lines[i].split())
        end = i + 1 + rows
        answers.append(str(solve(b''.join(lines[i+1:end]), width)))
        i = end
    f = open(dst + name[:-3] + '.out', 'wb')
    f.write(('\n'.join(answers) + '\n').encode())
    f.close()
    # All files are closed. This single-use process needs no shutdown hooks.
    os._exit(0)
