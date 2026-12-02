"""Who gets a lock, who waits, and who waits for whom."""

import unittest

from transactions.locks import LockManager, Mode, Request, find_cycle

S, X = Mode.SHARED, Mode.EXCLUSIVE


class LocksTest(unittest.TestCase):
    def test_only_shared_locks_are_compatible(self):
        for held, asked, granted in [(S, S, True), (S, X, False), (X, S, False), (X, X, False)]:
            with self.subTest(held=held):
                locks = LockManager()
                self.assertTrue(locks.acquire("T1", "A", held))
                self.assertTrue(locks.acquire("T2", "A", asked) is granted)
                self.assertTrue(locks.acquire("T2", "B", asked))

    def test_who_has_a_lock_does_not_wait_for_itself(self):
        locks = LockManager()
        self.assertTrue(locks.acquire("T1", "A", S) and locks.acquire("T1", "A", S))
        self.assertTrue(locks.acquire("T1", "A", X) and locks.acquire("T1", "A", S))
        self.assertEqual(locks.locks["A"].holders, {"T1": X})

    def test_a_reader_does_not_pass_a_writer_that_waits(self):
        """Otherwise readers that keep coming would leave the writer waiting forever."""
        locks = LockManager()
        locks.acquire("T1", "A", S)
        self.assertTrue(not locks.acquire("T2", "A", X))
        self.assertTrue(not locks.acquire("T3", "A", S))
        self.assertEqual(locks.waits_for(), {"T2": ["T1"], "T3": ["T2"]})
        self.assertEqual(locks.release_all("T1"), [Request("T2", "A", X)])
        self.assertEqual(locks.release_all("T2"), [Request("T3", "A", S)])

    def test_readers_go_on_together(self):
        locks = LockManager()
        locks.acquire("T1", "A", X)
        for name in ("T2", "T3"):
            self.assertTrue(not locks.acquire(name, "A", S))
        self.assertTrue(not locks.acquire("T4", "A", X))
        self.assertEqual(locks.release_all("T1"), [Request("T2", "A", S), Request("T3", "A", S)])
        self.assertEqual(locks.waits_for(), {"T4": ["T2", "T3"]})

    def test_a_reader_that_wants_to_write_goes_first(self):
        locks = LockManager()
        locks.acquire("T1", "A", S)
        locks.acquire("T2", "A", S)
        self.assertTrue(not locks.acquire("T3", "A", X))
        self.assertTrue(not locks.acquire("T1", "A", X))
        self.assertEqual(locks.waits_for(), {"T1": ["T2"], "T3": ["T1", "T2"]})
        self.assertEqual(locks.release_all("T2"), [Request("T1", "A", X)])
        self.assertEqual(locks.release_all("T1"), [Request("T3", "A", X)])
        self.assertEqual(locks.release_all("T3"), [])
        self.assertEqual(locks.locks, {})

    def test_two_readers_that_want_to_write_wait_for_each_other(self):
        locks = LockManager()
        for name in ("T1", "T2"):
            locks.acquire(name, "A", S)
        self.assertTrue(not locks.acquire("T1", "A", X))
        self.assertTrue(find_cycle(locks.waits_for()) is None)
        self.assertTrue(not locks.acquire("T2", "A", X))
        self.assertEqual(sorted(find_cycle(locks.waits_for())), ["T1", "T2"])

    def test_who_gives_up_leaves_the_queues(self):
        locks = LockManager()
        locks.acquire("T1", "A", S)
        locks.acquire("T2", "A", X)
        locks.acquire("T3", "A", S)
        self.assertEqual(locks.release_all("T2"), [Request("T3", "A", S)])

    def test_cycles(self):
        self.assertTrue(find_cycle({}) is None)
        self.assertTrue(find_cycle({"T1": ["T2"], "T2": ["T3"], "T4": ["T2", "T3"]}) is None)
        self.assertEqual(find_cycle({"T1": ["T2"], "T2": ["T3"], "T3": ["T4", "T2"]}), ["T2", "T3"])
