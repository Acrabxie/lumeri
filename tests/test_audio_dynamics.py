"""Tests for lumeri.audio.dynamics."""
import numpy as np

from lumeri.audio.dynamics import adjust_gain, compress, normalize


class TestNormalize:
    def test_peak(self, sample_audio):
        out = normalize(sample_audio, target_peak=0.8)
        assert abs(np.abs(out).max() - 0.8) < 0.01

    def test_silence(self):
        silence = np.zeros(1000, dtype=np.float32)
        out = normalize(silence)
        assert np.abs(out).max() == 0.0


class TestCompress:
    def test_reduces_dynamic_range(self, sample_audio):
        loud = sample_audio * 0.9
        out = compress(loud, threshold=-10.0, ratio=4.0, sr=22050)
        assert out.dtype == np.float32
        assert np.abs(out).max() <= 1.0

    def test_nan_and_inf_do_not_poison_envelope(self):
        noisy = np.array([0.5, float("nan"), 0.8, 0.8, 0.8], dtype=np.float32)
        out_noisy = compress(noisy, threshold=-20.0, ratio=4.0, attack_ms=0.1, release_ms=50.0, sr=22050)
        assert np.isnan(out_noisy[1])
        assert np.all(np.isfinite(out_noisy[2:]))

        clean = np.array([0.5, 0.8, 0.8, 0.8], dtype=np.float32)
        out_clean = compress(clean, threshold=-20.0, ratio=4.0, attack_ms=0.1, release_ms=50.0, sr=22050)
        np.testing.assert_allclose(out_noisy[2:], out_clean[1:], atol=1e-6)
        assert out_noisy[-1] < 0.5

        with_inf = np.array([0.5, float("inf"), float("-inf"), 0.8, 0.8, 0.8], dtype=np.float32)
        out_inf = compress(with_inf, threshold=-20.0, ratio=4.0, attack_ms=0.1, release_ms=50.0, sr=22050)
        assert out_inf[1] == 1.0
        assert out_inf[2] == -1.0
        np.testing.assert_allclose(out_inf[3:], out_clean[1:], atol=1e-6)

    def test_subnormal_attack_and_release_do_not_divide_by_zero(self):
        audio = np.array([0.1, 0.9, 0.2, 0.8], dtype=np.float32)
        out = compress(audio, threshold=-20.0, ratio=4.0, attack_ms=5e-324, release_ms=5e-324, sr=22050)
        assert out.dtype == np.float32
        assert np.all(np.isfinite(out))


class TestAdjustGain:
    def test_boost(self, sample_audio):
        out = adjust_gain(sample_audio * 0.1, db=6.0)
        assert np.abs(out).max() > np.abs(sample_audio * 0.1).max()

    def test_cut(self, sample_audio):
        out = adjust_gain(sample_audio, db=-6.0)
        assert np.abs(out).max() < np.abs(sample_audio).max()

    def test_zero_db(self, sample_audio):
        out = adjust_gain(sample_audio, db=0.0)
        np.testing.assert_allclose(out, sample_audio, atol=1e-6)
