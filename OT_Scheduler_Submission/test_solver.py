from solver import solve, check, repair, MODES


def test_modes():
    s = {'a': ('d', 2), 'b': ('d', 3)}
    r = {'x': 3, 'y': 2}
    t = ['1', '2']
    for mode in MODES:
        solutions, stats = solve(s, r, t, mode, limit=3)
        assert len(solutions) == 3
        for schedule in solutions:
            assert not check(s, r, t, schedule)


def test_impossible():
    solutions, stats = solve({'a': ('d', 9)}, {'x': 2}, ['1'])
    assert not solutions


def test_locks():
    s = {'a': ('d', 2), 'b': ('d', 2)}
    r = {'x': 2, 'y': 2}
    t = ['1', '2']
    solutions, stats = solve(s, r, t, locks={'a': ('x', '1'), 'b': ('y', '1')})
    assert not solutions
    assert check(s, r, t, {'a': ('x', '1'), 'b': ('x', '1')})


def test_repair():
    s = {'a': ('d', 2), 'b': ('e', 2)}
    r = {'x': 2, 'y': 2}
    t = ['1', '2']
    old = {'a': ('x', '1'), 'b': ('y', '1')}
    new = repair(s, r, t, old, [('x', '1')])
    assert new is not None
    assert new['a'] != old['a']
    assert new['b'] == old['b']
    assert not check(s, r, t, new)


if __name__ == '__main__':
    test_modes()
    test_impossible()
    test_locks()
    test_repair()
    print('All 4 tests passed.')
