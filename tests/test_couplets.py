import pandas as pd
import pytest

from poetry_mining.couplets import (
    altered_copies,
    count_altered_couplets,
    count_poem_pairs,
    count_poet_pairs,
    couplet_keys,
    find_shared_couplets,
    group_poems,
    most_similar_poems,
    near_copies,
)

# Four couplets of at least 20 letters.
A = ("گلستان باران", "بهاران خندان")
B = ("شبستان هجران", "زمستان سوزان")
C = ("نگارستان دلم", "چراغستان شبم")
D = ("کبوتران پرواز", "قناریان آواز")


def poem(*couplets):
    return "\n".join(line for couplet in couplets for line in couplet)


@pytest.fixture
def poems():
    return pd.DataFrame(
        {
            "poem_id": [1, 2, 3, 4, 5],
            "text_clean": [poem(A, B), poem(B, C), poem(C, D), poem(A, B), poem(("گل", "دل"))],
        }
    )


def make_pairs(*pairs):
    return pd.DataFrame(pairs, columns=["poem_a", "poem_b"])


def test_couplet_keys_ignore_spaces_short_couplets_and_a_last_single_line():
    text = "گلستان باران\nبهاران خندان\nگل\nدل\nشبستان هجران زمستان سوزان"
    assert couplet_keys(text) == {"گلستانبارانبهارانخندان"}
    assert couplet_keys("") == set()


def test_couplets_are_pairs_of_lines_from_the_start():
    shifted = "\n".join([B[0], *A, B[1]])
    assert not couplet_keys(shifted) & couplet_keys(poem(A))


def test_length_limit_is_20_letters():
    assert couplet_keys("ا" * 10 + "\n" + "ب" * 10)
    assert not couplet_keys("ا" * 10 + "\n" + "ب" * 9)


def test_shared_couplets_and_pairs_of_poems(poems):
    shared = find_shared_couplets(poems)
    assert sorted(shared.values()) == [[1, 2, 4], [1, 4], [2, 3]]
    pairs = count_poem_pairs(shared)
    assert pairs.values.tolist() == [[1, 2, 1], [1, 4, 2], [2, 3, 1], [2, 4, 1]]


def test_a_couplet_repeated_in_one_poem_is_not_shared():
    poems = pd.DataFrame({"poem_id": [1, 2], "text_clean": [poem(A, A), poem(B)]})
    assert find_shared_couplets(poems) == {}
    assert count_poem_pairs({}).empty


def test_pairs_of_poets_include_a_poet_with_themselves():
    shared = {"x": [1, 2], "y": [1, 2, 3], "z": [1, 3]}
    table = count_poet_pairs(shared, {1: "hafez", 2: "hafez", 3: "attar"})
    assert table.values.tolist() == [["attar", "hafez", 2], ["hafez", "hafez", 2]]


def test_groups_follow_chains_and_cover_every_poem():
    groups = group_poems([5, 4, 3, 2, 1], make_pairs((1, 2), (2, 3)))
    assert groups["poem_id"].tolist() == [1, 2, 3, 4, 5]
    assert groups["group_id"].tolist() == [1, 1, 1, 4, 5]


def test_groups_without_pairs():
    assert group_poems([7, 3], make_pairs())["group_id"].tolist() == [3, 7]


def test_groups_reject_repeated_and_unknown_poems():
    with pytest.raises(ValueError, match="once"):
        group_poems([1, 1], make_pairs())
    with pytest.raises(ValueError, match="not in poem_ids"):
        group_poems([1, 2], make_pairs((1, 9)))


def test_most_similar_poem_is_from_another_group():
    poems = pd.DataFrame(
        {
            "poem_id": [10, 20, 30, 40],
            "text_clean": ["گل و باغ", "گل و باغ", "گل و باغ\nدل", "دل شب"],
        }
    )
    groups = group_poems(poems["poem_id"], make_pairs((10, 20)))
    for block_size in (1, 3, 500):
        similar = most_similar_poems(poems, groups, block_size=block_size).set_index("poem_id")
        assert similar["similar_poem_id"].to_dict() == {10: 30, 20: 30, 30: 10, 40: 30}
        assert similar["similarity"].between(0, 1).all()
        assert similar.loc[10, "similarity"] > 0.8


def test_near_copies_keep_each_pair_once():
    similar = pd.DataFrame(
        {
            "poem_id": [1, 2, 3, 4],
            "similar_poem_id": [2, 1, 1, 3],
            "similarity": [0.9, 0.9, 0.7, 0.5],
        }
    )
    pairs = near_copies(similar, 0.7)
    assert pairs[["poem_a", "poem_b"]].values.tolist() == [[1, 2], [1, 3]]
    assert near_copies(similar, 0.95).empty


# A and B with one letter changed in each couplet.
A2 = ("گلستان یاران", "بهاران خندان")
B2 = ("شبستان هجران", "زمستان شوزان")


def test_count_altered_couplets():
    assert count_altered_couplets(poem(A, B, C), poem(D, B2, A2)) == 2
    assert count_altered_couplets(poem(A, B), poem(A, B)) == 2
    assert count_altered_couplets(poem(A, B), poem(C, D)) == 0
    assert count_altered_couplets("", poem(A)) == 0


def test_count_altered_couplets_counts_each_couplet_once():
    assert count_altered_couplets(poem(A), poem(A, A2)) == 1
    assert count_altered_couplets(poem(A, A2), poem(A)) == 1


def test_couplets_with_one_half_line_in_common_are_not_alike():
    assert count_altered_couplets(poem((A[0], C[1])), poem(A)) == 0


def make_groups(**group_of):
    return pd.DataFrame(
        {"poem_id": [1, 2, 3], "group_id": [group_of.get(f"p{i}", i) for i in (1, 2, 3)]}
    )


@pytest.fixture
def versions():
    # 1 and 2 are versions of one poem, 3 reuses a single couplet.
    texts = [poem(A, B, C), poem(A2, B2, D), poem(A2, D)]
    return pd.DataFrame({"poem_id": [1, 2, 3], "text_clean": texts})


def test_altered_copies_need_the_minimum_number_of_couplets(versions):
    versions.loc[2, "text_clean"] = poem(A2)
    found = altered_copies(versions, make_groups(), make_pairs(), minimum=2)
    assert found.to_numpy().tolist() == [[1, 2, 2]]
    found = altered_copies(versions, make_groups(), make_pairs(), minimum=1)
    assert found.to_numpy().tolist() == [[1, 2, 2], [1, 3, 1], [2, 3, 1]]


def test_altered_copies_skip_poems_of_one_group(versions):
    assert altered_copies(versions, make_groups(p2=1), make_pairs(), minimum=2)[
        ["poem_a", "poem_b"]
    ].to_numpy().tolist() == [[2, 3]]


def test_altered_copies_of_unrelated_poems_are_an_empty_table():
    poems = pd.DataFrame({"poem_id": [1, 2, 3], "text_clean": [poem(A), poem(C), poem(D)]})
    found = altered_copies(poems, make_groups(), make_pairs(), minimum=1)
    assert found.empty and list(found.columns) == ["poem_a", "poem_b", "couplets"]


def test_altered_copies_compare_similar_poems_without_a_common_half_line():
    texts = [
        poem(("گلستان باران", "بهاران خندان"), ("شبستان هجران", "زمستان سوزان")),
        poem(("گلستان یاران", "بهاران خندام"), ("شبستان هجرام", "زمستان شوزان")),
        poem(C),
    ]
    poems = pd.DataFrame({"poem_id": [1, 2, 3], "text_clean": texts})
    assert altered_copies(poems, make_groups(), make_pairs(), minimum=2).empty
    found = altered_copies(poems, make_groups(), make_pairs((1, 2), (1, 3)), minimum=2)
    assert found.to_numpy().tolist() == [[1, 2, 2]]
