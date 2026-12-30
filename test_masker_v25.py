
import unittest

from test_masker_v19 import TestMaskerV19
from test_masker_v20 import TestMaskerV20
from test_masker_v21 import TestMaskerV21
from test_masker_v22 import TestMaskerV22
from test_masker_v23 import TestMaskerV23
from test_masker_v24 import TestMaskerV24


if __name__ == "__main__":

    suite = unittest.TestSuite()

    test_classes = [
        TestMaskerV19,
        TestMaskerV20,
        TestMaskerV21,
        TestMaskerV22,
        TestMaskerV23,
        TestMaskerV24
    ]

    loader = unittest.TestLoader()

    for test_class in test_classes:
        suite.addTests(loader.loadTestsFromTestCase(test_class))

    runner = unittest.TextTestRunner(verbosity=2)

    result = runner.run(suite)

    print("\n========== V25 FINAL SUMMARY ==========")
    print("Total tests:", result.testsRun)
    print("Failures:", len(result.failures))
    print("Errors:", len(result.errors))

    if result.wasSuccessful():
        print("STATUS: ALL TESTS PASSED")
    else:
        print("STATUS: TESTS FAILED")

