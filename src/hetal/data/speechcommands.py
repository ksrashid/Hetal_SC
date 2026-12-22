from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
import torchaudio
from tqdm import tqdm
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2Model

file_dir = Path(__file__).resolve().parent
device = torch.device("cuda:0") if torch.cuda.is_available() else torch.device("cpu")

KEYWORDS = ["yes", "no", "up", "down", "left", "right", "on", "off", "stop", "go"]
LABEL_TO_IDX = {k: i for i, k in enumerate(KEYWORDS)}
SR = 16000
MAX_PER_SPLIT = {"training": 1000, "validation":200, "testing": 200}  # small for PoC
# MAX_PER_SPLIT = {"training": 1000, "validation": 150, "testing": 250}  # small for PoC


def load_split(dataset, limit):
    per_class = limit // len(KEYWORDS)
    counts = {k: 0 for k in KEYWORDS}
    items = []
    for i in range(len(dataset)):
        label = Path(dataset._walker[i]).parent.name
        if label in LABEL_TO_IDX and counts[label] < per_class:
            items.append(i)
            counts[label] += 1
        if len(items) >= per_class * len(KEYWORDS):
            break
    return items
# def load_split(dataset, limit):
#     items = []
#     for i in range(len(dataset)):
#         path = dataset._walker[i]
#         label = Path(path).parent.name
#         if label in LABEL_TO_IDX:
#             items.append(i)
#         if len(items) >= limit:
#             break
#     return items


if __name__ == "__main__":
    data_dir = file_dir / "speechcommands"        # output .npy files
    data_dir.mkdir(parents=True, exist_ok=True)
    raw_dir = file_dir / "speechcommands_raw"     # downloaded audio
    raw_dir.mkdir(exist_ok=True)

    extractor = Wav2Vec2FeatureExtractor.from_pretrained("facebook/wav2vec2-base")
    model = Wav2Vec2Model.from_pretrained("facebook/wav2vec2-base").to(device).eval()

    for split, out_name in [("training", "train"), ("validation", "val"), ("testing", "test")]:
        ds = torchaudio.datasets.SPEECHCOMMANDS(str(raw_dir), download=True, subset=split)
        idxs = load_split(ds, MAX_PER_SPLIT[split])

        features, labels = [], []
        for i in tqdm(idxs, desc=split):
            wave, sr, label, *_ = ds[i]
            wave = wave.squeeze(0)
            if sr != SR:
                wave = torchaudio.functional.resample(wave, sr, SR)
            wave = F.pad(wave, (0, max(0, SR - len(wave))))[:SR]  # exactly 1 second

            inputs = extractor(wave.numpy(), sampling_rate=SR, return_tensors="pt")
            with torch.no_grad():
                out = model(inputs["input_values"].to(device))
            feat = out.last_hidden_state.mean(dim=1)[0].cpu().numpy()  # mean-pool over time

            features.append(feat)
            labels.append(LABEL_TO_IDX[label])

        np.save(data_dir / f"features_{out_name}.npy", np.array(features))
        np.save(data_dir / f"labels_{out_name}.npy", np.array(labels))
        print(split, np.array(features).shape)
