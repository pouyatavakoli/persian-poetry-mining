"""Find poems that share couplets, so that copies never end up in both training and test data."""

from collections import Counter, defaultdict
from collections.abc import Iterable
from concurrent.futures import ThreadPoolExecutor
from difflib import SequenceMatcher
from itertools import combinations, combinations_with_replacement

import numpy as np
import pandas as pd
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.feature_extraction.text import TfidfVectorizer

MIN_LETTERS = 20
MIN_HALF_LINE_LETTERS = 10
ALMOST_ALIKE = 0.8


def couplet_keys(text: str) -> set[str]:
    """Return every couplet of a cleaned poem as one string without spaces.

    Couplet i is lines 2i and 2i+1. Couplets with fewer than 20 letters, and a last line without a
    partner, are left out.
    """
    lines = text.replace(" ", "").split("\n")
    couplets = {first + second for first, second in zip(lines[::2], lines[1::2])}
    return {couplet for couplet in couplets if len(couplet) >= MIN_LETTERS}


def find_shared_couplets(poems: pd.DataFrame) -> dict[str, list[int]]:
    """Return the poem_ids of every couplet that occurs in more than one poem."""
    poems_of = defaultdict(list)
    for poem_id, text in zip(poems["poem_id"], poems["text_clean"]):
        for couplet in couplet_keys(text):
            poems_of[couplet].append(poem_id)
    return {couplet: sorted(ids) for couplet, ids in poems_of.items() if len(ids) > 1}


def count_poem_pairs(shared: dict[str, list[int]]) -> pd.DataFrame:
    """Return poem_a, poem_b and the number of couplets they share, with poem_a < poem_b."""
    counts = Counter(pair for ids in shared.values() for pair in combinations(ids, 2))
    rows = [(a, b, couplets) for (a, b), couplets in sorted(counts.items())]
    return pd.DataFrame(rows, columns=["poem_a", "poem_b", "couplets"], dtype="int64")


def count_poet_pairs(shared: dict[str, list[int]], poet_of: dict[int, str]) -> pd.DataFrame:
    """Return the number of different couplets that each pair of poets shares.

    A poet is paired with themselves if a couplet occurs in two of their own poems.
    """
    counts = Counter()
    for ids in shared.values():
        poems_by = Counter(poet_of[poem_id] for poem_id in ids)
        for pair in combinations_with_replacement(sorted(poems_by), 2):
            if pair[0] != pair[1] or poems_by[pair[0]] > 1:
                counts[pair] += 1
    rows = [(a, b, n) for (a, b), n in counts.items()]
    table = pd.DataFrame(rows, columns=["poet_a", "poet_b", "couplets"])
    return table.sort_values(
        ["couplets", "poet_a", "poet_b"], ascending=[False, True, True], ignore_index=True
    )


def group_poems(poem_ids: Iterable[int], pairs: pd.DataFrame) -> pd.DataFrame:
    """Give every poem a group_id. Poems connected by pairs, directly or not, share one.

    The group_id is the smallest poem_id of the group, so it does not depend on the order.
    """
    ids = pd.Index(sorted(poem_ids), name="poem_id")
    if ids.has_duplicates:
        raise ValueError("Every poem_id must occur once.")
    rows, columns = ids.get_indexer(pairs["poem_a"]), ids.get_indexer(pairs["poem_b"])
    if (rows < 0).any() or (columns < 0).any():
        raise ValueError("A pair names a poem that is not in poem_ids.")
    links = coo_matrix((np.ones(len(pairs)), (rows, columns)), shape=(len(ids), len(ids)))
    _, labels = connected_components(links, directed=False)
    groups = ids.to_frame(index=False)
    groups["group_id"] = groups.groupby(labels)["poem_id"].transform("min")
    return groups


def most_similar_poems(
    poems: pd.DataFrame, groups: pd.DataFrame, block_size: int = 500, workers: int = 4
) -> pd.DataFrame:
    """Return, for each poem, the most similar poem of another group and their similarity.

    Similarity is the cosine of TF-IDF vectors of words, for words in at least two poems. Poems
    that share no such word with another group are left out. Each worker needs about 400 MB with
    50,000 poems.
    """
    vectorizer = TfidfVectorizer(
        min_df=2,
        sublinear_tf=True,
        # The default pattern would drop words of one letter, such as "و".
        tokenizer=str.split,
        token_pattern=None,
        lowercase=False,
        dtype=np.float32,
    )
    vectors = vectorizer.fit_transform(poems["text_clean"])
    by_word = vectors.T.tocsr()
    ids = poems["poem_id"].to_numpy()
    group = poems["poem_id"].map(groups.set_index("poem_id")["group_id"]).to_numpy()

    def search(start: int) -> list[tuple[int, int, float]]:
        similarity = vectors[start : start + block_size] @ by_word
        found = []
        for row in range(similarity.shape[0]):
            part = slice(similarity.indptr[row], similarity.indptr[row + 1])
            others, values = similarity.indices[part], similarity.data[part]
            other_group = group[others] != group[start + row]
            others, values = others[other_group], values[other_group]
            if len(values):
                # Ties go to the smallest poem_id, whatever order the product is in.
                best = others[values == values.max()]
                found.append((ids[start + row], ids[best].min(), float(values.max())))
        return found

    with ThreadPoolExecutor(workers) as pool:
        blocks = list(pool.map(search, range(0, len(ids), block_size)))
    rows = [row for block in blocks for row in block]
    return pd.DataFrame(rows, columns=["poem_id", "similar_poem_id", "similarity"])


def near_copies(similar: pd.DataFrame, minimum: float) -> pd.DataFrame:
    """Return poem_a, poem_b and similarity of the pairs from minimum, each pair once."""
    close = similar[similar["similarity"] >= minimum]
    ends = np.sort(close[["poem_id", "similar_poem_id"]].to_numpy(dtype="int64"), axis=1)
    pairs = pd.DataFrame(ends, columns=["poem_a", "poem_b"])
    pairs["similarity"] = close["similarity"].to_numpy()
    pairs = pairs.sort_values(["poem_a", "poem_b", "similarity"], ascending=[True, True, False])
    return pairs.drop_duplicates(["poem_a", "poem_b"], ignore_index=True)


def count_altered_couplets(text_a: str, text_b: str) -> int:
    """Return how many couplets of the first poem are almost alike to one of the second.

    Two couplets are almost alike if at least 80% of their letters match, in the same order.
    """
    matcher = SequenceMatcher(autojunk=False)
    unmatched = couplet_keys(text_a)
    found = 0
    for other in sorted(couplet_keys(text_b)):
        matcher.set_seq2(other)
        for couplet in sorted(unmatched):
            matcher.set_seq1(couplet)
            # The quick ratios are upper limits, so most couplets need no full comparison.
            if (
                matcher.real_quick_ratio() >= ALMOST_ALIKE
                and matcher.quick_ratio() >= ALMOST_ALIKE
                and matcher.ratio() >= ALMOST_ALIKE
            ):
                unmatched.remove(couplet)
                found += 1
                break
    return found


def altered_copies(
    poems: pd.DataFrame, groups: pd.DataFrame, similar: pd.DataFrame, minimum: int
) -> pd.DataFrame:
    """Return poem_a, poem_b and couplets of pairs with at least that many altered couplets.

    Comparing all pairs would take too long. Only poems of different groups are compared that share
    an identical half-line of 10 letters or more, or that are a pair (poem_a, poem_b) in similar.
    """
    text_of = dict(zip(poems["poem_id"], poems["text_clean"]))
    group_of = dict(zip(groups["poem_id"], groups["group_id"]))
    poems_of = defaultdict(set)
    for poem_id, text in text_of.items():
        for line in text.replace(" ", "").split("\n"):
            if len(line) >= MIN_HALF_LINE_LETTERS:
                poems_of[line].add(poem_id)
    pairs = set(zip(similar["poem_a"], similar["poem_b"]))
    for ids in poems_of.values():
        pairs.update(combinations(sorted(ids), 2))
    counts = [
        (a, b, count_altered_couplets(text_of[a], text_of[b]))
        for a, b in sorted(pairs)
        if group_of[a] != group_of[b]
    ]
    rows = [row for row in counts if row[2] >= minimum]
    return pd.DataFrame(rows, columns=["poem_a", "poem_b", "couplets"], dtype="int64")
