"""A small, fictional access rule with executable examples."""
import unittest


def can_join(*, invited: bool) -> bool:
    return invited


class DriverAccess(unittest.TestCase):
    def test_driver_needs_invitation(self):
        self.assertFalse(can_join(invited=False))
        self.assertTrue(can_join(invited=True))


if __name__ == "__main__":
    unittest.main()
