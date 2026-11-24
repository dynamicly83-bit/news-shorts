#!/usr/bin/env python3
"""테니스 분석용 3D 더미 애니메이션 -> mp4 (소리 없음)
외부 라이브러리 없이 PIL 로 그린다: 관절 키프레임(발·손 위치 + 골반) -> IK -> 원근 투영 -> 음영 캡슐.

사용: python3 dummy3d.py <동작이름> out.mp4 [--w 900 --h 1000] [--frames DIR]
episode.json 장면: {"kind": "dummy", "title": "...", "motion": "split_step", "say": "..."}
동작 목록: MOTIONS 키 (split_step, ready, forehand, serve)

좌표(선수 기준): x = 선수의 오른쪽, y = 위, z = 앞(네트 쪽). 단위 m.
"""
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 30
SS = 2  # 슈퍼샘플링
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"
BG = (22, 40, 63)
LIME = (215, 242, 74)
BODY = (226, 232, 241)
JOINT = (150, 164, 185)

# ---------- 벡터 ----------
def add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def mul(a, s): return (a[0] * s, a[1] * s, a[2] * s)
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1e-9
    return (a[0] / l, a[1] / l, a[2] / l)
def lerp(a, b, t):
    if isinstance(a, (int, float)):
        return a + (b - a) * t
    return tuple(x + (y - x) * t for x, y in zip(a, b))

# 신체 치수 (m)
L = dict(thigh=0.45, shin=0.44, uarm=0.30, farm=0.27, torso=0.50, neck=0.08, head=0.115,
         hipw=0.11, shw=0.19, foot=0.20, racket=0.685)


def ik(a, t, l1, l2, pole):
    d = sub(t, a)
    dist = max(1e-4, min(math.sqrt(dot(d, d)), l1 + l2 - 1e-4))
    dn = norm(d)
    t = add(a, mul(dn, dist))
    x = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(l1 * l1 - x * x, 0))
    p = sub(pole, mul(dn, dot(pole, dn)))
    p = norm(p) if dot(p, p) > 1e-8 else (0, 0, 1)
    return add(add(a, mul(dn, x)), mul(p, h)), t


def yaw_vecs(deg):
    r = math.radians(deg)
    fwd = (math.sin(r), 0, math.cos(r))
    right = (math.cos(r), 0, -math.sin(r))
    return fwd, right


def build(p):
    """키프레임 값 -> 관절 3D 좌표"""
    J = {}
    pel = p["pelvis"]
    fwd, right = yaw_vecs(p.get("yaw", 0))
    J["hipL"], J["hipR"] = add(pel, mul(right, -L["hipw"])), add(pel, mul(right, L["hipw"]))
    cf, cr = yaw_vecs(p.get("yaw", 0) + p.get("twist", 0))      # 몸통(어깨) 방향
    lean = math.radians(p.get("lean", 10))
    side = math.radians(p.get("tilt", 0))
    up = norm(add(add((0, math.cos(lean) * math.cos(side), 0), mul(cf, math.sin(lean))), mul(cr, math.sin(side))))
    chest = add(pel, mul(up, L["torso"]))
    J["pelvis"], J["chest"] = pel, chest
    J["shL"], J["shR"] = add(chest, mul(cr, -L["shw"])), add(chest, mul(cr, L["shw"]))
    J["neck"] = add(chest, mul(up, L["neck"] + 0.02))
    J["head"] = add(J["neck"], mul(up, L["head"] + 0.03))
    for s, sg in (("L", -1), ("R", 1)):
        ft = p["feet"][s]
        knee_pole = add(mul(fwd, 1.0), mul(right, 0.25 * sg))
        J["knee" + s], J["ank" + s] = ik(J["hip" + s], ft, L["thigh"], L["shin"], knee_pole)
        tdir = p.get("toe", {}).get(s, p.get("yaw", 0) + 12 * sg)
        tf, _ = yaw_vecs(tdir)
        J["toe" + s] = add(add(J["ank" + s], mul(tf, L["foot"])), (0, -0.05, 0))
        hl = p["hands"][s]   # 몸통 기준 좌표(x 오른쪽, y 높이, z 앞)
        hand = (pel[0] + cr[0] * hl[0] + cf[0] * hl[2], hl[1], pel[2] + cr[2] * hl[0] + cf[2] * hl[2])
        elbow_pole = add(add((0, -1, 0), mul(cr, 0.6 * sg)), mul(cf, -0.4))
        J["elb" + s], J["hand" + s] = ik(J["sh" + s], hand, L["uarm"], L["farm"], elbow_pole)
    def loc(v):
        return (cr[0] * v[0] + cf[0] * v[2], v[1], cr[2] * v[0] + cf[2] * v[2])
    J["rk_dir"] = norm(loc(p.get("racket", (0, 0.5, 1))))
    J["rk_n"] = norm(loc(p.get("face", (1, 0, 0))))
    J["ball"] = p.get("ball")
    return J


def smooth(t):
    return t * t * (3 - 2 * t)


def _cr(p0, p1, p2, p3, u):
    if isinstance(p1, (int, float)):
        return 0.5 * (2 * p1 + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (-p0 + 3 * p1 - 3 * p2 + p3) * u ** 3)
    return tuple(_cr(a, b, c, d, u) for a, b, c, d in zip(p0, p1, p2, p3))


def pose_at(keys, t):
    """키프레임 사이를 캣멀-롬 곡선으로 이어 멈칫거림 없이 움직인다."""
    if t <= keys[0]["t"]:
        return keys[0]
    for i in range(len(keys) - 1):
        a, b = keys[i], keys[i + 1]
        if a["t"] <= t <= b["t"]:
            k0, k3 = keys[max(0, i - 1)], keys[min(len(keys) - 1, i + 2)]
            u = (t - a["t"]) / max(1e-6, b["t"] - a["t"])
            out = {"t": t}
            for k in a:
                if k == "t" or k not in b:
                    continue
                va, vb = a[k], b[k]
                v0 = k0.get(k, va) if k0.get(k) is not None else va
                v3 = k3.get(k, vb) if k3.get(k) is not None else vb
                if isinstance(va, dict):
                    out[k] = {s: _cr((v0 or va)[s], va[s], vb[s], (v3 or vb)[s], u) for s in va}
                elif va is None or vb is None or isinstance(va, str):
                    out[k] = va if u < 0.5 else vb
                else:
                    out[k] = _cr(v0, va, vb, v3, u)
            for k in a:
                if k not in out and k != "t":
                    out[k] = a[k] if u < 0.5 else b.get(k, a[k])
            return out
    return keys[-1]


def label_at(motion, t):
    lab = None
    for k in motion["keys"]:
        if k["t"] <= t + 1e-6 and k.get("label"):
            lab = k["label"]
    return lab


# ---------- 카메라 ----------
class Cam:
    def __init__(self, w, h, yaw, pitch, dist, target, fov=32):
        r, p = math.radians(yaw), math.radians(pitch)
        # 카메라는 선수 정면(z+) 쪽에서 yaw 만큼 돌아간 곳
        self.pos = add(target, (dist * math.sin(r) * math.cos(p), dist * math.sin(p), dist * math.cos(r) * math.cos(p)))
        self.f = norm(sub(target, self.pos))
        self.r = norm(cross(self.f, (0, 1, 0)))
        self.u = cross(self.r, self.f)
        self.w, self.h = w, h
        self.foc = (h / 2) / math.tan(math.radians(fov / 2))

    def proj(self, p):
        d = sub(p, self.pos)
        x, y, z = dot(d, self.r), dot(d, self.u), dot(d, self.f)
        z = max(z, 0.05)
        return (self.w / 2 + self.foc * x / z, self.h / 2 - self.foc * y / z, z)

    def px(self, meters, z):
        return self.foc * meters / z


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def capsule(d, cam, a, b, width, col, depth_k):
    pa, pb = cam.proj(a), cam.proj(b)
    z = (pa[2] + pb[2]) / 2
    w = max(2, cam.px(width, z))
    base = shade(col, depth_k)
    rim = shade(col, depth_k * 0.62)
    hi = shade(col, min(1.18, depth_k * 1.12))
    for c, ww in ((rim, w + 5 * SS), (base, w)):
        d.line([pa[:2], pb[:2]], fill=c, width=int(ww))
        for q in (pa, pb):
            d.ellipse([q[0] - ww / 2, q[1] - ww / 2, q[0] + ww / 2, q[1] + ww / 2], fill=c)
    # 하이라이트 (왼쪽 위 빛)
    dx, dy = pb[0] - pa[0], pb[1] - pa[1]
    ln = math.hypot(dx, dy) or 1
    nx, ny = -dy / ln, dx / ln
    if nx + ny > 0:
        nx, ny = -nx, -ny
    o = w * 0.2
    d.line([(pa[0] + nx * o, pa[1] + ny * o), (pb[0] + nx * o, pb[1] + ny * o)], fill=hi, width=max(1, int(w * 0.28)))


def sphere(d, cam, c, r, col, depth_k):
    p = cam.proj(c)
    rr = cam.px(r, p[2])
    d.ellipse([p[0] - rr - 2.5 * SS, p[1] - rr - 2.5 * SS, p[0] + rr + 2.5 * SS, p[1] + rr + 2.5 * SS], fill=shade(col, depth_k * 0.62))
    d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=shade(col, depth_k))
    d.ellipse([p[0] - rr * 0.55, p[1] - rr * 0.6, p[0] + rr * 0.05, p[1] - rr * 0.0], fill=shade(col, min(1.2, depth_k * 1.14)))


def draw_frame(motion, t, w, h):
    W, H = w * SS, h * SS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    cv = motion["cam"]
    ct = smooth(min(1, t / max(1e-6, motion["dur"])))
    cam = Cam(W, H, lerp(cv["yaw"][0], cv["yaw"][1], ct), cv.get("pitch", 12), cv.get("dist", 4.3), cv.get("target", (0, 0.85, 0)), cv.get("fov", 32))
    P = pose_at(motion["keys"], t)
    J = build(P)
    # 선수 좌표 -> 월드 좌표: 그대로 (카메라가 정면 쪽)
    # 바닥: 코트 선
    for z in (-1.5, -0.75, 0, 0.75, 1.5):
        pts = [cam.proj((x / 10, 0, z)) for x in range(-25, 26, 5)]
        d.line([p[:2] for p in pts], fill=(34, 56, 84), width=2 * SS)
    for x in (-2.5, -1.25, 0, 1.25, 2.5):
        pts = [cam.proj((x, 0, z / 10)) for z in range(-15, 16, 5)]
        d.line([p[:2] for p in pts], fill=(34, 56, 84), width=2 * SS)
    bl = [cam.proj((x / 10, 0, -0.6)) for x in range(-25, 26, 5)]
    d.line([p[:2] for p in bl], fill=(200, 210, 225), width=4 * SS)
    # 그림자
    sh = Image.new("L", (W, H), 0)
    sd = ImageDraw.Draw(sh)
    for c in ("ankL", "ankR", "pelvis"):
        g = J[c]
        r = 0.16 if c != "pelvis" else 0.28
        pts = [cam.proj((g[0] + r * math.cos(a), 0.0, g[2] + r * 0.6 * math.sin(a)))[:2] for a in [i * math.pi / 12 for i in range(24)]]
        sd.polygon(pts, fill=int(110 * max(0.3, 1 - g[1] * (1.5 if c != "pelvis" else 0.5))))
    sh = sh.filter(ImageFilter.GaussianBlur(10 * SS))
    img.paste((10, 20, 34), mask=sh)
    d = ImageDraw.Draw(img)

    # 그릴 부품 (깊이순)
    parts = []
    def dep(*names):
        return sum(cam.proj(J[n])[2] for n in names) / len(names)
    zc = cam.proj(J["pelvis"])[2]
    def k_of(z):
        return max(0.72, min(1.0, 1 - (z - zc) * 0.35))
    for s in "LR":
        parts.append((dep("hip" + s, "knee" + s), "cap", ("hip" + s, "knee" + s, 0.15)))
        parts.append((dep("knee" + s, "ank" + s), "cap", ("knee" + s, "ank" + s, 0.115)))
        parts.append((dep("ank" + s, "toe" + s), "cap", ("ank" + s, "toe" + s, 0.09)))
        parts.append((dep("sh" + s, "elb" + s), "cap", ("sh" + s, "elb" + s, 0.10)))
        parts.append((dep("elb" + s, "hand" + s), "cap", ("elb" + s, "hand" + s, 0.085)))
        parts.append((dep("knee" + s), "sph", ("knee" + s, 0.065, JOINT)))
        parts.append((dep("elb" + s), "sph", ("elb" + s, 0.05, JOINT)))
        parts.append((dep("hand" + s), "sph", ("hand" + s, 0.05, BODY)))
    parts.append((dep("pelvis", "chest") + 0.001, "torso", None))
    parts.append((dep("head"), "sph", ("head", L["head"], BODY)))
    parts.append((dep("neck"), "cap", ("chest", "neck", 0.08)))
    hand = J["handR"]
    rd, rn = J["rk_dir"], J["rk_n"]
    rs = norm(cross(rn, rd))
    hc = add(hand, mul(rd, 0.50))
    parts.append((cam.proj(hc)[2], "racket", (hand, rd, rs, hc)))
    parts.sort(key=lambda x: -x[0])
    for z, kind, a in parts:
        kz = k_of(z)
        if kind == "cap":
            capsule(d, cam, J[a[0]], J[a[1]], a[2], BODY, kz)
        elif kind == "sph":
            sphere(d, cam, J[a[0]], a[1], a[2], kz)
        elif kind == "torso":
            quad = [cam.proj(J[n])[:2] for n in ("hipL", "hipR", "shR", "shL")]
            capsule(d, cam, J["pelvis"], J["chest"], 0.30, BODY, kz)
            d.polygon(quad, fill=shade(BODY, kz * 0.92), outline=shade(BODY, kz * 0.62))
            capsule(d, cam, J["shL"], J["shR"], 0.12, BODY, kz)
            capsule(d, cam, J["hipL"], J["hipR"], 0.17, BODY, kz * 0.95)
            # 가슴 중심선
            d.line([cam.proj(J["pelvis"])[:2], cam.proj(J["chest"])[:2]], fill=shade(BODY, kz * 0.75), width=2 * SS)
        elif kind == "racket":
            hand, rd, rs, hc = a
            grip_end = add(hand, mul(rd, -0.12))
            throat = add(hand, mul(rd, 0.30))
            capsule(d, cam, grip_end, throat, 0.035, (60, 70, 85), 1)
            ring = [cam.proj(add(hc, add(mul(rd, 0.17 * math.cos(q)), mul(rs, 0.13 * math.sin(q)))))[:2]
                    for q in [i * math.pi / 18 for i in range(36)]]
            d.polygon(ring, fill=(40, 58, 78))
            for i in range(-3, 4):
                a1 = add(hc, mul(rs, 0.035 * i))
                e = 0.17 * math.sqrt(max(0, 1 - (0.035 * i / 0.13) ** 2))
                d.line([cam.proj(add(a1, mul(rd, -e)))[:2], cam.proj(add(a1, mul(rd, e)))[:2]], fill=(90, 110, 80), width=SS)
            d.line(ring + [ring[0]], fill=LIME, width=5 * SS)
    if J.get("ball"):
        sphere(d, cam, tuple(J["ball"]), 0.035, LIME, 1)

    annotate(img, d, J, cam, motion, t)
    return img.resize((w, h), Image.LANCZOS)


def annotate(img, d, J, cam, motion, t, SS=SS):
    W, H = img.size
    f_big = ImageFont.truetype(FONT, 44 * SS, index=1)
    f_mid = ImageFont.truetype(FONT, 36 * SS, index=1)
    for an in motion.get("annot", []):
        if not (an.get("from", 0) <= t <= an.get("to", 1e9)):
            continue
        if an["type"] == "angle":
            j = an["joint"]
            a_, b_, c_ = {"knee": ("hip", "knee", "ank"), "elbow": ("sh", "elb", "hand")}[j[:-1] if j[-1] in "LR" else j]
            s = j[-1]
            A, B, C = J[a_ + s], J[b_ + s], J[c_ + s]
            v1, v2 = norm(sub(A, B)), norm(sub(C, B))
            ang = math.degrees(math.acos(max(-1, min(1, dot(v1, v2)))))
            pb = cam.proj(B)
            p1, p2 = cam.proj(add(B, mul(v1, 0.18))), cam.proj(add(B, mul(v2, 0.18)))
            a1 = math.degrees(math.atan2(p1[1] - pb[1], p1[0] - pb[0]))
            a2 = math.degrees(math.atan2(p2[1] - pb[1], p2[0] - pb[0]))
            if (a2 - a1) % 360 > 180:
                a1, a2 = a2, a1
            rr = math.hypot(p1[0] - pb[0], p1[1] - pb[1])
            d.arc([pb[0] - rr, pb[1] - rr, pb[0] + rr, pb[1] + rr], a1, a2, fill=LIME, width=6 * SS)
            txt = an.get("text") or (f"{an.get('label', '')} {ang:.0f}°" if an.get("show_value") else an.get("label", ""))
            tw = d.textlength(txt, font=f_mid)
            tx, ty = pb[0] + rr + 20 * SS, pb[1] - 30 * SS
            if tx + tw > W - 20 * SS:
                tx = pb[0] - rr - 20 * SS - tw - 28 * SS
            d.rounded_rectangle([tx, ty, tx + tw + 28 * SS, ty + 60 * SS], 14 * SS, fill=(14, 26, 43))
            d.text((tx + 14 * SS, ty + 6 * SS), txt, font=f_mid, fill=LIME)
        elif an["type"] == "cue":
            txt = an["text"]
            tw = d.textlength(txt, font=f_mid)
            x, y = W - tw - 70 * SS, 40 * SS
            d.rounded_rectangle([x, y, x + tw + 40 * SS, y + 70 * SS], 35 * SS, fill=(255, 107, 91))
            d.text((x + 20 * SS, y + 10 * SS), txt, font=f_mid, fill=(255, 255, 255))
        elif an["type"] == "sep":   # 골반선과 어깨선
            for (a_, b_), col, nm in ((("hipL", "hipR"), (255, 160, 90), "골반"), (("shL", "shR"), LIME, "어깨")):
                A, B = J[a_], J[b_]
                c = mul(add(A, B), 0.5)
                v = norm(sub(B, A))
                p1, p2 = cam.proj(add(c, mul(v, -0.42))), cam.proj(add(c, mul(v, 0.42)))
                d.line([p1[:2], p2[:2]], fill=col, width=7 * SS)
                d.ellipse([p2[0] - 9 * SS, p2[1] - 9 * SS, p2[0] + 9 * SS, p2[1] + 9 * SS], fill=col)
                d.text((p2[0] + 16 * SS, p2[1] - 26 * SS), nm, font=f_mid, fill=col)
            if an.get("text"):
                tw = d.textlength(an["text"], font=f_mid)
                d.rounded_rectangle([W - tw - 90 * SS, 130 * SS, W - 50 * SS, 195 * SS], 16 * SS, fill=(14, 26, 43))
                d.text((W - tw - 70 * SS, 136 * SS), an["text"], font=f_mid, fill=LIME)
        elif an["type"] == "height":
            j = J[an["joint"]]
            base = (j[0], an.get("base", 0.0), j[2])
            pa, pb = cam.proj(base), cam.proj(j)
            d.line([pa[:2], pb[:2]], fill=LIME, width=4 * SS)
    lab = label_at(motion, t)
    if lab:
        tw = d.textlength(lab, font=f_big)
        d.rounded_rectangle([40 * SS, H - 130 * SS, 40 * SS + tw + 48 * SS, H - 40 * SS], 22 * SS, fill=(14, 26, 43))
        d.text((64 * SS, H - 124 * SS), lab, font=f_big, fill=(255, 255, 255))
    if motion.get("slow"):
        d.text((40 * SS, 40 * SS), motion["slow"], font=f_mid, fill=(150, 165, 185))


# ---------- 부드러운 3D (WebGL 레이마칭) ----------
def gl_data(J, cam):
    def mid(a, b, k=0.5):
        return lerp(J[a], J[b], k)
    cones = []
    for s in "LR":
        cones += [(J["hip" + s], J["knee" + s], 0.085, 0.058), (J["knee" + s], J["ank" + s], 0.055, 0.038),
                  (J["ank" + s], J["toe" + s], 0.042, 0.03), (J["sh" + s], J["elb" + s], 0.05, 0.038),
                  (J["elb" + s], J["hand" + s], 0.038, 0.03)]
        fa = norm(sub(J["hand" + s], J["elb" + s]))
        cones.append((J["hand" + s], add(J["hand" + s], mul(fa, 0.06)), 0.036, 0.03))
    up = norm(sub(J["chest"], J["pelvis"]))
    cones += [(J["hipL"], J["hipR"], 0.1, 0.1),
              (J["pelvis"], mid("pelvis", "chest", 0.55), 0.125, 0.115),
              (mid("pelvis", "chest", 0.5), sub(J["chest"], mul(up, 0.04)), 0.12, 0.14),
              (J["shL"], J["shR"], 0.07, 0.07),
              (J["chest"], J["neck"], 0.05, 0.045),
              (sub(J["head"], mul(up, 0.03)), add(J["head"], mul(up, 0.035)), 0.093, 0.098)]
    rd, rn = J["rk_dir"], J["rk_n"]
    rs = norm(cross(rn, rd))
    hand = J["handR"]
    head = add(hand, mul(rd, 0.50))
    racket = {"grip": add(hand, mul(rd, -0.12)), "throat": add(hand, mul(rd, 0.30)), "head": head, "rd": rd, "rs": rs, "on": True}
    pts = [c[0] for c in cones] + [c[1] for c in cones] + [head, racket["grip"]]
    if J.get("ball"):
        pts.append(tuple(J["ball"]))
    bmin = [min(p[i] for p in pts) - 0.25 for i in range(3)]
    bmax = [max(p[i] for p in pts) + 0.25 for i in range(3)]
    bmin[1] = max(bmin[1], -0.01)
    return {"cones": [[list(a), list(b), ra, rb] for a, b, ra, rb in cones], "racket": {k: (list(v) if isinstance(v, tuple) else v) for k, v in racket.items()},
            "ball": list(J["ball"]) if J.get("ball") else None, "bmin": bmin, "bmax": bmax,
            "cam": {"pos": list(cam.pos), "f": list(cam.f), "r": list(cam.r), "u": list(cam.u), "foc": cam.foc}}


class GLRenderer:
    """WebGL 은 GL_SCALE 배율로 그리고(속도), 키운 뒤 주석은 원래 크기로 그린다."""
    GL_SCALE = 0.8

    def __init__(self, w, h):
        from playwright.sync_api import sync_playwright
        self.w, self.h = w, h
        self.gw, self.gh = int(w * self.GL_SCALE) // 2 * 2, int(h * self.GL_SCALE) // 2 * 2
        self._p = sync_playwright().start()
        exe = "/usr/bin/google-chrome" if Path("/usr/bin/google-chrome").exists() else None
        self.b = self._p.chromium.launch(executable_path=exe, args=["--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        self.page = self.b.new_page(viewport={"width": self.gw, "height": self.gh})
        self.page.goto((Path(__file__).resolve().parent / "dummy_gl.html").as_uri())
        self.page.evaluate(f"init({self.gw},{self.gh})")

    def frame(self, motion, t):
        import io
        cv = motion["cam"]
        ct = smooth(min(1, t / max(1e-6, motion["dur"])))
        args = (lerp(cv["yaw"][0], cv["yaw"][1], ct), cv.get("pitch", 12), cv.get("dist", 4.3), cv.get("target", (0, 0.85, 0)), cv.get("fov", 32))
        cam = Cam(self.w, self.h, *args)
        J = build(pose_at(motion["keys"], t))
        self.page.evaluate("f => setFrame(f)", gl_data(J, Cam(self.gw, self.gh, *args)))
        img = Image.open(io.BytesIO(self.page.locator("#c").screenshot(type="jpeg", quality=95))).convert("RGB")
        img = img.resize((self.w, self.h), Image.LANCZOS)
        annotate(img, ImageDraw.Draw(img), J, cam, motion, t, SS=1)
        return img

    def close(self):
        self.b.close()
        self._p.stop()


# ---------- 동작 라이브러리 ----------
def _ready(t, label=None, pel_y=0.93, fw=0.29, lean=14, yaw=0, twist=0, **kw):
    k = {"t": t, "pelvis": (0, pel_y, 0), "yaw": yaw, "twist": twist, "lean": lean,
         "feet": {"L": (-fw, 0.08, 0.0), "R": (fw, 0.08, 0.0)},
         "hands": {"R": (0.20, 1.02, 0.34), "L": (0.02, 1.08, 0.42)},
         "racket": (-0.25, 0.55, 0.8), "face": (1, 0, 0)}
    if label:
        k["label"] = label
    k.update(kw)
    return k


MOTIONS = {
    # 스플릿 스텝: 레디 -> 상대 타구 직전 점프 -> 넓게 착지(로딩) -> 오른쪽 첫발
    "split_step": {
        "dur": 4.2,
        "cam": {"yaw": (28, 48), "pitch": 10, "dist": 4.6, "target": (0.1, 0.8, 0)},
        "keys": [
            _ready(0.0, "① 레디 포지션"),
            _ready(0.7, "① 레디 포지션", pel_y=0.91),
            _ready(1.05, "② 상대 타구 직전 점프", pel_y=1.08, lean=10,
                   feet={"L": (-0.29, 0.22, 0.0), "R": (0.29, 0.22, 0.0)}),
            _ready(1.45, "③ 넓게 착지 = 탄성 저장", pel_y=0.80, fw=0.42, lean=20),
            _ready(2.0, "③ 넓게 착지 = 탄성 저장", pel_y=0.80, fw=0.42, lean=20),
            {**_ready(2.6, "④ 바로 첫발", pel_y=0.86, lean=22, yaw=35, twist=20,
                      feet={"L": (-0.25, 0.08, 0.0), "R": (0.85, 0.08, 0.15)},
                      hands={"R": (0.32, 1.05, 0.12), "L": (0.0, 1.07, 0.40)},
                      racket=(0.1, 0.75, -0.35)), "pelvis": (0.32, 0.86, 0.05)},
            {**_ready(4.2, "④ 바로 첫발", pel_y=0.86, lean=22, yaw=35, twist=20,
                      feet={"L": (-0.25, 0.08, 0.0), "R": (0.85, 0.08, 0.15)},
                      hands={"R": (0.32, 1.05, 0.12), "L": (0.0, 1.07, 0.40)},
                      racket=(0.1, 0.75, -0.35)), "pelvis": (0.32, 0.86, 0.05)},
        ],
        "annot": [{"type": "cue", "text": "상대 타구!", "from": 1.0, "to": 1.6},
                  {"type": "angle", "joint": "kneeR", "label": "무릎 굽혀 탄성 저장", "from": 1.45, "to": 2.3}],
    },
    "ready": {
        "dur": 3.0, "cam": {"yaw": (0, 60), "pitch": 10, "dist": 4.4, "target": (0, 0.8, 0)},
        "keys": [_ready(0.0, "레디 포지션"), _ready(3.0, "레디 포지션", pel_y=0.92)],
        "annot": [{"type": "angle", "joint": "kneeR", "label": "무릎 살짝 굽힘"}],
    },
    # 오픈 스탠스 포핸드: 유닛 턴 -> 라켓 떨어뜨리기 -> 몸 앞 타점 -> 와이퍼 피니시
    "forehand": {
        "dur": 4.0,
        "cam": {"yaw": (100, 122), "pitch": 34, "dist": 4.8, "target": (0.1, 0.9, 0.1)},
        "keys": [
            _ready(0.0, "① 레디"),
            {**_ready(0.8, "② 유닛 턴: 어깨가 더 돈다", pel_y=0.86, lean=12, yaw=45, twist=45,
                      hands={"R": (0.42, 1.18, -0.18), "L": (-0.05, 1.12, 0.40)},
                      racket=(0.15, 0.75, -0.6), face=(0, 0, 1)),
             "feet": {"L": (-0.38, 0.08, 0.05), "R": (0.36, 0.08, -0.08)}, "ball": (0.9, 1.1, 4.5)},
            {**_ready(1.5, "③ 라켓 헤드 떨어뜨리기", pel_y=0.84, lean=12, yaw=35, twist=35,
                      hands={"R": (0.45, 0.88, -0.25), "L": (0.05, 1.05, 0.38)},
                      racket=(0.15, -0.6, -0.75), face=(0, 0, 1)),
             "feet": {"L": (-0.38, 0.08, 0.05), "R": (0.36, 0.08, -0.08)}, "ball": (0.85, 0.95, 2.0)},
            {**_ready(2.0, "④ 아래부터 풀며 몸 앞 타점", pel_y=0.88, lean=8, yaw=-5, twist=-5,
                      hands={"R": (0.42, 0.98, 0.55), "L": (-0.30, 1.05, 0.25)},
                      racket=(0.75, 0.15, 0.65), face=(-0.6, 0.1, 0.8)),
             "feet": {"L": (-0.38, 0.08, 0.05), "R": (0.36, 0.08, -0.08)}, "ball": (0.61, 1.11, 0.926)},
            {**_ready(2.7, "⑤ 와이퍼 피니시", pel_y=0.9, lean=6, yaw=-30, twist=-35,
                      hands={"R": (-0.28, 1.32, 0.30), "L": (-0.35, 1.05, 0.05)},
                      racket=(-0.25, -0.35, -0.9), face=(1, 0, 0)),
             "feet": {"L": (-0.38, 0.08, 0.05), "R": (0.30, 0.10, -0.02)}, "ball": (0.5, 1.4, 4.5)},
            {**_ready(4.0, "⑤ 와이퍼 피니시", pel_y=0.9, lean=6, yaw=-30, twist=-35,
                      hands={"R": (-0.28, 1.32, 0.30), "L": (-0.35, 1.05, 0.05)},
                      racket=(-0.25, -0.35, -0.9), face=(1, 0, 0)),
             "feet": {"L": (-0.38, 0.08, 0.05), "R": (0.30, 0.10, -0.02)}, "ball": None},
        ],
        "annot": [{"type": "sep", "from": 0.6, "to": 1.6}],
    },
}


def render(name, out, w=900, h=1000, frames_dir=None, speed=1.0, style="smooth"):
    m = MOTIONS[name]
    n = int(round(m["dur"] / speed * FPS))
    gl = None
    if style == "smooth":
        try:
            gl = GLRenderer(w, h)
        except Exception as e:   # WebGL 이 안 되면 예전 평면 스타일로
            print("WebGL 실패, 평면 더미로 대체:", e, file=sys.stderr)
    draw = (lambda mm, tt: gl.frame(mm, tt)) if gl else (lambda mm, tt: draw_frame(mm, tt, w, h))
    if frames_dir:
        os.makedirs(frames_dir, exist_ok=True)
        for k, t in enumerate([m["dur"] * f for f in (0.05, 0.27, 0.4, 0.5, 0.75)]):
            draw(m, t).save(f"{frames_dir}/{name}_{k}.png")
        if gl:
            gl.close()
        return
    tmp = str(out)[:-4] + ".tmp.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(draw(m, i / FPS * speed).tobytes())
    p.stdin.close()
    if gl:
        gl.close()
    if p.wait() != 0:
        raise RuntimeError("더미 렌더 실패")
    os.replace(tmp, out)
    return out


def render_cached(name, out, cache_dir, w=900, h=1000, speed=1.0):
    """같은 동작·같은 코드면 저장소 캐시(cache/dummy)의 영상을 다시 쓴다."""
    import hashlib
    import json
    import shutil
    here = Path(__file__).resolve().parent
    key = hashlib.sha1((json.dumps(MOTIONS[name], sort_keys=True, default=str) + (here / "dummy3d.py").read_text(encoding="utf-8")
                        + (here / "dummy_gl.html").read_text(encoding="utf-8") + f"{w}x{h}x{speed}").encode()).hexdigest()[:12]
    cache = Path(cache_dir) / f"{name}-{key}.mp4"
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True)
        render(name, cache, w, h, speed=speed)
    shutil.copy(cache, out)
    return out


if __name__ == "__main__":
    a = sys.argv
    fd = a[a.index("--frames") + 1] if "--frames" in a else None
    render(a[1], a[2] if len(a) > 2 and not a[2].startswith("--") else "dummy.mp4", frames_dir=fd)
