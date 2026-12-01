import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import jpegq  # noqa: E402


def _img(seed=0):
    rng = np.random.default_rng(seed)
    return Image.fromarray(rng.integers(0, 256, (48, 72, 3), dtype=np.uint8))


def test_zigzag_order_matches_jpeg_spec():
    assert jpegq.ZIGZAG[:10] == [0, 1, 8, 16, 9, 2, 3, 10, 17, 24]
    assert sorted(jpegq.ZIGZAG) == list(range(64)) and jpegq.ZIGZAG[-1] == 63


def test_zigzag_round_trip():
    vals = list(range(1, 65))
    assert jpegq.to_zigzag(jpegq.from_zigzag(vals)) == vals


def test_ijg_scale_quality_50_is_identity():
    assert jpegq.ijg_scale(jpegq.STD_LUMA, 50) == jpegq.STD_LUMA
    assert jpegq.ijg_scale(jpegq.STD_LUMA, 100) == [1] * 64


def test_sorted_random_is_ascending_along_zigzag_and_in_range():
    t = jpegq.sorted_random(np.random.default_rng(3), 4, 150)
    z = jpegq.to_zigzag(t)
    assert z == sorted(z) and min(z) >= 4 and max(z) <= 150


def test_ramp_endpoints_and_monotone():
    z = jpegq.to_zigzag(jpegq.ramp(2, 140))
    assert z == sorted(z) and z[0] == 4 and z[-1] == 138


def test_pillow_writes_custom_table_for_all_components():
    t = jpegq.sorted_random(np.random.default_rng(1), 2, 120)
    data = jpegq.encode(_img(), table=t)
    assert jpegq.read_dqt(data) == {0: t}


def test_standard_quality_uses_ijg_tables():
    for q in (20, 50, 80):
        tables = jpegq.read_dqt(jpegq.encode(_img(), quality=q))
        assert tables[0] == jpegq.ijg_scale(jpegq.STD_LUMA, q)
        assert tables[1] == jpegq.ijg_scale(jpegq.STD_CHROMA, q)


def test_compression_rate_definition():
    img = _img()
    data = jpegq.encode(img, quality=50)
    assert abs(jpegq.compression_rate(img, data) - 48 * 72 * 3 / len(data)) < 1e-12
