import os


TABLES = [
    bytes.maketrans(b'#.BP*+G', bits)
    for bits in (b'0010100', b'0000111', b'0001010', b'0111111')
]


def assignment(layout, u, v, dist):
    i = layout.bit_length()
    j = (layout & -layout).bit_length()
    # The last table is v on two-goal boards and a separate table on three.
    if v is dist:
        return min(u[i] + v[j], u[j] + v[i])
    layout &= layout - 1
    k = (layout & -layout).bit_length()
    return min(u[i]+v[j]+dist[k], u[i]+v[k]+dist[j], u[j]+v[i]+dist[k],
               u[j]+v[k]+dist[i], u[k]+v[i]+dist[j], u[k]+v[j]+dist[i])


def solve(board, width):
    # Keep the walls between rows. Only the ends of the bitboards are trimmed.
    board = board.strip(b'#')
    boxes, goals, player, floor = [int(board.translate(t), 2) for t in TABLES]
    if boxes & goals == boxes:
        return 0
    if (count := boxes.bit_count()) > (goal_count := goals.bit_count()):
        return -1

    match = count == goal_count and count in (2, 3)
    left, right = floor >> 1, floor << 1
    above, below = floor >> width, floor << width
    distance = []
    pending = [goals]
    bound = live = 0
    if count == goal_count == 4:
        can = boxes
        # Price each mandatory goal by relaxed push layers, skipping one in four.
        while missing := goals & ~can:
            pending.append(missing)
            old = can
            can |= floor & (((can & right) << 1) | ((can & left) >> 1) |
                            ((can & below) << width) | ((can & above) >> width))
            if old == can:
                return -1
        del pending[2::4]
        bound = sum(map(int.bit_count, pending[1:]))

    # Separate waves for exact matching. Otherwise seed one shared wave.
    remaining = goals
    while remaining:
        if match:
            pending = [remaining & -remaining]
        remaining ^= pending[0]
        area = frontier = pending.pop()
        steps = -len(pending)
        dist = [41] * 145  # One-based, at most 12 x 12 cells and 40 pushes.
        distance.append(dist)
        while frontier or pending:
            if not match:
                bound += steps * (frontier & boxes).bit_count()
            while frontier:
                i = frontier.bit_length()
                dist[i] = steps
                frontier ^= 1 << (i - 1)
            frontier = (floor ^ area) & (
                ((area << 1) & left) | ((area >> 1) & right) |
                ((area << width) & above) | ((area >> width) & below))
            if pending:
                frontier |= pending.pop() & ~area
            area |= frontier
            steps += 1
        live |= area

    if match:
        u, v = distance[:2]
        bound = assignment(boxes, u, v, dist)
    if boxes & ~live or bound > 40:
        return -1
    early_stop = count <= 2 and floor.bit_count() > 42
    directions = (1, -1, width, -width)
    seen = {}
    # A nonempty bucket links to the previous head in its last field.
    buckets = [()] * 41
    buckets[bound] = boxes, player, 0, bound, ()
    for score in range(bound, 41):
        while buckets[score]:
            boxes, reach, depth, raw, buckets[score] = buckets[score]
            if depth == raw and boxes & goals == boxes:
                return depth
            if reach & (old := seen.get(boxes, 0)) or depth == 40:
                continue
            free = floor ^ boxes
            # Once all potential pushing positions are reachable, we can stop.
            needed = early_stop and free & (
                (boxes << width) | (boxes >> width) | (boxes << 1) | (boxes >> 1))
            while True:
                before = reach
                reach |= free & ((reach << 1) | (reach >> 1))
                reach |= free & ((reach << width) | (reach >> width))
                if (needed and reach & needed == needed) or before == reach:
                    break
            seen[boxes] = old | reach
            targets = live ^ boxes
            depth += 1
            for step in directions:
                if step > 0:
                    movable = (reach << step) & boxes & (targets >> step)
                else:
                    movable = (reach >> -step) & boxes & (targets << -step)
                while movable:
                    box = movable & -movable
                    movable -= box
                    to = box << step if step > 0 else box >> -step
                    moved = boxes ^ box ^ to
                    # After a push the player is on the old box square.
                    if moved in seen and box & seen[moved]:
                        continue
                    cost = (depth + assignment(moved, u, v, dist) if match else
                            raw + 1 + dist[to.bit_length()] - dist[box.bit_length()])
                    if cost <= 40:
                        # Four-box estimates can be negative. Clamp only the priority.
                        slot = cost if cost >= depth else depth
                        buckets[slot] = moved, box, depth, cost, buckets[slot]
    return -1


if __name__ == '__main__':
    src = os.environ.get('MAKEFUN_INPUT_DIR', '/input') + '/'
    dst = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output') + '/'
    name, = os.listdir(src)  # The harness mounts exactly one input file.
    f = open(src + name, 'rb', 0)
    lines = f.read().split()[1:]
    f.close()
    answers = b''
    while lines:
        rows, width = int(lines.pop(0)), int(lines.pop(0))
        answers += b'%d\n' % solve(b''.join(lines[:rows]), width)
        del lines[:rows]
    f = open(dst + name[:-3] + '.out', 'wb')
    f.write(answers)
    f.close()
    os._exit(0)
