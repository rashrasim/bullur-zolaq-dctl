"""Runs the SINMA transition DCTLs on the GPU outside Resolve: two pictures and a progress value in, one picture out."""
import ctypes as C
import re

import harness as H

KERNEL = r"""
extern "C" __global__ void run(const float* A, const float* B, float* dst, int w, int h, float prog) {
  int x = blockIdx.x * blockDim.x + threadIdx.x, y = blockIdx.y * blockDim.y + threadIdx.y;
  if (x >= w || y >= h) return;
  TRANSITION_PROGRESS_SET(prog);
  TexRef a0 = {A, w, h}, a1 = {A + 1, w, h}, a2 = {A + 2, w, h}, a3 = {A + 3, w, h};
  TexRef b0 = {B, w, h}, b1 = {B + 1, w, h}, b2 = {B + 2, w, h}, b3 = {B + 3, w, h};
  float4 c = transition(w, h, x, y, a0, a1, a2, a3, b0, b1, b2, b3, prog);
  float* o = dst + ((size_t)y * w + x) * 4; o[0] = c.x; o[1] = c.y; o[2] = c.z; o[3] = c.w; }
"""


class Transition:
    """One compiled preset. over: UI values that differ from the preset."""

    def __init__(self, text, **over):
        src = H.translate(text, **over).replace(H.KERNEL, "")
        # the progress keyword of Resolve becomes one more argument of the entry point
        src, n = re.subn(r"(__TEXTURE__ p_ToTexA)\)\n\{\n    const float prog", r"\1, float TRANSITION_PROGRESS)\n{\n    const float prog", src)
        assert n == 1, "entry point not found"
        self.mod, self.log = H.compile_module(src + KERNEL.replace("  TRANSITION_PROGRESS_SET(prog);\n", ""))
        self.fn = C.c_void_p()
        H._ck(H.cu.cuModuleGetFunction(C.byref(self.fn), self.mod, b"run"), "function")

    def __call__(self, a, b, w, h, p):
        out = H.Buf(w * h * 16)
        vals = [a.p, b.p, out.p, C.c_int(w), C.c_int(h), C.c_float(p)]
        arr = (C.c_void_p * len(vals))(*[C.cast(C.byref(v), C.c_void_p) for v in vals])
        H.cu.cuCtxSynchronize()
        t = H.time.perf_counter()
        H._ck(H.cu.cuLaunchKernel(self.fn, (w + 7) // 8, (h + 7) // 8, 1, 8, 8, 1, 0, None, arr, None), "launch")
        H._ck(H.cu.cuCtxSynchronize(), "run")
        self.ms = (H.time.perf_counter() - t) * 1000
        return out

    def __del__(self):
        if hasattr(self, "mod"):
            H.cu.cuModuleUnload(self.mod)
