"""Power-up behaviour of the on/off latch (U3 Schmitt buffers + U4 flip-flop), swept over part tolerances.
   python latch_sim.py     ->  how often the latch ends up ON after the battery is connected (must be 0)"""
import itertools

def run(c14_to_rail, t_ramp, c14, c15, r_btn, r_clr, vtp, vtm):
    dt, T = 2e-5, 1.5
    vb = vc = 0.0; pre_o = clr_o = 0; q = 0; q_high_time = 0.0
    t = 0.0
    while t < T:
        vr = 3.3 * min(1.0, t / t_ramp)
        vb = vr if c14_to_rail else vb + (vr - vb) * dt / (r_btn * c14)
        vc += (vr - vc) * dt / (r_clr * c15)
        k = vr / 3.3
        if vr > 1.2:                                   # logic only defined above ~1.2 V supply
            pre_o = 1 if vb > vtp * k else (0 if vb < vtm * k else pre_o)
            clr_o = 1 if vc > vtp * k else (0 if vc < vtm * k else clr_o)
            if not pre_o: q = 1                        # /PRE low sets (also when both are low: Q = H)
            elif not clr_o: q = 0
            if q: q_high_time += dt
        t += dt
    return q, q_high_time

for name, rail in (("OLD  C14 to GND ", False), ("NEW  C14 to rail", True)):
    on = n = 0; worst = 0.0
    for t_ramp, c14, c15, vtp, vtm in itertools.product((1e-4, 2e-3, 3e-2), (0.8e-6, 1e-6, 1.2e-6), (0.8e-6, 1e-6, 1.2e-6),
                                                        (1.3, 1.7, 2.0), (0.6, 0.9, 1.2)):
        q, th = run(rail, t_ramp, c14, c15, 110e3, 100e3, vtp, vtm)
        n += 1; on += q; worst = max(worst, th)
    print(f"{name}: ends ON in {on} of {n} cases; longest time Q was high during power-up: {worst*1000:.1f} ms")
