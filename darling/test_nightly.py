import unittest

from nightly import resolve


class NightlyTest(unittest.TestCase):
    prefix = "nightly/20261221/darling-20261221-a187a99405"
    sums = prefix + "-SHA256SUMS"
    host = prefix + "-host-x86_64.tar.xz"
    macho = prefix + "-macho.tar.xz"
    names = {sums, host, macho, "nightly/README.md",
             "nightly/20261220/darling-20261220-abcdef0-SHA256SUMS"}
    checks = "a" * 64 + "  " + host.split("/")[-1] + "\n" + "b" * 64 + "  " + macho.split("/")[-1]

    def test_newest(self):
        result = resolve(self.names, {self.sums: self.checks}.__getitem__)
        self.assertEqual(result["VERSION"], "20261221-a187a99405")
        self.assertEqual(result["DARLING_HOST_SHA256"], "a" * 64)
        self.assertEqual(result["DARLING_MACHO_SHA256"], "b" * 64)

    def test_invalid(self):
        for data in ("", self.checks[1:], self.checks + "\n" + self.checks):
            with self.assertRaises(ValueError):
                resolve(self.names, lambda _: data)
        with self.assertRaises(ValueError):
            resolve(self.names - {self.host}, lambda _: self.checks)
