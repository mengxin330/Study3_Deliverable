"""Study 3 Step 1: per-neuron spike counts for the strict per-weight reuse.

For the B 2-bit model (mix90 placement) we need the per-sample, per-neuron
spike counts of the three source layers (input, hidden1, hidden2) so that
each weight (i,j) can be counted separately: u_ij = spikes of source neuron i.

Writes results/study3_spike_counts_b2_mix90.npz with
    input (2264, 140), h1 (2264, 256), h2 (2264, 256)   int32 counts.

Usage:
    python study3_spike_counts.py --delrec D:/DelRec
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
sys.path[:0] = [str(V2), str(V2.parent)]

T = 100


def _inprocess_dataloader():
    import torch.utils.data as tud
    orig = tud.DataLoader

    class DL(orig):
        def __init__(self, *a, **kw):
            kw["num_workers"] = 0
            kw.pop("persistent_workers", None)
            kw.pop("prefetch_factor", None)
            super().__init__(*a, **kw)

    tud.DataLoader = DL


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--delrec", default=r"D:\DelRec")
    ap.add_argument("--placement", choices=["mix90", "double100"], default="mix90")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.out is None:
        args.out = str(ROOT / "results" / f"study3_spike_counts_b2_{args.placement}.npz")

    root = pathlib.Path(args.delrec)
    sys.path[:0] = [str(root), str(root / "src")]
    os.chdir(root)
    _inprocess_dataloader()

    from delrec.datasets import load_dataset
    from delrec.delay_layers import axonal_recdel
    from delrec.utils import seed_everything, reset_states
    from study2b.corepair_model import make_model_class
    from study2b import placements as P

    config = importlib.import_module("configs.perf_SHD").Config()
    config.seed = 1111
    config.num_workers = 0
    seed_everything(seed=config.seed, is_cuda=False)
    _, _, test_loader = load_dataset(config)

    assign_np = np.load(P.PLACEMENTS[args.placement])["assign"]
    assign = torch.tensor(assign_np, dtype=torch.long)
    cls = make_model_class(assign, residual=True, residual_bits=2)
    model = cls(config)
    ck = torch.load(P.WEIGHTS[args.placement]["B_2bit"], map_location="cpu",
                    weights_only=False)
    model.load_state_dict(ck["model"])
    for e in range(config.epochs):
        for m in model.modules():
            if isinstance(m, axonal_recdel):
                m.update_sigma(e)
    if hasattr(model, "round_residuals"):
        model.round_residuals(True)
    model.eval()

    mods = dict(model.named_modules())
    ins, h1s, h2s = [], [], []
    with torch.no_grad():
        for bi, (inputs, targets, _) in enumerate(test_loader):
            x = inputs.permute(1, 0, 2).float()          # (T, B, 140)
            ins.append(x.sum(dim=0).cpu().numpy().astype(np.int32))
            reset_states(model=model)
            model(x)
            for key, store, dim in (("layers.3", h1s, None),
                                    ("layers.8", h2s, None)):
                sp = mods[key].spikes
                sp = sp.detach().cpu().numpy()
                if sp.ndim == 3 and sp.shape[1] == 1:
                    sp = sp[:, 0, :]
                sp = (sp > 0.5).astype(np.int32)
                store.append(sp.sum(axis=0).astype(np.int32))   # (B, N)
            print(f"batch {bi}", flush=True)

    out = dict(input=np.concatenate(ins), h1=np.concatenate(h1s),
               h2=np.concatenate(h2s))
    np.savez_compressed(args.out, **out)
    print("wrote", args.out, {k: v.shape for k, v in out.items()})


if __name__ == "__main__":
    main()
