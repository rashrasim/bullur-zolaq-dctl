"""Three original 3D test scenes with exact depth, drawn on the GPU: a dance room with windows, a street at night and a
wood in the morning. They stand in for footage, so tests and documents need nobody's pictures."""
import ctypes as C

import numpy as np

import run as R

H = R.H
SRC = R.PRELUDE + r"""
#define DEV __device__ static inline
struct V { float x, y, z; };
DEV V V3(float a, float b, float c) { V r; r.x = a; r.y = b; r.z = c; return r; }
DEV V operator+(V a, V b) { return V3(a.x + b.x, a.y + b.y, a.z + b.z); }
DEV V operator-(V a, V b) { return V3(a.x - b.x, a.y - b.y, a.z - b.z); }
DEV V operator*(V a, float b) { return V3(a.x * b, a.y * b, a.z * b); }
DEV V operator*(V a, V b) { return V3(a.x * b.x, a.y * b.y, a.z * b.z); }
DEV float dot(V a, V b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
DEV float len(V a) { return sqrtf(dot(a, a)); }
DEV V nrm(V a) { return a * (1.f / sqrtf(dot(a, a) + 1e-20f)); }
DEV float h1(int a, int b) { unsigned h = (unsigned)a * 1597334677u ^ (unsigned)b * 3812015801u; h = h * 747796405u + 2891336453u;
  h = ((h >> ((h >> 28) + 4u)) ^ h) * 277803737u; return (float)(((h >> 22) ^ h) >> 8) / 16777216.f; }
DEV float mixf(float a, float b, float t) { return a + (b - a) * t; }
DEV float ss(float a, float b, float x) { float t = fminf(fmaxf((x - a) / (b - a), 0.f), 1.f); return t * t * (3.f - 2.f * t); }
DEV float vn(float x, float y) { int ix = (int)floorf(x), iy = (int)floorf(y); float fx = x - ix, fy = y - iy; fx = fx * fx * (3.f - 2.f * fx); fy = fy * fy * (3.f - 2.f * fy);
  return mixf(mixf(h1(ix, iy), h1(ix + 1, iy), fx), mixf(h1(ix, iy + 1), h1(ix + 1, iy + 1), fx), fy); }
DEV float fbm(float x, float y) { return .5f * vn(x, y) + .25f * vn(x * 2.1f, y * 2.1f) + .15f * vn(x * 4.3f, y * 4.3f) + .1f * vn(x * 9.1f, y * 9.1f); }
DEV float cap(V p, V a, V b, float r) { V pa = p - a, ba = b - a; float h = fminf(fmaxf(dot(pa, ba) / dot(ba, ba), 0.f), 1.f); return len(pa - ba * h) - r; }
DEV float smin(float a, float b, float k) { float h = fmaxf(k - fabsf(a - b), 0.f) / k; return fminf(a, b) - h * h * k * .25f; }
DEV float box(V p, V b) { V q = V3(fabsf(p.x) - b.x, fabsf(p.y) - b.y, fabsf(p.z) - b.z);
  return len(V3(fmaxf(q.x, 0.f), fmaxf(q.y, 0.f), fmaxf(q.z, 0.f))) + fminf(fmaxf(q.x, fmaxf(q.y, q.z)), 0.f); }
// a standing person, feet at the origin, 1.75 m
DEV float person(V p, float arm) {
  float d = len(V3(p.x, (p.y - 1.62f) * .82f, p.z * .95f)) - .105f;
  d = smin(d, cap(p, V3(0, 1.38f, 0), V3(0, 1.52f, 0), .05f), .05f);
  float t = cap(V3(p.x * .62f, p.y, p.z), V3(0, 1.0f, 0), V3(0, 1.34f, 0), .125f);
  d = smin(d, t, .06f);
  d = smin(d, cap(p, V3(.2f, 1.36f, 0), V3(.27f + arm * .25f, 1.08f + arm * .25f, 0), .047f), .05f);
  d = smin(d, cap(p, V3(.27f + arm * .25f, 1.08f + arm * .25f, 0), V3(.28f + arm * .15f, .84f + arm * .85f, .04f), .038f), .03f);
  d = smin(d, cap(p, V3(-.2f, 1.36f, 0), V3(-.27f, 1.08f, 0), .047f), .05f);
  d = smin(d, cap(p, V3(-.27f, 1.08f, 0), V3(-.25f, .84f, .05f), .038f), .03f);
  d = smin(d, cap(p, V3(.085f, .92f, 0), V3(.1f, .05f, 0), .075f), .06f);
  return smin(d, cap(p, V3(-.085f, .92f, 0), V3(-.12f, .05f, .05f), .075f), .06f); }
struct Hit { float d; int m; };
DEV void put(Hit& h, float d, int m) { if (d < h.d) { h.d = d; h.m = m; } }
DEV Hit world(V p, int k) {
  Hit h; h.d = 1e9f; h.m = 0;
  put(h, p.y, 1);
  if (k == 0) {
    put(h, 4.2f - p.y, 2); put(h, 14.f - p.z, 3); put(h, 5.f - p.x, 3);
    float wz = p.z - 3.f * roundf(p.z / 3.f);
    float wall = -(-4.6f - p.x), hole = box(V3(p.x + 4.6f, p.y - 2.1f, wz), V3(.6f, 1.45f, 1.05f));
    put(h, fmaxf(wall, -hole), 3);
    put(h, box(V3(p.x + 4.62f, p.y - 2.1f, wz), V3(.03f, 1.5f, .03f)), 4);
    put(h, box(V3(p.x + 4.62f, p.y - 2.3f, wz), V3(.03f, .03f, 1.1f)), 4);
    put(h, person(p - V3(.28f, 0, 1.75f), 0.f), 10);
    put(h, person(p - V3(-1.1f, 0, 4.6f), .9f), 11); put(h, person(p - V3(1.3f, 0, 5.6f), .2f), 12);
    put(h, person(p - V3(-.3f, 0, 7.6f), 1.f), 13); put(h, person(p - V3(2.2f, 0, 9.4f), .7f), 14); put(h, person(p - V3(-2.1f, 0, 10.4f), .4f), 15);
  } else if (k == 1) {
    for (int s = -1; s <= 1; s += 2) {
      float c = roundf((p.z - 4.f) / 9.f); if (c < 0) c = 0;
      float hh = 7.f + 9.f * h1((int)c, s + 5), w = 2.5f + 1.f * h1((int)c, s + 9);
      put(h, box(V3(p.x - s * (6.8f + w), p.y - hh * .5f, p.z - 4.f - c * 9.f), V3(w, hh * .5f, 4.1f)), 20);
      float l = roundf((p.z - 6.f) / 8.f); if (l < 0) l = 0; float lz = 6.f + l * 8.f;
      put(h, cap(p, V3(s * 4.2f, 0, lz), V3(s * 4.2f, 4.6f, lz), .05f), 4); put(h, cap(p, V3(s * 4.2f, 4.6f, lz), V3(s * 3.3f, 4.75f, lz), .035f), 4);
      put(h, box(V3(p.x - s * 3.2f, p.y - 4.7f, p.z - lz), V3(.28f, .05f, .12f)), 21);
      put(h, box(V3(p.x - s * 5.f, p.y - .06f, p.z), V3(1.4f, .06f, 200.f)), 22);
    }
    V q = p - V3(-1.9f, 0, 17.f); put(h, box(q - V3(0, .62f, 0), V3(.85f, .32f, 2.f)) - .08f, 23); put(h, box(q - V3(0, 1.12f, .2f), V3(.68f, .26f, 1.1f)) - .1f, 23);
    put(h, len(q - V3(.6f, .68f, -2.08f)) - .1f, 24); put(h, len(q - V3(-.6f, .68f, -2.08f)) - .1f, 24);
    put(h, person(p - V3(.42f, 0, 2.3f), 0.f), 10); put(h, person(p - V3(2.6f, .12f, 11.f), .1f), 12);
  } else {
    h.d = p.y - .35f * vn(p.x * .5f, p.z * .5f) * ss(1.5f, 6.f, p.z); h.m = 30;
    int cx = (int)floorf(p.x / 1.9f), cz = (int)floorf(p.z / 2.3f);
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) {
      int a = cx + i, b = cz + j; float X = (a + .2f + .6f * h1(a, b)) * 1.9f, Z = (b + .2f + .6f * h1(a, b + 99)) * 2.3f;
      if (Z < 4.2f || (fabsf(X) < 1.3f && Z < 13.f) || h1(a, b + 7) < .52f) continue;
      float r = .07f + .15f * h1(a, b + 31), lean = (h1(a, b + 3) - .5f) * .12f;
      put(h, (hypotf(p.x - X - lean * p.y, p.z - Z) - r * (1.f + .5f * expf(-p.y * 3.f)) - .015f * vn(p.y * 5.f + a * 9.f, atan2f(p.x - X, p.z - Z) * 3.f)) * .85f, 31); }
    put(h, person(p - V3(-.35f, 0, 2.2f), 0.f), 10); put(h, person(p - V3(.7f, .1f, 6.6f), .2f), 12);
  }
  return h; }
DEV float march(V o, V d, float tm, int k, int& m) { float t = .02f; m = 0;
  for (int i = 0; i < 220 && t < tm; i++) { Hit h = world(o + d * t, k); if (h.d < .0007f * t + .0003f) { m = h.m; return t; } t += h.d * .92f; } return tm; }
DEV V normal(V p, int k) { float e = .0015f; return nrm(V3(world(p + V3(e, 0, 0), k).d - world(p - V3(e, 0, 0), k).d, world(p + V3(0, e, 0), k).d - world(p - V3(0, e, 0), k).d, world(p + V3(0, 0, e), k).d - world(p - V3(0, 0, e), k).d)); }
DEV float vis(V p, V d, float tm, int k) { int m; float t = .03f, r = 1.f; for (int i = 0; i < 40 && t < tm; i++) { float h = world(p + d * t, k).d; if (h < .001f) return 0.f; r = fminf(r, 14.f * h / t); t += fmaxf(h, .02f); } return r; }
DEV V sky(V d, int k) {
  if (k == 1) return V3(.008f, .011f, .02f) + V3(.03f, .02f, .015f) * expf(-fmaxf(d.y, 0.f) * 9.f);
  float s = fmaxf(dot(d, nrm(V3(.12f, .30f, 1.f))), 0.f), leaf = ss(.40f, .62f, fbm(d.x * 9.f + 3.f, d.y * 9.f) + .35f * ss(.05f, .6f, d.y) - .16f * powf(s, 30.f));
  V c = V3(1.0f, .95f, .72f) * (1.1f + 3.f * powf(s, 24.f)); V g = V3(.10f, .17f, .05f) * (.5f + .8f * fbm(d.x * 30.f, d.y * 30.f)); return c * (1.f - leaf) + g * leaf; }
DEV V shade(V o, V d, int k, float& zo) {
  int m; const float tm = k == 0 ? 30.f : 70.f; float t = march(o, d, tm, k, m); zo = t * d.z; if (m == 0) { zo = tm; return sky(d, k); }
  V p = o + d * t, n = normal(p, k); V a = V3(.5f, .5f, .5f), c = V3(0, 0, 0); float ao = fmaxf(fminf(1.f, .35f + 2.f * world(p + n * .25f, k).d), 0.f);
  if (m >= 10 && m <= 15) { V sk = V3(.55f, .34f, .25f); const float P[6][3] = {{.05f,.05f,.06f},{.35f,.08f,.06f},{.12f,.18f,.3f},{.5f,.45f,.36f},{.08f,.2f,.14f},{.3f,.22f,.08f}};
    float Y = p.y; a = Y > 1.47f ? (Y > 1.66f || p.z > (k == 0 ? 1.8f : 2.34f) && m == 10 ? V3(.05f, .035f, .025f) : sk) : (Y > .9f ? V3(P[m - 10][0], P[m - 10][1], P[m - 10][2]) : V3(.04f, .05f, .09f)); a = a * (.85f + .3f * vn(p.x * 40.f, p.y * 40.f)); }
  if (k == 0) {
    if (m == 1) { a = V3(.36f, .22f, .12f) * (.65f + .5f * vn(p.x * 6.f, p.z * .7f)) * (fabsf(p.x * 5.f - roundf(p.x * 5.f)) < .02f ? .5f : 1.f); }
    if (m == 2) a = V3(.45f, .44f, .42f); if (m == 3) a = V3(.52f, .47f, .40f) * (.9f + .2f * fbm(p.y * 3.f, p.z * 3.f)); if (m == 4) a = V3(.08f, .08f, .08f);
    if (p.x < -5.1f) return V3(3.5f, 3.6f, 3.2f);
    c = a * V3(.035f, .037f, .04f) * ao;
    for (int i = 0; i < 5; i++) { V L = V3(-4.7f, 2.2f, i * 3.f + .01f) - p; float r = len(L); L = L * (1.f / r); float f = fmaxf(dot(n, L), 0.f) * fmaxf(L.x * -1.f, 0.f); if (f > 0.f) c = c + a * V3(1.f, 1.02f, .92f) * (2.4f * f / (.6f + r * r) * vis(p + n * .02f, L, r - .3f, k)); }
    if (m == 10) { V r = d - n * (2.f * dot(d, n)); c = c + V3(.25f, .25f, .22f) * powf(fmaxf(dot(r, nrm(V3(-1.f, .3f, .1f))), 0.f), 12.f); }
  } else if (k == 1) {
    if (m == 21) return V3(9.f, 6.6f, 3.6f); if (m == 24) return V3(8.f, 7.6f, 6.6f);
    V r = d - n * (2.f * dot(d, n)); float wet = 0.f;
    if (m == 1) { a = V3(.06f, .06f, .065f) * (.6f + .8f * fbm(p.x * 4.f, p.z * 4.f)); wet = ss(.35f, .6f, fbm(p.x * .9f, p.z * .5f)); }
    if (m == 20) { float wy = p.y / 1.5f, wx = (fabsf(n.x) > .5f ? p.z : p.x) / 1.3f; int iy = (int)floorf(wy), ix = (int)floorf(wx); float fy = wy - iy, fx = wx - ix; a = V3(.10f, .085f, .075f);
      if (fy > .28f && fy < .8f && fx > .25f && fx < .75f && p.y > 1.5f) { float q = h1(ix * 7 + (int)(p.x > 0) * 1000, iy * 13); if (q > .80f) return V3(1.5f, .95f, .45f) * (.25f + q * .5f); a = V3(.02f, .022f, .03f); } }
    if (m == 22) a = V3(.11f, .11f, .11f); if (m == 23) a = V3(.12f, .02f, .02f); if (m == 4) a = V3(.03f, .03f, .03f);
    c = a * V3(.012f, .014f, .022f) * ao;
    for (int s = -1; s <= 1; s += 2) for (int i = 0; i < 6; i++) { V L = V3(s * 3.2f, 4.6f, 6.f + 8.f * i) - p; float q = len(L); L = L * (1.f / q); float f = fmaxf(dot(n, L), 0.f) * (.25f + .75f * fmaxf(L.y, 0.f));
      float v = q < 14.f ? vis(p + n * .02f, L, q - .3f, k) : .6f; c = c + a * V3(1.f, .73f, .40f) * (9.f * f * v / (.5f + q * q));
      if (wet > 0.f) { float e = fmaxf(dot(nrm(r + V3((vn(p.x * 30.f, p.z * 14.f) - .5f) * .12f, 0, 0)), L), 0.f); c = c + V3(1.f, .73f, .40f) * (wet * 1.3f * powf(e, 260.f)); }
      if (m >= 10 && m <= 15) { float e = powf(fmaxf(1.f - fabsf(dot(n, d)), 0.f), 3.f) * fmaxf(-L.z * -1.f, 0.f); c = c + V3(1.f, .73f, .4f) * (e * 1.2f * v / (.5f + q * .35f)); } }
  } else {
    V sd = nrm(V3(.12f, .30f, 1.f));
    if (m == 30) a = V3(.17f, .13f, .05f) * (.4f + 1.1f * fbm(p.x * 5.f, p.z * 5.f)) + V3(.03f, .07f, .01f) * ss(.45f, .7f, fbm(p.x * 1.3f, p.z * 1.3f)); if (m == 31) a = V3(.10f, .08f, .06f) * (.4f + fbm(p.x * 14.f, p.y * 2.5f));
    float dap = ss(.45f, .62f, fbm(p.x * .8f, p.z * .6f)); c = a * (V3(.20f, .26f, .16f) * (ao * (.6f + .4f * n.y))) + a * V3(3.4f, 2.8f, 1.8f) * (fmaxf(dot(n, sd), 0.f) * dap * vis(p + n * .03f, sd, 12.f, k));
    c = c + V3(1.f, .85f, .5f) * (.35f * powf(1.f - fabsf(dot(n, d)), 4.f) * fmaxf(dot(d, sd), 0.f));
  }
  return c; }
extern "C" __global__ void scene3(float4* dst, int w, int h, int k, int panmm) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y; if (x >= w || y >= h) return;
  V o = k == 0 ? V3(0, 1.5f, 0) : (k == 1 ? V3(0, 1.45f, 0) : V3(0, 1.35f, 0)); o.x += panmm * .001f;
  float asp = (float)w / h, tf = 36.f / 28.f / asp, z = 1e9f; V c = V3(0, 0, 0);
  for (int j = 0; j < 3; j++) for (int i = 0; i < 3; i++) { V d = nrm(V3(((x + (i + .5f) / 3.f) / w - .5f) * asp * tf, (.5f - (y + (j + .5f) / 3.f) / h) * tf + .02f, 1.f)); float zz; V s = shade(o, d, k, zz); if (i == 1 && j == 1) z = zz;
    c = c + V3(1.f - expf(-1.25f * s.x), 1.f - expf(-1.25f * s.y), 1.f - expf(-1.25f * s.z)) * (1.f / 9.f); }
  dst[(size_t)y * w + x] = make_float4(powf(fminf(c.x * 1.05f, 1.f), 1.f / 2.4f), powf(fminf(c.y * 1.05f, 1.f), 1.f / 2.4f), powf(fminf(c.z * 1.05f, 1.f), 1.f / 2.4f), z); }
"""
_mod = None
KINDS = {"room": 0, "street": 1, "forest": 2}
FAR = {"room": 15.0, "street": 70.0, "forest": 40.0}


def scene(name, w=1920, h=1080, pan=0.0, grain=0.012):
    """picture (h, w, 4) in gamma 2.4 and a depth map (h, w, 4) like an AI one: 1 / distance, white = near"""
    global _mod
    if _mod is None:
        _mod, _ = H.compile_module(SRC)
    b = H.Buf(w * h * 16)
    H.launch(_mod, b"scene3", [b, w, h, KINDS[name], int(pan * 1000)], w, h)
    a = np.empty((h, w, 4), np.float32)
    H._ck(H.cu.cuMemcpyDtoH_v2(a.ctypes.data_as(C.c_void_p), b.p, C.c_size_t(a.nbytes)), "download")
    z = np.minimum(a[..., 3], FAR[name])
    d = 1.0 / z
    d = (d - d.min()) / (d.max() - d.min())
    pic = a.copy()
    pic[..., 3] = 1.0
    if grain:
        pic[..., :3] = np.clip(pic[..., :3] + np.random.default_rng(1).normal(0, grain, (h, w, 1)).astype(np.float32), 0, 1)
    return pic, np.dstack([d, d, d, np.ones_like(d)]).astype(np.float32)
