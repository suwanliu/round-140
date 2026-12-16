import os


TABLES = tuple(map(bytes.maketrans, (b'#.BP*+G',) * 4,
                   (b'0010100', b'0000111', b'0001010', b'0111111')))


# One-based masks. The third board ends at bit 264 + 118 after trimming.
def solve(board, width, bits=[0, *map((1).__lshift__, range(382))]):
    # Leave the side walls in place between consecutive rows.
    boxes, goals, player, floor = map(int, map(board.strip(b'#').translate, TABLES), (2, 2, 2, 2))
    # A parked box needs floor on opposite sides to make a first push.
    if fixed := boxes & goals:
        floor &= ~fixed | floor << 1 & floor >> 1 | floor << width & floor >> width
        boxes &= floor
        goals &= floor
    match = (count := boxes.bit_count()) == goals.bit_count() in (2, 3)
    grid, frontier = floor, goals
    if match:
        # One 132-bit board per goal, with simultaneous reverse pushes.
        # At most 118 cells, then 14 guard bits for shifts of at most 12.
        lo, hi = goals & -goals, bits[goals.bit_length()]
        frontier = lo | hi << 132 | (goals ^ hi ^ lo) << 264
        grid |= grid << 132 | grid << 264
    left, right = grid >> 1, grid << 1
    # An unreachable pairing alone exceeds the 40-push cap.
    dist = [41] * 383
    steps, live = 0, frontier
    while frontier:
        while frontier:
            dist[i := frontier.bit_length()] = steps
            frontier -= bits[i]
        frontier = (grid ^ live) & (
            live << 1 & left | live >> 1 & right |
            live << width & grid >> width | live >> width & grid << width)
        live |= frontier
        steps += 1
    if match:
        live = floor & (live | live >> 132 | live >> 264)
        # The first usable index in each goal table is one.
        u, v, dist = dist, dist[132:265], dist[264:]
    if boxes & ~live or count > goals.bit_count():
        return -1
    # Stop early on spacious boards. Small rooms fill quickly enough
    # that computing all potential stands can cost more than it saves.
    early = floor.bit_count() > 20 * count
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
            # Anchor each 2x2 at its highest bit, including squares that
            # extend into the trimmed wall below bit zero.
            if count == 4:
                pair = free | free << 1
                gap = ~(pair | pair << width)
                gap |= gap >> 1
                if (gap | gap >> width) & boxes & ~goals:
                    continue
            needed = early and free & (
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
                        if count == 3:
                            h = (rest & -rest).bit_length()
                            a = min(a+dist[h], b+dist[h], u[j]+v[h]+dist[k],
                                    u[k]+v[h]+dist[j], u[h]+v[j]+dist[k], u[h]+v[k]+dist[j])
                        elif b < a:
                            a = b
                        # All other boxes parked, at most one more push in line.
                        # Negative indices probe masks above the 118-bit board.
                        if a < 2 and rest | bits[j + a*step] == goals:
                            return depth + a
                        cost = depth + a
                    else:
                        cost = score + 1 + dist[j] - dist[i]
                    if cost <= 40:
                        buckets[cost] = rest ^ bits[j], box, depth, buckets[cost]
    return -1


if __name__ == '__main__':
    src = os.getenv('MAKEFUN_INPUT_DIR', '/input') + '/'
    dst = os.getenv('MAKEFUN_OUTPUT_DIR', '/output') + '/'
    name, = os.listdir(src)
    f = open(src + name, 'rb', 0)
    lines = f.read().split()[1:]
    f.close()
    out = open(dst + name[:-3] + '.out', 'wb')
    while lines:
        rows, width = map(int, lines[:2])
        rows += 2
        out.write(b'%d\n' % solve(b''.join(lines[2:rows]), width))
        del lines[:rows]
    out.close()
    os._exit(0)
