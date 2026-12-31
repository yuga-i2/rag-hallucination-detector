from hd import config, db
from hd.data import build
from hd.metrics import best_threshold, prf
from hd.text import make_pairs, sentences, windows
from hd.train import sentence_examples
from hd.verdict import decide


def test_split_has_no_shared_passage():
    sources = [{"source_id": str(i), "task_type": "Summary", "source_info": f"text {i % 30}"}
               for i in range(40)]
    responses = [{"id": f"{i}-{j}", "source_id": str(i), "quality": "good", "response": "A.",
                  "labels": [], "split": "test" if i < 8 else "train"}
                 for i in range(40) for j in range(2)]
    splits = build(responses, sources)
    groups = [{r["group"] for r in splits[n]} for n in ("train", "val", "test")]
    assert all(groups)
    assert not (groups[0] & groups[1] or groups[0] & groups[2] or groups[1] & groups[2])
    assert splits == build(responses, sources)  # same seed, same split


def test_long_source_is_fully_windowed():
    words = [f"w{i}" for i in range(1000)]
    covered = set(" ".join(windows(" ".join(words))).split())
    assert covered == set(words)


def test_too_many_sentences_is_flagged():
    _, cut = make_pairs("source.", "Yes. " * (config.MAX_SENTENCES + 1))
    assert cut


def test_span_labels_reach_the_right_sentence():
    answer = "Paris is in France. It has 90 million people."
    start = answer.index("90")
    row = {"source": "Paris is in France.", "answer": answer,
           "spans": [(start, start + 2, "Evident Conflict")]}
    assert [label for _, _, label in sentence_examples([row])] == [1, 0]
    assert len(sentences("It costs 3.5 dollars.")) == 1


def test_metrics_threshold_and_confidence():
    assert prf([1, 1, 0], [1, 0, 0]) == {"precision": 1.0, "recall": 0.5, "f1": 2 / 3}
    assert 0.2 < best_threshold([1, 1, 0, 0], [0.1, 0.2, 0.8, 0.9]) < 0.8
    assert best_threshold(
        [1, 0, 0, 1, 1, 0, 1],
        [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7],
    ) == 0.55
    assert decide(0.9, 0.5)[0] == "Supported"
    assert decide(0.1, 0.5)[0] == "Not supported"


def test_sql(tmp_path, monkeypatch):
    monkeypatch.setenv("DB_PATH", str(tmp_path / "t.db"))
    db.init()
    hostile = "x'); DROP TABLE verdicts;--"
    db.save_check(10, 5, "Supported", 0.9, 0.8, hostile, 12.0, False)
    db.save_eval("a", "test", 3, False, 0, {"f1": 0.4})
    db.save_eval("b", "test", 3, False, 0, {"f1": 0.6})
    assert db.query("by_model")[0]["model_version"] == hostile
    assert db.query("recent", (5,))[0]["rolling_ms"] == 12.0
    ranks = {r["model_version"]: r["position"] for r in db.query("leaderboard", ("f1", 0))}
    assert ranks == {"b": 1, "a": 2}
