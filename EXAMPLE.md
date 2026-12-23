# What should the forty-fifth test protect?

1. Open data/ledger.csv. Select task 153, old, arm P. The exception fix passes the regression test for re-raising an error. The missing recovery ID ends in test_interactively_defined_function.
2. In data/branch.csv select B and add. Adding only the class dispatch branch restores the round trip. The missing test is now test_pickle_reraise. The direct column records a separate user probe.
3. Select P and add in that same table. The two-line dispatch change now joins the exception fix. All 45 checks pass. The broader Q and PQ rows in the ledger cover the intervening source changes as a group.
4. Select M and remove. Removing dispatch deliberately breaks a feature at the landing. In data/protection.csv, masked gives the grade after removing the check from both sides of the comparison. Preserved gives the grade when the check remains a preservation requirement.
5. Open data/summary.csv. The old HP result tests the focal edit at the integration parent. The new P result uses the original base and the revised release. These answer different questions about benchmark design.

To try the two masking rules on a single recorded run, execute the following from the root.

    printf '%s\n' '["tests/cloudpickle_test.py::CloudPickleTest::test_interactively_defined_function"]' > mask.json
    python3 A510/score_mask.py A509/old/cloudpipe__cloudpickle-153.json A509/oldlog/153-P-1.log mask.json
