"""Trial changes to the ZOLAQ kernel, made on a copy of its text. Nothing in Zolaq/ or the template is touched."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import build_zolaq as build

EDITS = [
    # breathing and squeeze error as traced: the squeezed direction changes most, no centre-to-edge term (the barrel already gives it)
    ("    const float by = 0.045f * ui_breath * power;", "    const float by = 0.12f * ui_breath * power / (1.0f + 0.5f * power);"),
    ("    L.bx = 1.0f + by / (S * S);", "    L.bx = (1.0f + by) * (1.0f + 0.16f * ui_mumps * (S - 1.0f) * power / (1.0f + 0.19f * power));"),
    ("    L.mumps = 0.10f * ui_mumps * (S - 1.0f) * power;", "    L.mumps = 0.0f;"),
    # barrel: x and y of the field count differently
    ("    x *= 1.0f + L.kx * r2 + L.k4 * r4;\n    y *= 1.0f + L.ky * r2 + L.k4 * r4;",
     "    const float q2 = 1.0f / (L.asp * L.asp + 1.0f), ax2 = x * x * q2, ay2 = y * y * q2;\n"
     "    x *= 1.0f + L.kx * (0.93f * ax2 + 0.41f * ay2 + 0.24f * ax2 * ax2 - 0.13f * ax2 * ay2 - 0.72f * ay2 * ay2) + L.k4 * r4;\n"
     "    y *= 1.0f + L.ky * (0.92f * ax2 + 0.28f * ay2 + 0.25f * ax2 * ax2) + L.k4 * r4;"),
    # aberrations and field curvature live on the sensor side of the cylinders: S times wider than tall
    ("    const float Dr = D * G_BLUR + (D < 0.0f ? -1.0f : 1.0f) * 0.018f * ui_edge * field2 + 0.05f * ui_curv * (field2 + 0.5f * fx * fx * fy * fy);",
     "    const float sgD = D < 0.0f ? -1.0f : 1.0f;\n    const float Es = sgD * 0.006f * ui_edge * (0.45f * fx * fx + 0.55f * fy * fy) * (1.0f + fx * fx * fy * fy);\n"
     "    const float Cs = 0.022f * ui_curv * (0.6f * fx * fx + 0.4f * fy * fy);\n    const float Dr = D * G_BLUR + 0.4f * Es + Cs;"),
    ("    const float rx0 = Dr * pupX + As, ry0 = Dr;", "    const float rx0 = D * G_BLUR * pupX + (ui_group == GR_FRONT ? S : 1.0f) * (Es + 1.2f * Cs) + As, ry0 = Dr;"),
    # the bright rim changes sides between background and foreground
    ("w = _fmaxf(0.05f, 1.0f + ui_ring * (2.0f * r * r * r * r - 0.667f));", "w = _fmaxf(0.05f, 1.0f + ui_ring * sgD * (2.0f * r * r * r * r - 0.667f));"),
    # the pupil is cut from two sides, by the front and by the rear glass
    ("            if (kx * kx + ky * ky > 1.0f) w *= 0.02f;",
     "            const float jx = px - 0.55f * ui_cat * fx, jy = py - 0.75f * ui_cat * fy;\n            if (kx * kx + ky * ky > 1.0f || jx * jx + jy * jy > 1.0f) w *= 0.002f;"),
    ("px + 1.1f * ui_cat * fx, ky = py + 0.7f * ui_cat * fy;", "px + 0.55f * ui_cat * fx, ky = py + 0.75f * ui_cat * fy;"),
    # ghosts of round surfaces are round on the sensor, so wide after the desqueeze; so is light scattered on the sensor
    ("narrow = g < 4 ? S : 2.2f * S;\n            float3 sum", "narrow = g < 4 ? 1.0f / (0.9f * S) : 2.2f * S;\n            float3 sum"),
    ("rad = g < 4 ? G.y / _fabs(G.x) * 1.5f : G.y, narrow = g < 4 ? S : 2.2f * S;", "rad = g < 4 ? G.y / _fabs(G.x) * 1.5f : G.y, narrow = g < 4 ? 1.0f / (0.9f * S) : 2.2f * S;"),
    ("m.x + r * _cosf(th) / S, m.y + r * _sinf(th)", "m.x + r * _cosf(th) * S * 0.7f, m.y + r * _sinf(th) * 0.7f"),
    # the streak as traced: pieces between pairs of cylinders, and a second line mirrored by the sensor
    ("// Reflections inside the lens: field scale",
     """__DEVICE__ float z_pieces(float x, float lamp, float asp, int mirrored)
{
    const float u = asp / 2.26f;
    float s = 0.0f;
    for (int k = 0; k < 6; k++)
    {
        float a, b, e;                                      // place as a part of the lamp's place, half length, brightness
        if (!mirrored)
        {
            a = k == 0 ? 0.0f : (k == 1 ? -0.98f : (k == 2 ? -0.52f : (k == 3 ? 0.185f : (k == 4 ? -0.12f : -0.70f))));
            b = k == 0 ? 4.1f : (k == 1 ? 0.40f : (k == 2 ? 2.10f : (k == 3 ? 0.58f : (k == 4 ? 0.55f : 1.46f))));
            e = k == 0 ? 7.6f : (k == 1 ? 57.0f : (k == 2 ? 8.1f : (k == 3 ? 10.0f : (k == 4 ? 10.0f : 1.7f))));
        }
        else
        {
            if (k > 3) break;
            a = k == 0 ? -1.25f : (k == 1 ? -0.53f : (k == 2 ? 0.60f : 0.45f));
            b = k == 0 ? 1.45f : (k == 1 ? 1.55f : (k == 2 ? 1.30f : 1.00f));
            e = k == 0 ? 22.0f : (k == 1 ? 16.0f : (k == 2 ? 15.0f : 1.0f));
        }
        const float d = _fabs(x - a * lamp) / (b * u);
        s += e * (1.0f - g_smooth(0.55f, 1.2f, d)) * (0.8f + 0.4f * d * d);
    }
    return s / 40.0f;
}
// Reflections inside the lens: field scale"""),
    ("        const float d = _fabs(dx) / (ui_sLen * L.asp * 1.8f);",
     """        const float d = _fabs(dx) / (ui_sLen * L.asp * 1.8f);
        for (int q = 0; q < 2; q++)
        {
            const float o = (q ? y + ly : dy) / thick;
            const float v = ui_lamp * ui_streak * (q ? ui_sens : 1.0f) * (_expf(-o * o) + 0.03f / (1.0f + 0.2f * o * o));
            flare = g_mad(flare, st, v * z_pieces(x, lx, L.asp, q));
        }"""),
    ("            flare = g_mad(flare, make_float3(st.x * z_tail(d, ui_sRain, 0), st.y * z_tail(d, ui_sRain, 1), st.z * z_tail(d, ui_sRain, 2)), v);",
     "            flare = g_mad(flare, make_float3(st.x * z_tail(d, ui_sRain, 0), st.y * z_tail(d, ui_sRain, 1), st.z * z_tail(d, ui_sRain, 2)), 0.35f * v);"),
    ("DEFINE_UI_PARAMS(ui_sLen,", "DEFINE_UI_PARAMS(ui_sens, Sensor Reflection, DCTLUI_SLIDER_FLOAT, 0.35, 0.0, 1.0, 0.01)\nDEFINE_UI_PARAMS(ui_sLen,"),
    # light fall-off as traced
    ("ui_vig * (0.9f * fx * fx + 0.35f * fy * fy) * (1.0f + 0.5f * fx * fx)", "ui_vig * (0.85f * fx * fx + 0.65f * fy * fy) * (1.0f + 0.55f * fx * fx)"),
]


def after(name):
    t = build.render(name)
    for a, b in EDITS:
        assert t.count(a) == 1, (t.count(a), a[:70])
        t = t.replace(a, b)
    return t