"""Study 3: per-sample per-step 'any spike' flags for the 3c event counting.

For the B 2-bit (mix90) model:
  - input_any[s, t] = any input channel spikes at (s, t)
  - h1_any[s, t]    = any hidden1 neuron spikes at (s, t)
  - delays          = effective recurrent delays d_ij of the B 2-bit model

Writes results/study3_any_spikes_b2_mix90.npz
Usage:
    python study3_forward_any.py --delrec D:/DelRec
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
        args.out = str(ROOT / "results" / f"study3_any_spikes_b2_{args.placement}.npz")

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

    layer = next(m for m in model.modules() if isinstance(m, axonal_recdel))
    if hasattr(layer, "effective_delays"):
        delays = layer.effective_delays().detach().cpu().numpy()
    else:
        delays = layer.recurrent_delays.detach().cpu().numpy()
    print("delays", delays.shape, delays.min(), delays.max(), flush=True)

    mods = dict(model.named_modules())
    in_any, h1_any = [], []
    with torch.no_grad():
        for bi, (inputs, targets, _) in enumerate(test_loader):
            x = inputs.permute(1, 0, 2).float()          # (T, B, 140)
            in_any.append((x.sum(dim=2) > 0).transpose(0, 1).cpu().numpy())
            reset_states(model=model)
            model(x)
            sp = mods["layers.3"].spikes
            sp = sp.detach().cpu().numpy()
            if sp.ndim == 3 and sp.shape[1] == 1:
                sp = sp[:, 0, :]
            h1_any.append(((sp > 0.5).sum(axis=2) > 0).transpose(1, 0))
            print(f"batch {bi}", flush=True)

    out = dict(input_any=np.concatenate(in_any).astype(bool),
               h1_any=np.concatenate(h1_any).astype(bool),
               delays=delays.astype(np.int16))
    np.savez_compressed(args.out, **out)
    print("wrote", args.out, {k: v.shape for k, v in out.items()})


if __name__ == "__main__":
    main()
