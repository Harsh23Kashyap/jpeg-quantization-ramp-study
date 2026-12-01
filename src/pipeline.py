"""ImageNetV2 split rule, image preparation, ResNet50 scoring of JPEG-compressed images."""
import hashlib
import os
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch
import torchvision
from PIL import Image
from safetensors.torch import load_file

from . import jpegq

ROOT = "../../cache"
DATA_DIR = os.path.join(ROOT, "datasets/imagenetv2-matched-frequency/imagenetv2-matched-frequency-format-val")
WEIGHTS = os.path.join(ROOT, "models/timm-resnet50.tv_in1k/model.safetensors")
WEIGHTS_SHA256 = "5d061a3c593d795bfe682d9b152bafbcf550579873492def3515b46db1189888"
SHORT_SIDE, CROP = 256, 224
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def split(data_dir=DATA_DIR):
    """Per class, files sorted by name: index 0 is the development slice, 1 is reserved, 2 to 9 are the evaluation pool."""
    out = {"dev": [], "reserve": [], "eval": []}
    for cls in sorted(os.listdir(data_dir), key=lambda x: int(x) if x.isdigit() else 10**9):
        if not cls.isdigit():
            continue
        files = sorted(f for f in os.listdir(os.path.join(data_dir, cls)) if not f.startswith("."))
        for i, f in enumerate(files):
            key = "dev" if i == 0 else "reserve" if i == 1 else "eval"
            out[key].append((os.path.join(data_dir, cls, f), int(cls), i))
    return out


def prepare(path):
    """Hosted JPEG -> RGB, shorter side resized to 256 (antialiased bicubic). This is the 'raw' image we compress."""
    img = Image.open(path).convert("RGB")
    w, h = img.size
    s = SHORT_SIDE / min(w, h)
    return img.resize((max(SHORT_SIDE, round(w * s)), max(SHORT_SIDE, round(h * s))), Image.BICUBIC)


def to_tensor(img):
    w, h = img.size
    left, top = (w - CROP) // 2, (h - CROP) // 2
    arr = np.asarray(img.crop((left, top, left + CROP, top + CROP)), dtype=np.uint8)
    return torch.from_numpy(arr.copy()).permute(2, 0, 1)


def load_model():
    h = hashlib.sha256(open(WEIGHTS, "rb").read()).hexdigest()
    if h != WEIGHTS_SHA256:
        raise RuntimeError(f"weights sha256 {h} != pinned {WEIGHTS_SHA256}")
    model = torchvision.models.resnet50(weights=None)
    model.load_state_dict(load_file(WEIGHTS))
    return model.eval().to(memory_format=torch.channels_last)


def _encode_one(args):
    img, table, quality = args
    data = jpegq.encode(img, table=table, quality=quality)
    return len(data), img.size[0] * img.size[1] * 3, to_tensor(jpegq.decode(data))


@torch.inference_mode()
def score(model, images, table=None, quality=None, labels=None, batch=64, workers=8, pool=None):
    """Compress every image with one setting.

    Returns per-image predicted class, JPEG bytes, raw bytes, and the log-probability of the true class (None without labels).
    """
    own = pool is None
    pool = pool or ThreadPoolExecutor(workers)
    try:
        enc = list(pool.map(_encode_one, [(im, table, quality) for im in images]))
    finally:
        if own:
            pool.shutdown()
    preds, lps = [], []
    for i in range(0, len(enc), batch):
        x = torch.stack([e[2] for e in enc[i:i + batch]]).float().div_(255.0)
        x = ((x - MEAN) / STD).contiguous(memory_format=torch.channels_last)
        logp = torch.log_softmax(model(x), 1)
        preds.append(logp.argmax(1))
        if labels is not None:
            lps.append(logp[torch.arange(len(x)), torch.as_tensor(labels[i:i + batch])])
    pred = torch.cat(preds).numpy()
    lp = torch.cat(lps).numpy() if labels is not None else None
    return pred, np.array([e[0] for e in enc]), np.array([e[1] for e in enc]), lp
