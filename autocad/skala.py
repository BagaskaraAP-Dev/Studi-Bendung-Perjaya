"""Skala tiap lembar dan posisi kirinya di ruang model (meter)."""
N = 10
SKALA = {1: 1000, 2: 750, 3: 400, 4: 400, 5: 400, 6: 250, 7: 100, 8: 250, 9: 400, 10: 2000}
X0, _x = {}, 0.0
for _i in range(1, N + 1):
    X0[_i] = _x
    _x += 420 * SKALA[_i] / 1000 + 30
