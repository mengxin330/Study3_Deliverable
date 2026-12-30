"""Extract the 64x64 core-pair delay table D from the B_2bit mix90 checkpoint.

Writes results/study3_3e_D_mix90.npy (rounded recurrent_delays of layers.7).
Usage:  python study3_3e_D.py --delrec D:/DelRec
"""
import argparse
import importlib
import os
import pathlib
import sys

import numpy as np
import torch

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
V2 = ROOT.parent / "Study2_Deliverable_V2"
R = ROOT / "results"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delrec", default=r"D:\DelRec")
    args = ap.parse_args()
    root = pathlib.Path(args.delrec)
    sys.path[:0] = [str(root), str(root / "src"), str(V2), str(V2.parent)]
    os.chdir(root)

    import torch.utils.data as tud
    orig = tud.DataLoader

    class DL(orig):
        def __init__(self, *a, **kw):
            kw["num_workers"] = 0
            kw.pop("persistent_workers", None)
            kw.pop("prefetch_factor", None)
            super().__init__(*a, **kw)

    tud.DataLoader = DL

    config = importlib.import_module("configs.perf_SHD").Config()
    config.seed = 1111
    config.num_workers = 0
    from delrec.utils import seed_everything
    seed_everything(seed=1111, is_cuda=False)
    import study2b.placements as P
    from study2b.corepair_model import make_model_class

    assign_np = np.load(P.PLACEMENTS["mix90"])["assign"]
    assign = torch.tensor(assign_np, dtype=torch.long)
    cls = make_model_class(assign, residual=True, residual_bits=2)
    model = cls(config)
    ck = torch.load(P.WEIGHTS["mix90"]["B_2bit"], map_location="cpu",
                    weights_only=False)
    model.load_state_dict(ck["model"])
    model.round_residuals(True)
    model.eval()
    D = None
    for name, m in model.named_modules():
        if hasattr(m, "recurrent_delays") and tuple(m.recurrent_delays.shape) == (64, 64):
            D = m.recurrent_delays.detach().round().numpy().astype(np.int32)
            print("found", name)
            break
    assert D is not None
    dst = R / "main" / "study3_3e_D_mix90.npy"
    dst.parent.mkdir(parents=True, exist_ok=True)
    np.save(dst, D)
    print("saved", dst)


if __name__ == "__main__":
    main()
