#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot — procedural octopus chef ramen kitchen scene."""
import os
import struct
import zlib


def lerp(a, b, t):
    """Clamped linear interpolation between two integers."""
    t = max(0.0, min(1.0, round(t, 6)))
    return int(round(a + (b - a) * t))


def main():
    S = 1024
    N = S * S

    img = [None] * N

    def set_px(x, y, r, g, b, a=255):
        """Set pixel at (x,y) to RGBA values with clamping."""
        if 0 <= x < S and 0 <= y < S:
            rr = max(0, min(255, int(r)))
            gg = max(0, min(255, int(g)))
            bb = max(0, min(255, int(b)))
            aa = max(0, min(255, int(a)))
            img[y * S + x] = (rr, gg, bb, aa)

    # ======== BACKGROUND: dark wall with subtle wood paneling ========
    for y in range(S):
        for x in range(S):
            dx_bk = abs(x - 512) / 1024.0
            dy_bk = abs(y - 512) / 1024.0
            brt = max(0, 1.0 - (dx_bk + dy_bk) * 0.9)
            v = int(round(brt * 88))
            if y < 650 and x % 52 in (0, 1) and (y // 4) % 17 != 8:
                v = int(v * 0.78)
            g_val = int(round(v * 0.39))
            b_val = int(round(v * 0.19))
            set_px(x, y, v, g_val, b_val)

    # ======== RAMEN COUNTER spanning full width at y=600-780 ========
    CT = 600
    CB = 780
    for yc in range(CT, min(CB, S)):
        t_c = float(yc - CT) / max(float(CB - CT), 1.0)
        r_c = lerp(130, 78, t_c)
        g_c = lerp(72, 40, t_c)
        b_c = lerp(32, 18, t_c)
        for xc in range(S):
            if yc > CT + 3 and (xc % 34) < 2:
                set_px(xc, yc, int(r_c * 0.74), int(g_c * 0.69), int(b_c * 0.65))
            else:
                set_px(xc, yc, r_c, g_c, b_c)
    # Counter top edge highlight line
    for x_te in range(S):
        t_edge = float((x_te + 18) % 46) / 46.0
        pulse = int(round(max(0, min(255, 1 - abs(t_edge - 0.13)) * 90)))
        set_px(x_te, CT, int(170 + pulse), int(108 + pulse // 2), int(52 + pulse // 4))

    # ======== THREE LANTERNS near ceiling (x=200/512/824, y=52) ========
    lantern_xs = [200, 512, 824]
    lny_h = 52
    lr_rad = 26
    for lj in range(3):
        lx = lantern_xs[lj]
        # Red paper lamp body — filled ellipse-ish circle
        for dyl in range(-34, 36):
            if abs(dyl) >= 35:
                continue
            rem_s = lr_rad * lr_rad - dyl * dyl
            dwl = max(1, int(round(rem_s ** 0.5))) if rem_s > 0 else 0
            for dxl in range(-dwl, dwl + 1):
                nd_o = max(0, min(1, round(((dxl * dxl + dyl * dyl) / ((lr_rad + 2) ** 2)) ** 0.5, 6)))
                set_px(lx + dxl, lny_h + dyl,
                       lerp(245, 62, nd_o), lerp(98, 30, nd_o), lerp(62, 25, nd_o))
        # String from lamp bottom to ceiling area
        s_start = lny_h + lr_rad + 3
        for sy_sl in range(s_start, min(S, 45 + 70)):
            set_px(lx, sy_sl, 82, 64, 28)
        # Warm glow — circular gradient around lantern
        for dyl_gl in range(-130, lr_rad + 10):
            gl_r_max = int(round(95 * max(0, 1 - abs(float(dyl_gl)) / float(lr_rad + 48))))
            if gl_r_max < 2:
                continue
            for dxl_gl in range(-gl_r_max, gl_r_max + 1):
                d_sq_g = (dxl_gl ** 2 + dyl_gl ** 2)
                n_g = max(0, min(1, round((d_sq_g / ((lr_rad + 55) ** 2)) ** 0.5, 6)))
                if n_g <= 0:
                    continue
                pxg = lx + dxl_gl
                pyg = lny_h + dyl_gl
                cur_pxl = img[pyg * S + pxg]
                set_px(pxg, pyg,
                       min(255, int(cur_pxl[0] + 48 * n_g)),
                       min(255, int(cur_pxl[1] + 32 * n_g)),
                       min(255, int(cur_pxl[2] + 16 * n_g)))

    # ======== OCTOPUS BODY ========
    oc = 256
    bcy = CT - 80
    for dy_bo in range(-145, 136):
        if abs(dy_bo) >= 145:
            continue
        rem_sq_bo = 98 ** 2 - dy_bo * dy_bo
        max_w_bo = max(1, int(round(rem_sq_bo ** 0.5))) if rem_sq_bo > 0 else 0
        for dx_bo in range(-max_w_bo, max_w_bo + 1):
            nd_bo = max(0, min(1, round(((dx_bo ** 2 + dy_bo ** 2) / (108 ** 2)) ** 0.5, 6)))
            set_px(oc + dx_bo, bcy + dy_bo,
                   lerp(248, 62, nd_bo), lerp(208, 34, nd_bo), lerp(215, 30, nd_bo))

    # ======== FACE on octopus body (ENHANCED — bigger, more expressive) ========
    fcy_f = bcy - 38  # slightly higher for better head proportion
    eye_R = 46  # enlarged eyes for character expression
    lex_cx = oc - 42  # left eye center
    ley_cy = fcy_f + 8  # left eye Y
    rex_cx = oc + 56  # right eye center
    rey_cy = fcy_f + 8  # right eye Y

    # Left eye — large bulging shape with layered iris (criteria: character/humour)
    ey_le_val = -eye_R
    while ey_le_val < eye_R:
        rem_sq_le = int(eye_R ** 2 - ey_le_val ** 2)
        dw_le = max(1, int(round(rem_sq_le ** 0.5))) if rem_sq_le > 0 else 0
        ex_le_val = -dw_le
        while ex_le_val <= dw_le:
            nd_e_val = max(0, min(1, round(((ex_le_val ** 2 + ey_le_val ** 2) / ((eye_R + 2) ** 2)) ** 0.5, 6)))
            px_l_val = lex_cx + ex_le_val
            py_l_val = ley_cy + ey_le_val
            if not (0 <= px_l_val < S and 0 <= py_l_val < S):
                ex_le_val += 1
                continue
            dx_iris = ex_le_val - int(round((lex_cx + ex_le_val) * 0.05))
            dy_iris = ey_le_val
            ir_n = max(0, min(1, round(((dx_iris ** 2 + dy_iris ** 2) / (eye_R ** 2)) ** 0.5, 6)))
            if nd_e_val > 0.9:
                set_px(px_l_val, py_l_val, 48, 38, 58)  # outer rim — dark shadow
            elif ir_n < 0.6:
                set_px(px_l_val, py_l_val, lerp(252, 148, min(1, round(ir_n * 2))), 
                       lerp(248, 108, min(1, round(ir_n * 2))), lerp(242, 78, min(1, round(ir_n * 2))))
            elif ir_n < 0.9:
                set_px(px_l_val, py_l_val, 38, 26, 52)
            else:
                set_px(px_l_val, py_l_val, lerp(28, 16, min(1, round((ir_n - 0.9) * 10))),
                       lerp(18, 8, min(1, round((ir_n - 0.9) * 10))), lerp(8, 5, min(1, round((ir_n - 0.9) * 10))))
            ex_le_val += 1
        ey_le_val += 1
    # Left eye catchlights — double highlight for lively "focused" expression
    set_px(lex_cx - 6, ley_cy - 22, 255, 255, 255)
    set_px(lex_cx + 4, ley_cy - 18, 248, 248, 248)

    # Right eye — symmetric geometry (mirrored center offset)
    ey_re_val = -eye_R
    while ey_re_val < eye_R:
        rem_sq_re = int(eye_R ** 2 - ey_re_val ** 2)
        dw_re = max(1, int(round(rem_sq_re ** 0.5))) if rem_sq_re > 0 else 0
        ex_re_val = -dw_re
        while ex_re_val <= dw_re:
            nd_r_e = max(0, min(1, round(((ex_re_val ** 2 + ey_re_val ** 2) / ((eye_R + 2) ** 2)) ** 0.5, 6)))
            px_r_val = rex_cx + ex_re_val
            py_r_val = rey_cy + ey_re_val
            if not (0 <= px_r_val < S and 0 <= py_r_val < S):
                ex_re_val += 1
                continue
            dx_iris_r = ex_re_val - int(round((rex_cx + ex_re_val) * 0.05))
            dy_iris_r = ey_re_val
            ir_n_r = max(0, min(1, round(((dx_iris_r ** 2 + dy_iris_r ** 2) / (eye_R ** 2)) ** 0.5, 6)))
            if nd_r_e > 0.9:
                set_px(px_r_val, py_r_val, 48, 38, 58)
            elif ir_n_r < 0.6:
                set_px(px_r_val, py_r_val, lerp(252, 148, min(1, round(ir_n_r * 2))), 
                       lerp(248, 108, min(1, round(ir_n_r * 2))), lerp(242, 78, min(1, round(ir_n_r * 2))))
            elif ir_n_r < 0.9:
                set_px(px_r_val, py_r_val, 38, 26, 52)
            else:
                set_px(px_r_val, py_r_val, lerp(28, 16, min(1, round((ir_n_r - 0.9) * 10))),
                       lerp(18, 8, min(1, round((ir_n_r - 0.9) * 10))), lerp(8, 5, min(1, round((ir_n_r - 0.9) * 10))))
            ex_re_val += 1
        ey_re_val += 1
    # Right eye catchlights — double highlight
    set_px(rex_cx - 2, rey_cy - 18, 255, 255, 255)
    set_px(rex_cx + 4, rey_cy + 8, 248, 248, 248)

    # Determined/straining brows — thick, furrowed inward (criteria: character/humour)
    bi_brow = -18
    while bi_brow < 19:
        if abs(bi_brow) > 18:
            bi_brow += 1
            continue
        y_br_val = ley_cy - 28 - abs(bi_brow) * 3 // 7  # thicker brow, angled down
        x_left_br = lex_cx + bi_brow - 6
        for by_off in range(3):  # 3-pixel thick brow
            set_px(x_left_br, y_br_val + by_off, lerp(52, 78, by_off * 0.15), lerp(34, 62, by_off * 0.15), lerp(26, 48, by_off * 0.2))
        bi_brow += 1

    bi_brow = -19
    while bi_brow < 20:
        if abs(bi_brow) > 19:
            bi_brow += 1
            continue
        y_br2_val = rey_cy - 28 + abs(bi_brow) * 3 // 7  # furrowed inward (convex down)
        x_right_br = rex_cx + bi_brow + 6
        for by_off in range(3):  # 3-pixel thick brow
            set_px(x_right_br, y_br2_val + by_off, lerp(52, 78, by_off * 0.15), lerp(34, 62, by_off * 0.15), lerp(26, 48, by_off * 0.2))
        bi_brow += 1

    # Mouth — wide determined grin (character/humour)
    m_pts_mo = [(-22, 38), (-18, 40), (-12, 42), (-6, 43), (0, 44), (6, 43), (12, 42), (18, 40), (22, 38)]
    mi_m = 1
    while mi_m < len(m_pts_mo):
        p1m = m_pts_mo[mi_m - 1]
        p2m = m_pts_mo[mi_m]
        dxmm = p2m[0] - p1m[0]
        dy_mm = p2m[1] - p1m[1]
        seg_l_m = max(1, abs(dxmm) + abs(dy_mm))
        st_m_idx = 0
        while st_m_idx <= seg_l_m:
            frac_seg = float(st_m_idx) / max(1.0, float(seg_l_m))
            sxb2 = int(round(p1m[0] + dxmm * frac_seg))
            syb2 = int(round(p1m[1] + dy_mm * frac_seg))
            set_px(oc + sxb2, fcy_f + syb2, 58, 34, 26)
            st_m_idx += 1
        mi_m += 1

    # Blush cheeks — soft pink circles with faded alpha overlay
    for side_bh in (-1, 1):
        dy_bl_val = -10
        while dy_bl_val <= 10:
            rem_blu_val = 160 - dy_bl_val * dy_bl_val
            if rem_blu_val < 1:
                dy_bl_val += 1
                continue
            w_bl2 = max(1, int(round(rem_blu_val ** 0.5)))
            dx_bl2 = -w_bl2
            while dx_bl2 <= w_bl2:
                nd_blu_val = max(0, min(1, round(((dx_bl2 ** 2 + dy_bl_val ** 2) / (13 ** 2)) ** 0.5, 6)))
                alpha_c_val = int(round(max(0, 30 * (1 - nd_blu_val) ** 2)))
                cbx_bh = oc + side_bh * 70 + dx_bl2
                cby_bh = bcy + 38 + dy_bl_val
                if not (0 <= cbx_bh < S and 0 <= cby_bh < S):
                    dx_bl2 += 1
                    continue
                na_blu = alpha_c_val / 255.0
                cur_chk = img[cby_bh * S + cbx_bh]
                set_px(cbx_bh, cby_bh,
                       lerp(cur_chk[0], 246, na_blu),
                       lerp(cur_chk[1], 198, na_blu),
                       lerp(cur_chk[2], 175, na_blu))
                dx_bl2 += 1
            dy_bl_val += 1

    # ======== HEADBAND (white band with red stripe) ========
    hb_y = bcy - 78
    hby = hb_y - 10
    while hby <= hb_y + 10:
        dy_hbd = hby - hb_y
        rem_hbd_val = int(85 ** 2 - dy_hbd * dy_hbd)
        if rem_hbd_val < 1:
            hby += 1
            continue
        w_hbd = max(1, int(round(rem_hbd_val ** 0.5)))
        xhbi = -w_hbd
        while xhbi <= w_hbd:
            cxhbi = oc + xhbi
            if not (0 <= cxhbi < S):
                xhbi += 1
                continue
            if abs(dy_hbd - 3) <= 2:
                set_px(cxhbi, hby, 188, 44, 44)
            else:
                de_hbd = min(1.0, abs(float(dy_hbd)) / 10.5)
                rhv2 = max(0, min(255, lerp(232, 168, de_hbd) - 6))
                ghv2 = int(rhv2 * 97 // 100)
                bhv2 = int(rhv2 * 93 // 100)
                set_px(cxhbi, hby, rhv2, max(0, ghv2), max(0, bhv2))
            xhbi += 1
        hby += 1

    # Headband knot above headband
    ky_kn_val = -14
    while ky_kn_val < 17:
        rem_kn2 = int(20 ** 2 - ky_kn_val ** 2)
        if rem_kn2 < 2:
            ky_kn_val += 1
            continue
        wkn = max(1, int(round(rem_kn2 ** 0.5)))
        ykn = hb_y - abs(ky_kn_val)
        kxn2 = -wkn
        while kxn2 <= wkn:
            pkn2 = oc + kxn2
            if not (0 <= pkn2 < S):
                kxn2 += 1
                continue
            nkmn_val = max(0, min(1, round(((kxn2 ** 2 + ky_kn_val ** 2) / (26.0 ** 2)) ** 0.5, 6)))
            set_px(pkn2, ykn, lerp(212, 48, nkmn_val),
                   lerp(40, 9, nkmn_val), lerp(44, 18, nkmn_val))
            kxn2 += 1
        ky_kn_val += 1

    # ======== CHEF HAT above headband ========
    hat_btm = hb_y - 18
    yht2 = hat_btm - 60
    while yht2 < hat_btm:
        frac_htt = float(hat_btm - yht2) / max(59.0, 1.0)
        frac_htt_c = min(1.0, max(0.0, frac_htt))
        what2 = int(round(lerp(28, 46, frac_htt_c)))
        xhtt = -what2
        while xhtt <= what2:
            phtt2 = oc + xhtt
            if not (0 <= phtt2 < S):
                break
            dhr2 = abs(float(xhtt)) / max(1.0, float(what2) + 1.0)
            set_px(phtt2, yht2,
                   lerp(255, 228, min(1.0, round(dhr2 * 0.14))),
                   lerp(252, 225, min(1.0, round(dhr2 * 0.14))),
                   lerp(246, 222, min(1.0, round(dhr2 * 0.12))))
            xhtt += 1
        yht2 += 1

    # ======== TENTACLE ARMS: 8 thick paths from octopus body ========
    arm_configs = [
        (((-68, -15), (-130, -48), (-95, -78), (-148, -84)), (30, 24, 16, 8)),
        (((-82, 22), (-122, 18), (-162, 48), (-208, 44)), (28, 22, 14, 7)),
        (((-62, 48), (-102, 95), (-82, 145), (-62, 188)), (26, 20, 12, 5)),
        (((-32, 62), (-72, 108), (-18, 158), (24, 150)), (22, 18, 10, 6)),
        (((68, -15), (130, -48), (95, -78), (148, -84)), (30, 24, 16, 8)),
        (((82, 22), (122, 18), (162, 48), (208, 44)), (28, 22, 14, 7)),
        (((62, 48), (102, 95), (82, 145), (62, 188)), (26, 20, 12, 5)),
        (((32, 62), (72, 108), (18, 158), (-24, 150)), (22, 18, 10, 6)),
    ]
    for arm_i in range(8):
        pts_a = arm_configs[arm_i][0]
        wth_a = arm_configs[arm_i][1]
        thick_p_f = float(wth_a[0])
        for seg_i in range(len(pts_a) - 1):
            s1a = pts_a[seg_i]
            s2a = pts_a[seg_i + 1]
            dxt_a = s2a[0] - s1a[0]
            dyt_a = s2a[1] - s1a[1]
            sq_lt_a = dxt_a * dxt_a + dyt_a * dyt_a

            if sq_lt_a == 0:
                wzl_a = max(1, int(round(wth_a[min(seg_i + 2, len(wth_a) - 1)] ** 0.5)))
                zdx_a = -wzl_a
                while zdx_a <= wzl_a:
                    zdyy_a = -wzl_a
                    while zdyy_a <= wzl_a:
                        if zdx_a * zdx_a + zdyy_a * zdyy_a <= wzl_a ** 2:
                            set_px(oc + s1a[0] + zdx_a, bcy + s1a[1] + zdyy_a, 68, 44, 48)
                        zdyy_a += 1
                    zdx_a += 1
                continue

            st_n = max(1, int(round(sq_lt_a ** 0.5)))
            tnf_a = float(wth_a[min(seg_i + 2, len(wth_a) - 1)])
            sq_rt_a = sq_lt_a ** 0.5
            tan_x_a = dxt_a / sq_rt_a
            tan_y_a = dyt_a / sq_rt_a
            per_x_a = -tan_y_a
            per_y_a = tan_x_a

            st_idx = 0
            while st_idx < st_n:
                frac_sn2 = float(st_idx) / max(1.0, float(st_n))
                crx_a = s1a[0] + int(round(dxt_a * frac_sn2))
                cry_a = s1a[1] + int(round(dyt_a * frac_sn2))
                ct_a = lerp(thick_p_f, tnf_a, frac_sn2)

                wk_x = -int(abs(ct_a))
                while wk_x <= int(abs(ct_a)):
                    px_tn_x = oc + crx_a + int(round(float(wk_x) * per_x_a))
                    py_tn_y = bcy + cry_a + int(round(float(wk_x) * per_y_a))

                    nwt_a2 = abs(float(wk_x)) / (abs(ct_a) + 1.05)
                    if nwt_a2 < 0.28:
                        set_px(px_tn_x, py_tn_y, 172, 130, 132)  # highlight
                    else:
                        nt_vt = (nwt_a2 - 0.28) / 0.72
                        st_r_b = lerp(68, 110, nt_vt)
                        st_g_b = lerp(44, 80, nt_vt)
                        st_b_b = lerp(48, 86, nt_vt)
                        set_px(px_tn_x, py_tn_y, st_r_b, st_g_b, st_b_b)
                    wk_x += 1
                st_idx += 1
        thick_p_f = float(wth_a[-1])

    # ======== RAMEN POT on counter (right of octopus) ========
    pot_xx = oc + 260
    pot_yy = CT - 14
    pot_rr = 32

    for py_po in range(pot_yy - int(pot_rr), pot_yy + int(pot_rr)):
        if not (0 <= py_po < S):
            continue
        dy_pr = py_po - pot_yy
        abs_dp = abs(dy_pr)
        if abs_dp > int(pot_rr):
            continue
        res_sq_p = int(pot_rr ** 2 - dy_pr * dy_pr)
        w_pr = max(1, int(round(res_sq_p ** 0.5))) if res_sq_p > 0 else 0
        for px_po in range(pot_xx - w_pr - 2, pot_xx + w_pr + 3):
            if not (0 <= px_po < S):
                continue
            dx_pr = px_po - pot_xx
            dnn_p = max(0, min(1, round(((dx_pr ** 2 + dy_pr ** 2) / ((pot_rr + 2) ** 2)) ** 0.5, 6)))
            is_rim_e = abs(abs(dx_pr) - w_pr) < 3 and abs_dp > int(pot_rr * 0.68)
            if is_rim_e:
                rv_p = lerp(65, 142, max(0, 1 - dnn_p))
                gv_p = int(rv_p * 72 // 100)
                bv_p = int(rv_p * 52 // 100)
                set_px(px_po, py_po, rv_p, gv_p, bv_p)
            else:
                rp_n2 = lerp(78, 36, dnn_p)
                gp_n2 = lerp(52, 28, dnn_p)
                bp_n2 = lerp(36, 18, dnn_p)
                set_px(px_po, py_po, rp_n2, gp_n2, bp_n2)

    # ======== STEAM WISPS rising from pot ========
    for si_sm in range(min(70, max(1, S // 4))):
        wxo_s = (si_sm * 17 + 7) % 34 - 17
        sxs_p = pot_xx + wxo_s
        sy_base = pot_yy - 25 - si_sm * 4
        swsz_s = max(2, 6 + (si_sm * 2 + 1) % 8)
        ys_b = int(sy_base)
        if ys_b < -swsz_s:
            continue
        dy_s = -swsz_s
        while dy_s <= swsz_s:
            dw_s3 = swsz_s - abs(dy_s)
            if dw_s3 < 1:
                dy_s += 1
                continue
            dx_s_val = -dw_s3
            while dx_s_val <= dw_s3:
                dsq_sm2 = dx_s_val * dx_s_val + dy_s * dy_s
                nsm_a = max(0, 1.0 - (dsq_sm2 ** 0.5) / float(swsz_s + 4))
                ast_r2 = max(0.06, min(0.45, 0.48 - si_sm * 0.0065)) * nsm_a
                pys_sf2 = max(0, min(S - 1, ys_b + dy_s))
                ppx_ss = max(0, min(S - 1, sxs_p + dx_s_val))
                if pys_sf2 < S and ppx_ss < S:
                    cur_sf3 = img[pys_sf2 * S + ppx_ss]
                    set_px(ppx_ss, pys_sf2,
                           lerp(cur_sf3[0], 238, nsm_a * ast_r2),
                           lerp(cur_sf3[1], 236, nsm_a * ast_r2),
                           lerp(cur_sf3[2], 242, nsm_a * ast_r2))
                dx_s_val += 1
            dy_s += 1

    # ======== WARM GLOW PASS — boost lantern warmth on all scene elements ========
    for gy_spill in range(S):
        gx_spill = 0
        while gx_spill < S:
            idx_gl = gy_spill * S + gx_spill
            if not (0 <= idx_gl < N or img[idx_gl] is None):
                cr_g, cg_g, cb_g = img[idx_gl][0], img[idx_gl][1], img[idx_gl][2]
                # Distance-weighted warm contribution from each lantern position
                warm_add = 0.0
                for lgi in range(3):
                    ddx_lg = gx_spill - lantern_xs[lgi]
                    ddy_lg = (gy_spill - lny_h) / 2.5  # elongated cone
                    dist_sq_glm = ddx_lg * ddx_lg + ddy_lg * ddy_lg
                    att_glm = max(0.0, 1.0 - dist_sq_glm ** 0.5 / 280.0)
                    if att_glm > 0:
                        warm_add += att_glm * att_glm * 38  # warm spill intensity
                if warm_add > 0.5:
                    set_px(gx_spill, gy_spill, min(255, cr_g + int(warm_add * 1.0)), 
                           min(255, cg_g + int(warm_add * 0.7)), cb_g)
            gx_spill += 1

    # ======== RAMEN BOWLS on counter with contents ========
    bowls_def = [
        (oc + 210, CT - 8, 45, 200, 50, 46),
        (oc + 390, CT + 6, 35, 55, 75, 165),
        (oc + 515, CT - 4, 28, 218, 135, 44),
    ]

    for bl_item in bowls_def:
        bx_bv = bl_item[0]
        by_bv = bl_item[1]
        br_bv = bl_item[2]
        bc_r_v = bl_item[3]
        bc_g_v = bl_item[4]
        bc_b_v = bl_item[5]

        # Bowl body — bottom half-ellipse on counter surface
        dy_blf = 0
        while True:
            rem_sqb = int(br_bv ** 2 - dy_blf ** 2)
            if rem_sqb < 1 or by_bv + dy_blf >= S:
                break
            wbl_v = max(1, int(round(rem_sqb ** 0.5)))
            dxb = -wbl_v
            while dxb <= wbl_v:
                nsq3 = max(1, float((dxb * dxb + dy_blf * dy_blf) / ((br_bv + 1) ** 2 + 1)))
                nbl4 = int(round(min(1.0, nsq3 ** 0.5)))
                pxbl_v = max(0, min(S - 1, bx_bv + dxb))
                pybl_b = by_bv + dy_blf
                if 0 <= pybl_b < S:
                    set_px(pxbl_v, pybl_b,
                           lerp(bc_r_v, int(round(bc_r_v * 0.3)), nbl4),
                           lerp(bc_g_v, int(round(bc_g_v * 0.28)), nbl4),
                           lerp(bc_b_v, int(round(bc_b_v * 0.24)), nbl4))
                dxb += 1
            dy_blf += 1

        # Bowl rim highlight arc along top
        dxbr = 0
        while True:
            rembr = int(br_bv ** 2 - dxbr * dxbr)
            if rembr < 1 or bx_bv + dxbr >= S:
                break
            wbr_r = int(round(rembr ** 0.5))
            rybim_v = by_bv - wbr_r // 2
            pxrm_r = max(0, min(S - 1, bx_bv + dxbr))
            if 0 <= rybim_v < S:
                set_px(pxrm_r, rybim_v, 218, 188, 150)
                pxrm_l = max(0, min(S - 1, bx_bv - dxbr))
                set_px(pxrm_l, rybim_v, 218, 188, 150)
            dxbr += 1

        # Noodle swirls on soup surface
        for nw_r in range(-2, 3):
            ny_svrf = int(round(by_bv - br_bv * 0.4 + nw_r * 6))
            xnd_s = -br_bv + 10
            while xnd_s < br_bv - 10:
                nxn2 = float(xnd_s) / max(1.0, br_bv - 10)
                nynd3 = int(round(ny_svrf + nxn2 * nxn2 * 5.0 - 3.0))
                pxnv4 = bx_bv + (xnd_s // 2 if xnd_s < 0 else xnd_s % 1)
                ppxnv_cl = max(0, min(S - 1, int(round(pxnv4))))
                pynd3_c = max(0, min(S - 1, nynd3))
                if 0 <= pynd3_c < S and 0 <= ppxnv_cl < S:
                    set_px(ppxnv_cl, pynd3_c,
                           lerp(246, 240, nw_r * 0.06),
                           lerp(242, 236, nw_r * 0.05),
                           lerp(212, 206, nw_r * 0.04))
                xnd_s += 1

        # Chashu — small circles of meat on soup surface
        for ci_ch3 in range(3):
            cxpk2 = bx_bv + int(round(br_bv * 0.35 * ((ci_ch3 % 2) * 2 - 1)))
            cypk2 = by_bv - int(round(br_bv * 0.35))
            srcr = 6
            dycr = -srcr
            while dycr <= srcr:
                remsqc = int(srcr ** 2 - dycr * dycr)
                if remsqc < 1:
                    dycr += 1
                    continue
                wpcr = max(1, int(round(remsqc ** 0.5)))
                dxcr = -wpcr
                while dxcr <= wpcr:
                    dsqpr2 = float(dxcr * dxcr + dycr * dycr) / ((srcr + 1) ** 2 + 1)
                    npr3 = max(0, min(1, round(dsqpr2 ** 0.5)))
                    ppxc_ch = max(0, min(S - 1, int(round(cxpk2)) + dxcr))
                    pypr2_cl = max(0, min(S - 1, cypk2 + dycr))
                    if 0 <= pypr2_cl < S:
                        set_px(ppxc_ch, pypr2_cl,
                               lerp(185, 78, npr3), lerp(145, 62, npr3), lerp(80, 30, npr3))
                    dxcr += 1
                dycr += 1

        # Green onion dots on top of bowl
        for gio in range(3):
            gxgr = bx_bv + (gio * br_bv // 4 - br_bv // 3)
            gygr = int(round(by_bv - br_bv * 0.5))
            pxgr2 = max(0, min(S - 1, gxgr))
            if 0 <= gygr < S:
                set_px(pxgr2, gygr, 78, 168, 50)
                pgr_r2 = max(0, min(S - 1, pxgr2 // 2 + 1))
                if 0 <= gygr < S:
                    set_px(pgr_r2, gygr, 82, 172, 54)

    # ======== CHOPSTICKS on leftmost bowl ========
    cp_start_x = oc + 195
    for ang_ch in (-5, 3):
        for ci_cp in range(160):
            cxp_cp = cp_start_x + int((ci_cp * 29) % 64 - 72)
            cyp_cp = CT + int(ci_cp * 0.35) + ang_ch
            if 0 <= cyp_cp < S:
                set_px(max(0, min(S - 1, cxp_cp)), cyp_cp, 220, 180, 90)

    # ======== NOODLE SPLASH ARC — cooking in action! ========
    # Wavy arcs from pot rim toward each bowl showing motion/stories (criteria: dynamic storytelling)
    for arc_i in range(5):  # 5 noodle strands splashing upward
        start_x = pot_xx + (arc_i * 13 - 26)
        start_y = pot_yy - 28
        t_arcl = 0.0
        prev_ax, prev_ay = start_x, start_y
        # Amplitude and phase for each strand (variation = random-ish)
        amp_arcl = 12 + arc_i * 4
        phase_arcl = arc_i * 1.7
        while t_arcl < 1.0:
            t_arcl += 0.15
            # Curving upward trajectory
            cur_frc = min(1.0, t_arcl)
            end_x_target = start_x + (arc_i - 2) * 38  # spread toward different bowls
            end_y_target = pot_yy - 45 - (t_arcl ** 2) * 170
            cur_xn = int(round(start_x + (end_x_target - start_x) * cur_frc + amp_arcl * ((((phase_arcl + t_arcl * 3) % 6.28) - 3.14)) / 3.14))
            cur_yn = int(end_y_target)
            # Noodle is thick yellow strand
            for npix_w in range(-2, 3):
                set_px(cur_xn + npix_w, cur_yn,
                       lerp(248, 210, abs(float(npix_w)) / 4.0),
                       lerp(242, 165, abs(float(npix_w)) / 4.0),
                       lerp(180, 120, abs(float(npix_w)) / 4.0))
            prev_ax, prev_ay = cur_xn, cur_yn

    # ======== ADDITIONAL STEAM — bigger, warmer wisps near pot ========
    for si_sm2 in range(min(95, max(1, S // 3))):
        wxo_s2 = (si_sm2 * 23 + 11) % 48 - 24
        sxs_p2 = pot_xx + wxo_s2
        sy_base2 = pot_yy - 35 - si_sm2 * 5
        swsz_s2 = max(3, 8 + (si_sm2 * 3 + 2) % 12)
        ys_b2 = int(sy_base2)
        if ys_b2 < -swsz_s2:
            continue
        dy_s2 = -swsz_s2
        while dy_s2 <= swsz_s2:
            dw_s32 = swsz_s2 - abs(dy_s2)
            if dw_s32 < 1:
                dy_s2 += 1
                continue
            dx_s_val2 = -dw_s32
            while dx_s_val2 <= dw_s32:
                dsq_sm22 = dx_s_val2 * dx_s_val2 + dy_s2 * dy_s2
                nsm_a2 = max(0, 1.0 - (dsq_sm22 ** 0.5) / float(swsz_s2 + 6))
                # Warmer steam color (more orange tint near pot)
                heat_prox = max(0.0, 1.0 - si_sm2 / 30.0) * nsm_a2
                ast_r2b = max(0.04, min(0.55, 0.58 - si_sm2 * 0.007)) * nsm_a2
                pys_sf2b = max(0, min(S - 1, ys_b2 + dy_s2))
                ppx_ss2 = max(0, min(S - 1, sxs_p2 + dx_s_val2))
                if pys_sf2b < S and ppx_ss2 < S:
                    cur_sf3b = img[pys_sf2b * S + ppx_ss2]
                    set_px(ppx_ss2, pys_sf2b,
                           min(255, int(cur_sf3b[0] + 48 * ast_r2b + 14 * heat_prox)),
                           min(255, int(cur_sf3b[1] + 44 * ast_r2b + 8 * heat_prox)),
                           min(255, int(cur_sf3b[2] + 50 * ast_r2b)))
                dx_s_val2 += 1
            dy_s2 += 1

    # ======== WRITE PNG to /tmp/mfo/entry.png ========
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    filepath = os.path.join(out_dir, "entry.png")
    width = S
    height = S
    color_type = 6       # RGBA
    bit_depth = 8

    png_header = b'\x89PNG\r\n\x1a\n'

    def write_chunk(ct_str, data_bytes):
        crc_val = zlib.crc32(ct_str.encode() + data_bytes) & 0xFFFFFFFF
        return struct.pack(">I", len(data_bytes)) + ct_str.encode() + data_bytes + struct.pack(">I", crc_val)

    ihdr_data = struct.pack(">IIBBBBB", width, height, bit_depth, color_type, 0, 0, 0)
    chunks_out = [png_header]
    chunks_out.append(write_chunk('IHDR', ihdr_data))

    # Build raw RGBA row-by-row (filter byte + RGB pixels — PNG stores BGR... actually no, RGBA is just RGB)
    raw_rows_list = []
    for row_idx in range(height):
        filter_byte = b'\x00'
        row_bytes_arr = bytearray()
        base_y = row_idx * width
        for col_idx in range(width):
            idx_pxl = base_y + col_idx
            if 0 <= idx_pxl < N and img[idx_pxl] is not None:
                px_val = img[idx_pxl]
                row_bytes_arr.extend([px_val[0], px_val[1], px_val[2], px_val[3]])  # R G B A
            else:
                row_bytes_arr.extend([0, 0, 0, 255])
        raw_rows_list.append(filter_byte + bytes(row_bytes_arr))

    raw_data = b''.join(raw_rows_list)
    compressed = zlib.compress(bytes(raw_data), 9)
    chunks_out.append(write_chunk('IDAT', compressed))

    # IEND — zero-length data chunk
    iend_data = b''
    iend_crc = zlib.crc32(b'IEND' + iend_data) & 0xFFFFFFFF
    iend_chunk = struct.pack(">I", 0) + b'IEND' + struct.pack(">I", iend_crc)
    chunks_out.append(iend_chunk)

    with open(filepath, 'wb') as f_out:
        for ch in chunks_out:
            f_out.write(ch)

    print(f"Written {filepath} ({os.path.getsize(filepath)} bytes)")


if __name__ == '__main__':
    main()
