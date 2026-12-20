from cohort import is_dev, split


def test_rule_is_deterministic_and_about_one_in_five():
    ids = [f"repo__repo-{i}" for i in range(5000)]
    share = sum(is_dev(i) for i in ids) / len(ids)
    assert 0.17 < share < 0.23
    assert [is_dev(i) for i in ids[:50]] == [is_dev(i) for i in ids[:50]]


def test_split_is_a_partition():
    tasks = [{"instance_id": f"x-{i}"} for i in range(300)]
    dev, held = split(tasks)
    assert len(dev) + len(held) == 300
    assert not {t["instance_id"] for t in dev} & {t["instance_id"] for t in held}
