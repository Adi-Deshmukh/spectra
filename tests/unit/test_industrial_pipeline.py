import numpy as np

from modules.dsp.detection.segmentation import detect_signal_regions
from modules.dsp.synchronization.timing import estimate_symbol_rate, recover_timing_gardner
from modules.recovery.bit_alignment import generate_alignment_candidates
from modules.recovery.interleaving.search import generate_interleaver_candidates
from modules.recovery.fec.ldpc import decode_ldpc_min_sum
from modules.recovery.fec.viterbi import convolutional_encode_half_rate, viterbi_decode_half_rate


def test_signal_segmentation_finds_burst():
    rng = np.random.default_rng(4)
    x = (0.03 * (rng.normal(size=4096) + 1j * rng.normal(size=4096))).astype(np.complex64)
    x[1800:2500] += 1.0 + 0.2j
    regions = detect_signal_regions(x, window=64, threshold_sigma=4.0, min_windows=2)
    assert regions
    assert any(r.start <= 1800 and r.end >= 2500 for r in regions)


def test_symbol_rate_reports_unknown_absolute_rate_without_fs():
    sps = 8
    symbols = np.where(np.arange(128) % 2 == 0, 1.0, -1.0).astype(np.complex64)
    x = np.repeat(symbols, sps)
    result = estimate_symbol_rate(x, None)
    assert result["samples_per_symbol"] in range(6, 11)
    assert result["symbol_rate_hz"] == 0.0
    assert result["sample_domain_only"] is True


def test_timing_recovery_returns_symbol_stream():
    rng = np.random.default_rng(5)
    sym = (2*rng.integers(0,2,200)-1).astype(np.float32).astype(np.complex64)
    x = np.repeat(sym, 8)
    recovered, error = recover_timing_gardner(x, 8.0)
    assert len(recovered) > 150
    assert np.isfinite(error)


def test_alignment_search_has_offsets_and_polarities():
    bits = np.tile(np.array([1,0,1,0,0,1,0,1], dtype=np.uint8), 20)
    cands = generate_alignment_candidates(bits)
    assert cands
    assert {int(c["offset"]) for c in cands} >= {0,1}
    assert any(c["inverted"] for c in cands)


def test_interleaver_search_is_bounded():
    bits = np.random.default_rng(6).integers(0,2,1024,dtype=np.uint8)
    cands = generate_interleaver_candidates(bits, max_candidates=12)
    assert 1 <= len(cands) <= 12
    assert all("type" in c and "bits" in c for c in cands)


def test_ldpc_min_sum_small_code():
    # H = [1 1 0; 0 1 1]; valid codeword 000, with positive LLRs.
    H = np.array([[1,1,0],[0,1,1]], dtype=np.uint8)
    llr = np.array([4.0, 4.0, 4.0])
    result = decode_ldpc_min_sum(llr, H, max_iter=10)
    assert result["valid"] is True
    assert np.array_equal(result["decoded_bits"], np.array([0,0,0], dtype=np.uint8))


def test_viterbi_round_trip_with_termination():
    source = np.random.default_rng(8).integers(0,2,64,dtype=np.uint8)
    encoded = convolutional_encode_half_rate(source, terminate=True)
    decoded = viterbi_decode_half_rate(encoded, terminated=True)
    assert np.array_equal(source, decoded)
