import unittest
from workflow.adapters import lazy


class LazyTests(unittest.TestCase):
    def test_factory_runs_once_and_only_when_called(self):
        built = []
        fn = lazy(lambda: built.append(1) or (lambda x: x * 2))
        self.assertEqual(built, [])            # nothing built yet
        self.assertEqual(fn(2), 4)
        self.assertEqual(fn(3), 6)
        self.assertEqual(built, [1])           # built exactly once

    def test_failed_factory_is_retried_next_call(self):
        attempts = []

        def factory():
            attempts.append(1)
            if len(attempts) == 1:
                raise RuntimeError("csv missing")
            return lambda: "ok"
        fn = lazy(factory)
        with self.assertRaises(RuntimeError):
            fn()
        self.assertEqual(fn(), "ok")


if __name__ == "__main__":
    unittest.main()
