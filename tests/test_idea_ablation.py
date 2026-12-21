"""Tests for Idea 1 / Idea 2 / Attention ablation switches (N1-N3) and full parity."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pytest
import torch

from training.loss.losses import SegmentationLoss
from training.models import SplitFuse, canonical_model_config, model_from_config
from training.predict import predict_volume
from training.train import PROJECT_ROOT, model_config_from_args, parse_args
from training.trainer.trainer import seed_everything


IDEA_FLAGS = ("use_directional_diff", "use_reference_excess", "use_attention")

IDEA_STAGES = [
    ("n1_no_idea1.yaml", 22_681_162, 1012),
    ("n2_no_idea2.yaml", 22_659_782, 992),
    ("n3_no_attention.yaml", 21_399_670, 905),
]

EXPECTED_L10_UNUSED_PREFIXES = ("mod_aux.embed_", "mod_aux.protos_")


def _make_synthetic_transunet_weights(model: SplitFuse) -> dict[str, np.ndarray]:
    weights: dict[str, np.ndarray] = {}
    for key, param, is_conv in model.encoder._reference_pretrained_parameters():
        if is_conv:
            o, i, h, w = param.shape
            weights[key] = np.ones((h, w, i, o), dtype=np.float32) * 0.01
        else:
            weights[key] = np.ones(param.shape, dtype=np.float32)
    weights["conv_root/kernel"] = np.ones((7, 7, 3, model.encoder.width), dtype=np.float32) * 0.01
    weights["gn_root/scale"] = np.ones((model.encoder.width,), dtype=np.float32)
    weights["gn_root/bias"] = np.zeros((model.encoder.width,), dtype=np.float32)
    return weights


def test_default_parity_and_legacy_config_defaults():
    """All 3 new flags default to True and preserve exact SplitFuse weights, RNG, and outputs."""
    seed_everything(1234, True)
    direct = SplitFuse()
    rng_hash = hashlib.sha256(torch.get_rng_state().numpy().tobytes()).hexdigest()
    sd_hash = hashlib.sha256(b"".join(p.detach().numpy().tobytes() for p in direct.state_dict().values())).hexdigest()

    assert len(direct.state_dict()) == 1012
    assert sum(p.numel() for p in direct.parameters()) == 22_830_666
    assert rng_hash == "cfa9ed2947cb5b19bffa0a7f3debb9fa25436f2fb4876b2de7e4a5d709003c8d"
    assert sd_hash == "79ade4ed1da4a3aaedf34253640c2bd0989cdacc70eebabaca3d5bb5b9d74da6"

    # Legacy checkpoint model_config lacking the 3 new flags must default them to True and load strictly.
    legacy_cfg = {
        "architecture": "splitfuse",
        "model_name": "SplitFuse",
        "n_classes": 4,
        "use_split_early": True,
        "use_fullres_stem": True,
        "use_contrast_bottleneck": True,
        "use_contrast_skip": True,
        "use_modality_prior": True,
        "use_dynamic_head": True,
        "use_prior_guidance": True,
    }
    canon = canonical_model_config(legacy_cfg)
    for flag in IDEA_FLAGS:
        assert canon[flag] is True

    rebuilt = model_from_config(legacy_cfg)
    rebuilt.load_state_dict(direct.state_dict(), strict=True)
    direct.eval()
    rebuilt.eval()
    x0 = torch.linspace(-1, 1, 32 * 32).reshape(1, 1, 32, 32)
    with torch.inference_mode():
        y_direct = direct(x0, x0 * 0.5, x0 * -0.5)
        y_rebuilt = rebuilt(x0, x0 * 0.5, x0 * -0.5)
    assert torch.equal(y_direct, y_rebuilt)


@pytest.mark.parametrize("yaml_name,expected_params,expected_tensors", IDEA_STAGES)
def test_idea_ablation_stage_structure_backward_and_eval(
    yaml_name: str, expected_params: int, expected_tensors: int
):
    yaml_path = Path(PROJECT_ROOT) / "training" / "config" / "ablation_idea" / yaml_name
    assert yaml_path.is_file()
    args, merged = parse_args(["--config", str(yaml_path)])
    mcfg = model_config_from_args(args, merged)
    model = model_from_config(mcfg)

    assert sum(p.numel() for p in model.parameters()) == expected_params
    assert len(model.state_dict()) == expected_tensors
    assert mcfg.use_prior_guidance is True
    assert args.hier_dice_weight == 0.25 and args.mod_aux_weight == 0.25
    assert args.boundary_dt_weight == 0.0 and args.mod_contrast_weight == 0.0

    # Verify structural invariants of N1 / N2 / N3
    if yaml_name == "n1_no_idea1.yaml":
        assert model.cross_attention.contrast_pairs == ()
        assert model.cross_attention.branch_in_terms == 3
        assert model.cross_attention.compress[0].in_channels == 768
        assert model.cross_attention.ms_conv3x3 is not None
        assert model.cross_attention.slice_gate is not None
        for fusion, c in zip(model.skip_fusions, (512, 256, 64, 32)):
            mid = max(c // 2, 32)
            assert fusion.contrast_pairs == ()
            assert fusion.replace_diff_with_aligned is True
            assert fusion.wall_gate is not None
            assert fusion.contrast_fuse[0].in_channels == 5 * mid + 1
        assert all(getattr(model, f"sspanet_{m}") is not None for m in ("cine", "psir", "t2w"))
        assert all(getattr(model, f"gate_skip{i}") is not None for i in range(4))
    elif yaml_name == "n2_no_idea2.yaml":
        assert len(model.cross_attention.contrast_pairs) == 4
        assert model.cross_attention.compress[0].in_channels == 1024
        for fusion, c in zip(model.skip_fusions, (512, 256, 64, 32)):
            mid = max(c // 2, 32)
            assert len(fusion.contrast_pairs) == 4
            assert fusion.wall_dev_modalities == ()
            assert fusion.wall_gate is None
            assert fusion.contrast_fuse[0].in_channels == 4 * mid
        assert all(getattr(model, f"sspanet_{m}") is not None for m in ("cine", "psir", "t2w"))
        assert all(getattr(model, f"gate_skip{i}") is not None for i in range(4))
    elif yaml_name == "n3_no_attention.yaml":
        assert all(getattr(model, f"sspanet_{m}") is None for m in ("cine", "psir", "t2w"))
        assert all(getattr(model, f"gate_skip{i}") is None for i in range(4))
        assert len(model.cross_attention.contrast_pairs) == 4
        assert all(f.wall_gate is not None for f in model.skip_fusions)

    model.load_pretrained_encoders(_make_synthetic_transunet_weights(model))

    # Forward + backward with L10 loss: only unused prototype-contrast params (same as A4 under L10) have grad=None.
    model.train()
    torch.manual_seed(42)
    inputs = [torch.rand(2, 1, 32, 32) for _ in range(3)]
    target = torch.randint(0, 4, (2, 32, 32))
    l10_criterion = SegmentationLoss.from_args(args)
    losses_l10 = l10_criterion(model(*inputs), target)
    assert all(torch.isfinite(v) for v in losses_l10.values())
    losses_l10["loss"].backward()
    dead_l10 = [name for name, p in model.named_parameters() if p.requires_grad and p.grad is None]
    unexpected_dead = [name for name in dead_l10 if not name.startswith(EXPECTED_L10_UNUSED_PREFIXES)]
    assert not unexpected_dead, f"Unexpected dead parameters under L10 in {yaml_name}: {unexpected_dead}"
    assert all(torch.isfinite(p.grad).all() for p in model.parameters() if p.grad is not None)

    # With mod_contrast_weight > 0, zero dead parameters across the entire model.
    model.zero_grad(set_to_none=True)
    full_criterion = SegmentationLoss(
        hier_dice_weight=args.hier_dice_weight,
        mod_aux_weight=args.mod_aux_weight,
        mod_contrast_weight=0.05,
    )
    losses_full = full_criterion(model(*inputs), target)
    assert all(torch.isfinite(v) for v in losses_full.values())
    losses_full["loss"].backward()
    dead_full = [name for name, p in model.named_parameters() if p.requires_grad and p.grad is None]
    assert not dead_full, f"Dead parameters with proto loss in {yaml_name}: {dead_full}"

    # Checkpoint round-trip + 3D volume inference
    rebuilt = model_from_config(mcfg.to_dict())
    rebuilt.load_state_dict(model.state_dict(), strict=True)
    vols = [np.zeros((32, 32, 2), dtype=np.float32) for _ in range(3)]
    pred = predict_volume(rebuilt, vols, img_size=32, batch_size=2, device="cpu")
    assert pred.shape == (32, 32, 2)


def test_idea_flags_cli_validation_and_edge_cases():
    args, merged = parse_args([
        "--no-use-directional-diff",
        "--no-use-reference-excess",
        "--no-use-attention",
    ])
    mcfg = model_config_from_args(args, merged)
    assert mcfg.use_directional_diff is False
    assert mcfg.use_reference_excess is False
    assert mcfg.use_attention is False
    model = model_from_config(mcfg)
    assert model.cross_attention.branch_in_terms == 3
    assert all(f.wall_gate is None and f.contrast_fuse[0].in_channels == 3 * max(c // 2, 32)
               for f, c in zip(model.skip_fusions, (512, 256, 64, 32)))
    assert all(getattr(model, f"sspanet_{m}") is None for m in ("cine", "psir", "t2w"))
    assert all(getattr(model, f"gate_skip{i}") is None for i in range(4))

    for flag in IDEA_FLAGS:
        with pytest.raises(ValueError, match="boolean"):
            canonical_model_config({"architecture": "splitfuse", "model_name": "SplitFuse", flag: "bad"})

    # Old contrast flags retain precedence (C02 behavior unchanged even when new flags are True).
    c02_like = SplitFuse(use_contrast_bottleneck=False, use_contrast_skip=False)
    assert c02_like.cross_attention.branch_in_terms == 0
    assert all(getattr(c02_like, f"sspanet_{m}") is None for m in ("cine", "psir", "t2w"))
    assert c02_like.skip_fusions is None
    assert all(getattr(c02_like, f"gate_skip{i}") is None for i in range(4))

    # Single-modality edge cases: Cách A must not invent a bottleneck branch; disabling Idea 2 falls back cleanly.
    m_single_default = SplitFuse(active_modalities=("cine",))
    m_single_no_diff = SplitFuse(active_modalities=("cine",), use_directional_diff=False)
    assert m_single_default.cross_attention.branch_in_terms == 0
    assert m_single_no_diff.cross_attention.branch_in_terms == 0
    assert sum(p.numel() for p in m_single_default.parameters()) == sum(p.numel() for p in m_single_no_diff.parameters())

    m_single_no_ref = SplitFuse(active_modalities=("cine",), use_reference_excess=False)
    assert m_single_no_ref.skip_fusions is None
    m_single_no_ref.eval()
    with torch.inference_mode():
        y = m_single_no_ref(torch.zeros(1, 1, 32, 32))
    assert y.shape == (1, 4, 32, 32) and torch.isfinite(y).all()


def test_existing_loss_ablation_configs_unchanged():
    loss_dir = Path(PROJECT_ROOT) / "training" / "config" / "ablation_loss"
    yamls = sorted(loss_dir.glob("l*.yaml"))
    assert len(yamls) == 15
    for path in yamls:
        args, merged = parse_args(["--config", str(path)])
        mcfg = model_config_from_args(args, merged)
        for flag in IDEA_FLAGS:
            assert mcfg[flag] is True
        model = model_from_config(mcfg)
        assert sum(p.numel() for p in model.parameters()) == 22_830_666
        assert len(model.state_dict()) == 1012
