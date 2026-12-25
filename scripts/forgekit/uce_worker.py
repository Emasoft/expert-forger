"""Runs in the environment that `expert-forge setup-concepts` makes, never in the Python of the forger: it needs numpy, onnxruntime and tokenizers.

Reads one JSON object from standard input: {"home": folder of the model, "cache": folder of the results, "texts": {key: text}, "queries": [text], "top": number}.
Encodes each text once and keeps the result under its key, then ranks the texts against each query. Writes a JSON list with one answer for each.
"""
import glob
import json
import os
import struct
import sys
import time

import numpy as np

PROMPT = "title: none | text: "
HOLD = (258880, 258884, 258881)  # signs that stand for pictures and sound; the published model reads them as padding
CUT = 0.92278  # the published cutoff: a concept with a higher score is present
MOST = 128  # concepts for each text, ranked before the cutoff, as published
SHARD = 128  # texts between two saves: whoever stops the run loses no more than these
NEAR = 0.97  # cosine from which a text counts as another version of one that is listed already


class Encoder:
    def __init__(self, home):
        import onnxruntime
        from tokenizers import Tokenizer
        self.words = Tokenizer.from_file(os.path.join(home, "tokenizer.json"))
        self.pad = self.words.token_to_id("<pad>") or 0
        self.words.enable_truncation(2048)
        self.words.enable_padding(pad_id=self.pad, pad_token="<pad>")
        self.run = onnxruntime.InferenceSession(os.path.join(home, "model.onnx"), providers=["CPUExecutionProvider"])
        # The graph also takes pictures and sound, and wants empty arrays without them.
        self.media = {i.name: np.zeros((0, int(i.shape[1])), np.float32) for i in self.run.get_inputs() if i.name.endswith("_features")}
        path = os.path.join(home, "encoder.safetensors")
        with open(path, "rb") as f:
            size = struct.unpack("<Q", f.read(8))[0]
            head = json.loads(f.read(size))
        raw = np.memmap(path, mode="r", offset=8 + size)
        self.weight, self.bias = (np.frombuffer(raw[slice(*head[k]["data_offsets"])], "<f4").reshape(head[k]["shape"]) for k in ("weight", "bias"))

    def embed(self, texts):
        found = self.words.encode_batch([PROMPT + t for t in texts])
        ids, mask = (np.asarray([getattr(f, name) for f in found], np.int64) for name in ("ids", "attention_mask"))
        ids[np.isin(ids, HOLD)] = self.pad
        out = self.run.run(["sentence_embedding"], {"input_ids": ids, "attention_mask": mask, **self.media})[0].astype(np.float32)
        return out / np.linalg.norm(out, axis=1, keepdims=True)

    def concepts(self, vectors):
        """(ids, scores) of the concepts that are present, strongest first; -1 where there is none."""
        logits = vectors @ self.weight.T + self.bias
        ids = np.argpartition(logits, -MOST, axis=1)[:, -MOST:]
        order = np.argsort(-np.take_along_axis(logits, ids, 1), axis=1)
        ids = np.take_along_axis(ids, order, 1)
        score = 1 / (1 + np.exp(-np.clip(np.take_along_axis(logits, ids, 1), -60, 60)))
        return np.where(score > CUT, ids, -1).astype(np.int32), score.astype(np.float32)


def load(cache):
    """{key: (vector, concept ids, scores)} of all texts encoded so far."""
    out = {}
    for path in glob.glob(os.path.join(glob.escape(cache), "*.npz")):
        if path.endswith(".part.npz"):  # another run is writing it, or was stopped
            continue
        with np.load(path, allow_pickle=False) as f:
            keys, vectors, ids, score = f["key"], f["emb"], f["ids"], f["score"]
        out.update({str(k): (vectors[n], ids[n], score[n]) for n, k in enumerate(keys)})
    return out


def encode(cache, texts, model):
    os.makedirs(cache, exist_ok=True)
    todo, began = sorted(texts, key=lambda k: len(texts[k])), time.monotonic()  # texts of one length together, so that little is padded
    for a in range(0, len(todo), SHARD):
        part = todo[a:a + SHARD]
        vectors = np.concatenate([model.embed([texts[k] for k in part[b:b + 16]]) for b in range(0, len(part), 16)])
        ids, score = model.concepts(vectors)
        path = os.path.join(cache, part[0])
        np.savez(f"{path}.{os.getpid()}.part.npz", key=np.array(part), emb=vectors.astype(np.float16), ids=ids, score=score.astype(np.float16))
        os.replace(f"{path}.{os.getpid()}.part.npz", f"{path}.npz")
        with open(os.path.join(cache, "keys.txt"), "a", encoding="utf-8") as f:  # for the forger, which cannot read arrays
            f.write("\n".join(part) + "\n")
        done, spent = a + len(part), time.monotonic() - began
        print(f"encoded {done} of {len(todo)}, about {spent / done * (len(todo) - done) / 60:.0f} minutes left", file=sys.stderr, flush=True)


def rank(home, cache, keys, queries, top, model):
    """One answer for each query. To start the model takes longer than a query, so ask all at once."""
    known = load(cache)
    keys = [k for k in keys if k in known]
    with open(os.path.join(home, "labels.json"), encoding="utf-8") as f:
        labels = json.load(f)
    vectors = np.stack([known[k][0] for k in keys]).astype(np.float32) if keys else None
    if keys:
        vectors /= np.linalg.norm(vectors, axis=1, keepdims=True)
    ids = np.stack([known[k][1] for k in keys]) if keys else None
    return [answer(model.embed([q]), keys, vectors, ids, labels, top, model) for q in queries]


def answer(q, keys, vectors, ids, labels, top, model):
    asked, weight = (x[0] for x in model.concepts(q))
    asked = {int(c): float(w) for c, w in zip(asked, weight) if c >= 0 and labels[c][1] == "semantic"}
    if not keys:
        return {"query": [labels[c][0] for c in asked], "hits": []}
    # The concepts that few skills have say most about a field, so they are named first. They give the reason and not the order: in a trial with
    # eight questions the likeness of the vectors alone put 54 fitting skills among 80, concepts alone 35, and mixtures of both 40 to 54 (TRDD-YN8IX5RQ).
    worth = {c: w * float(np.log((1 + len(keys)) / (1 + (ids == c).any(axis=1).sum()))) for c, w in asked.items()}
    score = vectors @ q[0]
    hits, taken = [], []
    for n in np.argsort(-score, kind="stable"):
        twin = next((h for h, m in zip(hits, taken) if float(vectors[n] @ vectors[m]) >= NEAR), None)
        if twin:
            twin["near"].append(keys[n])
            continue
        if len(hits) == top:
            break
        taken.append(n)
        hits.append({"key": keys[n], "score": round(float(score[n]), 4), "near": [],
                     "concepts": [labels[c][0] for c in sorted(worth, key=worth.get, reverse=True) if c in ids[n]],
                     "about": [labels[c][0] for c in ids[n] if c >= 0 and labels[c][1] == "semantic"][:6]})
    return {"query": [labels[c][0] for c in sorted(worth, key=worth.get, reverse=True)], "hits": hits}


def main():
    job = json.load(sys.stdin)
    home, cache, texts = job["home"], job["cache"], job["texts"]
    model, known = Encoder(home), load(cache)
    encode(cache, {k: t for k, t in texts.items() if k not in known}, model)
    print(json.dumps(rank(home, cache, list(texts), job["queries"], job["top"], model) if job["queries"] else []))


if __name__ == "__main__":
    main()
