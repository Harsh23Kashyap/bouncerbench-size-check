"""Fixed split of the 642 output tasks into a development slice and a held-out evaluation cohort."""
import hashlib

DEV_MODULUS = 5


def is_dev(instance_id):
    """About one task in five, chosen by a hash of the instance id so the rule needs no seed and no labels."""
    return int(hashlib.sha256(instance_id.encode()).hexdigest()[:8], 16) % DEV_MODULUS == 0


def split(tasks):
    dev = [t for t in tasks if is_dev(t["instance_id"])]
    held_out = [t for t in tasks if not is_dev(t["instance_id"])]
    return dev, held_out
