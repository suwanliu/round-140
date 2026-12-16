import os


TABLES = [
    bytes.maketrans(b'#.BP*+G', bits)
    for bits in (b'0010100', b'0000111', b'0001010', b'0111111')
]


# Build the read-only, one-based cell masks once for the entire batch.
def solve(board, width, bits=[0] + [1 << i for i in range(432)]):
    # Leave the side walls in place between consecutive rows.
    board = board.strip(b'#')
    boxes, goals, player, floor = [int(board.translate(t), 2) for t in TABLES]
    if (count := boxes.bit_count()) > (goal_count := goals.bit_count()):
        return -1

    match = count == goal_count in (2, 3)
    grid = floor
    frontier = goals
    if match:
        # One 144-bit board per goal, with simultaneous reverse pushes.
        # Trimming the outside wall leaves at most 118 bits per copy.
        lo, hi = goals & -goals, bits[goals.bit_length()]
        frontier = lo | hi << 144 | (goals ^ hi ^ lo) << 288
        grid *= 1 | 1 << 144 | 1 << 288
    left, right = grid >> 1, grid << 1
    above, below = grid >> width, grid << width
    # An unreachable pairing alone exceeds the 40-push cap.
    dist = [41] * 433
    steps = 0
    live = frontier
    while frontier:
        while frontier:
            dist[i := frontier.bit_length()] = steps
            frontier -= bits[i]
        frontier = (grid ^ live) & (
            live << 1 & left | live >> 1 & right |
            live << width & above | live >> width & below)
        live |= frontier
        steps += 1
    if match:
        live = floor & (live | live >> 144 | live >> 288)
        # The first usable index in each goal table is one.
        u, v, dist = dist, dist[144:289], dist[288:]
    if boxes & ~live:
        return -1
    early_stop = floor.bit_count() > 42
    directions = (1, -1, width, -width)
    seen = {}
    # The root has no competitors. Score each push on insertion, with
    # exact assignment for two or three mandatory goals and relative
    # changes in the distance sum for a shared wave.
    # Each bucket is a stack linked through its last field.
    buckets = [()] * 41
    buckets[0] = boxes, player, 0, ()
    for score in range(41):
        while buckets[score]:
            boxes, reach, depth, buckets[score] = buckets[score]
            if boxes & goals == boxes:
                return depth
            if reach & (old := seen.get(boxes, 0)):
                continue
            free = floor ^ boxes
            # In a blocked 2x2 square no box can be the first to move.
            # Skip the cost on short searches, then check even tied moves.
            if count == 4 and len(seen) >= 5:
                pair = free | free >> 1
                gap = ~(pair | pair >> width)
                gap |= gap << 1
                if (gap | gap << width) & boxes & ~goals:
                    continue
            # Once all potential pushing positions are reachable, we can stop.
            needed = early_stop and free & (
                boxes << width | boxes >> width | boxes << 1 | boxes >> 1)
            while True:
                before = reach
                reach |= free & (reach << 1 | reach >> 1)
                reach |= free & (reach << width | reach >> width)
                if before == reach or needed and reach & needed == needed:
                    break
            seen[boxes] = old | reach
            targets = live ^ boxes
            depth += 1
            for step in directions:
                movable = boxes & (reach << step & targets >> step if step > 0 else
                                   reach >> -step & targets << -step)
                while movable:
                    box = bits[i := movable.bit_length()]
                    movable -= box
                    j = i + step
                    rest = boxes ^ box
                    if match:
                        # j is the pushed box. Match it and the other one
                        # or two boxes over all 2 or 6 assignments.
                        k = rest.bit_length()
                        a, b = u[j]+v[k], u[k]+v[j]
                        if count == 2:
                            cost = depth + (a if a < b else b)
                        else:
                            h = (rest & -rest).bit_length()
                            cost = depth + min(
                                a+dist[h], b+dist[h], u[j]+v[h]+dist[k],
                                u[k]+v[h]+dist[j], u[h]+v[j]+dist[k], u[h]+v[k]+dist[j])
                    else:
                        cost = score + 1 + dist[j] - dist[i]
                    if cost <= 40:
                        buckets[cost] = rest ^ bits[j], box, depth, buckets[cost]
    return -1


if __name__ == '__main__':
    src = os.getenv('MAKEFUN_INPUT_DIR', '/input') + '/'
    dst = os.getenv('MAKEFUN_OUTPUT_DIR', '/output') + '/'
    name, = os.listdir(src)  # The harness mounts exactly one input file.
    f = open(src + name, 'rb', 0)
    lines = f.read().split()[1:]
    f.close()
    out = open(dst + name[:-3] + '.out', 'wb')
    while lines:
        rows, width = int(lines.pop(0)), int(lines.pop(0))
        out.write(b'%d\n' % solve(b''.join(lines[:rows]), width))
        del lines[:rows]
    out.close()
    os._exit(0)
