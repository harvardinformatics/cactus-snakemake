#############################################################################
# Tier-1 tests for the masking check that prep runs on input genomes
# (preplib.maskingStats and preplib.checkMasking).
#
# Fixtures (tracked, read-only):
#   tests/evolverMammals/evolverMammals-seq/simCow.chr6 - plain FASTA, partly lowercase
#   tests/yeast-minigraph/seq/S288C.fa.gz               - gzipped FASTA, no lowercase
# The expected counts were taken from the files with awk, independently of the code tested.
#############################################################################

import logging
import os

import lib.preplib as PREPLIB
from tests.helpers import MAMMALS_DIR, YEAST_DIR

COW = os.path.join(MAMMALS_DIR, "evolverMammals-seq", "simCow.chr6")
S288C = os.path.join(YEAST_DIR, "seq", "S288C.fa.gz")


def test_masking_stats_plain():
    stats = PREPLIB.maskingStats(COW)
    assert stats == {"bases": 602619, "softmasked_pct": round(100 * 32885 / 602619, 2), "n_pct": 0.0}


def test_masking_stats_gzipped():
    stats = PREPLIB.maskingStats(S288C)
    assert stats == {"bases": 12157149, "softmasked_pct": 0.0, "n_pct": round(100 * 17357 / 12157149, 2)}


def test_check_masking_warns_only_for_unmasked(caplog):
    with caplog.at_level(logging.WARNING, logger="cactuslib"):
        stats = PREPLIB.checkMasking({"simCow_chr6": COW, "S288C": S288C}, 30)

    assert set(stats) == {"simCow_chr6", "S288C"}
    warnings = [r.getMessage() for r in caplog.records if r.levelno == logging.WARNING]
    assert len(warnings) == 1
    assert "look unmasked: S288C." in warnings[0]
