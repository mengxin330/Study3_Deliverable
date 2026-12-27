"""Study 3 comm: all layers (hidden1 + hidden2), unmerged and merged.

Follows Study 1's comm semantics: a hidden1 spike goes to every core holding a
hidden2 neuron; a hidden2 spike goes to every core holding a hidden2 or output
neuron (delay model) / output neurons (LIF/MC).  Merged: one packet per
(sample, step, layer, source core) to each target core of that layer.

Placements: delay model = hidden1 64 cores x4, hidden2 mix90, out cores 61-63
(Study 1 rule); LIF/MC = Study 1 sequential placement over 724 neurons on 64
cores.

Writes results/study3_comm_all_layers.json
"""
import argparse
import importlib
import json
import os
import pathlib
import sys

import numpy as np
import torch

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
S1 = ROOT.parent / "Study1_Deliverable_v2"
V2 = ROOT.parent / "Study2_Deliverable_V2"
R = ROOT / "results"

sys.path[:0] = [str(V2), str(V2.parent)]

T = 100
NS = 2264
E_HOP = 3.5   # pJ
SIDE = 8


def manh(a, b):
    return abs(a // SIDE - b // SIDE) + abs(a % SIDE - b % SIDE)


def dist_to(targets):
    tg = np.unique(targets)
    return np.array([sum(manh(c, x) for x in tg) for c in range(64)]), tg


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
    args = ap.parse_args()

    mix_assign = np.load(
        V2 / "placements" / "placement_k3_mix90pct_cap16_retrained.npz")["assign"]
    h1_d = np.arange(256) // 4
    out_d = (np.arange(512, 532) * 64) // 532
    h2_cores_d = np.unique(mix_assign)
    out_cores_d = np.unique(out_d)
    d_h1_d, _ = dist_to(h2_cores_d)
    d_h2_d, _ = dist_to(np.concatenate([h2_cores_d, out_cores_d]))

    out = {}

    # ---- delay model (B 2-bit, mix90): forward for hidden1 + hidden2 --------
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

    assign = torch.tensor(mix_assign, dtype=torch.long)
    cls = make_model_class(assign, residual=True, residual_bits=2)
    model = cls(config)
    ck = torch.load(P.WEIGHTS["mix90"]["B_2bit"], map_location="cpu",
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

    M = np.zeros((256, 64), dtype=np.int32)
    M[np.arange(256), mix_assign] = 1

    hops_unm_h1 = hops_unm_h2 = 0
    hops_mer_h1 = hops_mer_h2 = 0
    nspk_h1 = nspk_h2 = 0
    groups_h1 = groups_h2 = 0
    with torch.no_grad():
        for bi, (inputs, targets, _) in enumerate(test_loader):
            x = inputs.permute(1, 0, 2).float()
            reset_states(model=model)
            model(x)
            for key in ("layers.3", "layers.8"):
                sp = mods[key].spikes.detach().cpu().numpy()
                if sp.ndim == 3 and sp.shape[1] == 1:
                    sp = sp[:, 0, :]
                sp = (sp > 0.5)
                t, b, n = sp.shape
                if key == "layers.3":
                    nspk_h1 += int(sp.sum())
                    hops_unm_h1 += int((sp * d_h1_d[h1_d][None, None, :]).sum())
                    act = sp.reshape(t, b, 64, 4).any(axis=3)
                    groups_h1 += int(act.sum())
                    hops_mer_h1 += int((act * d_h1_d[None, None, :]).sum())
                else:
                    nspk_h2 += int(sp.sum())
                    hops_unm_h2 += int((sp * d_h2_d[mix_assign][None, None, :]).sum())
                    act = (sp.reshape(-1, n).astype(np.int32) @ M) > 0
                    act = act.reshape(t, b, 64)
                    groups_h2 += int(act.sum())
                    hops_mer_h2 += int((act * d_h2_d[None, None, :]).sum())
            print("batch", bi, flush=True)

    out["delay_model_B2bit"] = {
        "unmerged": dict(spikes_h1=nspk_h1, spikes_h2=nspk_h2,
                         hops=hops_unm_h1 + hops_unm_h2,
                         comm_uJ=(hops_unm_h1 + hops_unm_h2) * E_HOP / 1e6 / NS),
        "merged": dict(groups_h1=groups_h1, groups_h2=groups_h2,
                       hops=hops_mer_h1 + hops_mer_h2,
                       comm_uJ=(hops_mer_h1 + hops_mer_h2) * E_HOP / 1e6 / NS),
        "placement": "h1 64x4, h2 mix90 (54), out 61-63",
        "targets": dict(h1="cores holding hidden2", h2="cores holding hidden2 or out"),
    }

    # ---- LIF / MC (Study 1 placement, 8x8, 64 cores) ------------------------
    h1c = (np.arange(0, 352) * 64) // 724
    h2c = (np.arange(352, 704) * 64) // 724
    outc = (np.arange(704, 724) * 64) // 724
    h2_cores = np.unique(h2c)
    out_cores = np.unique(outc)
    d_h1, _ = dist_to(h2_cores)
    d_h2, _ = dist_to(out_cores)
    for name, fn in (("LIF", "spikes_lif_T100.npz"),
                     ("MC", "spikes_mc_T100.npz")):
        z = np.load(S1 / "checkpoints" / "spikes" / fn)
        s = z["sample"].astype(np.int64)
        t = z["time_step"].astype(np.int64)
        ly = z["layer"].astype(np.int64)
        nn = z["neuron"].astype(np.int64)

        m1 = ly == 0
        core1 = h1c[nn[m1]]
        hs1 = int(d_h1[core1].sum())
        k1 = s[m1] * T + t[m1]
        pair1 = np.unique(k1 * 64 + core1)
        g1 = pair1.size
        hm1 = int(d_h1[(pair1 % 64)].sum())

        m2 = ly == 1
        core2 = h2c[nn[m2]]
        hs2 = int(d_h2[core2].sum())
        k2 = s[m2] * T + t[m2]
        pair2 = np.unique(k2 * 64 + core2)
        g2 = pair2.size
        hm2 = int(d_h2[(pair2 % 64)].sum())

        out[name] = {
            "unmerged": dict(spikes_h1=int(m1.sum()), spikes_h2=int(m2.sum()),
                             hops=hs1 + hs2,
                             comm_uJ=(hs1 + hs2) * E_HOP / 1e6 / NS),
            "merged": dict(groups_h1=int(g1), groups_h2=int(g2),
                           hops=hm1 + hm2,
                           comm_uJ=(hm1 + hm2) * E_HOP / 1e6 / NS),
            "placement": "Study 1 sequential (724 neurons, 64 cores)",
            "targets": dict(h1="cores holding hidden2", h2="cores holding out"),
        }
        print(name, out[name], flush=True)

    (R / "study3_comm_all_layers.json").write_text(json.dumps(out, indent=2),
                                                   encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
