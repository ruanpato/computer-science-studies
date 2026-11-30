"""Unit tests of the configuration: sizes, the shape of the cache and the split of an address."""

import unittest

from cachesim import CacheConfig, ConfigError, format_size, parse_size


class SizeTest(unittest.TestCase):
    def test_reads_bytes_and_binary_units(self):
        self.assertEqual(parse_size("64"), 64)
        self.assertEqual(parse_size("64B"), 64)
        self.assertEqual(parse_size("4K"), 4096)
        self.assertEqual(parse_size("4 KiB"), 4096)
        self.assertEqual(parse_size("1MiB"), 1 << 20)
        self.assertEqual(parse_size("4GiB"), 1 << 32)

    def test_rejects_what_is_not_a_size(self):
        for text in ("", "KiB", "12 parsecs", "-4", "0x10"):
            with self.subTest(text=text), self.assertRaises(ConfigError):
                parse_size(text)

    def test_writes_the_largest_unit_that_divides(self):
        self.assertEqual(format_size(1024), "1 KiB")
        self.assertEqual(format_size(48), "48 B")
        self.assertEqual(format_size(1536), "1536 B")
        self.assertEqual(format_size(1 << 32), "4 GiB")


class ShapeTest(unittest.TestCase):
    def test_a_set_associative_cache(self):
        config = CacheConfig.build(cache_size=1024, block_size=16, ways=4)
        self.assertEqual((config.lines, config.sets, config.ways), (64, 16, 4))
        self.assertEqual(config.mapping, "set-associative")
        self.assertEqual((config.tag_bits, config.index_bits, config.offset_bits), (24, 4, 4))

    def test_a_direct_mapped_cache_has_one_way(self):
        config = CacheConfig.build(cache_size=256, block_size=16, mapping="direct")
        self.assertEqual((config.sets, config.ways, config.mapping), (16, 1, "direct"))

    def test_a_fully_associative_cache_has_one_set(self):
        config = CacheConfig.build(cache_size=256, block_size=16, mapping="fully-associative")
        self.assertEqual((config.sets, config.ways, config.index_bits), (1, 16, 0))
        self.assertEqual(config.mapping, "fully-associative")

    def test_the_number_of_ways_alone_gives_the_mapping(self):
        self.assertEqual(CacheConfig.build(cache_size=64, ways=1).mapping, "direct")
        self.assertEqual(CacheConfig.build(cache_size=64, ways=4).mapping, "fully-associative")
        self.assertEqual(CacheConfig.build(cache_size=64, ways=2).mapping, "set-associative")

    def test_three_lines_can_be_fully_associative(self):
        config = CacheConfig.build(cache_size=48, block_size=16, mapping="fully-associative")
        self.assertEqual((config.sets, config.ways), (1, 3))

    def test_write_allocate_follows_the_write_policy_unless_given(self):
        self.assertTrue(CacheConfig.build(write_policy="write-back").write_allocate)
        self.assertFalse(CacheConfig.build(write_policy="write-through").write_allocate)
        config = CacheConfig.build(write_policy="write-through", write_allocate=True)
        self.assertTrue(config.write_allocate)

    def test_rejects_shapes_that_cannot_be_built(self):
        cases = [
            {"block_size": 12},
            {"cache_size": 100},
            {"cache_size": 48, "ways": 1},  # three sets
            {"cache_size": 64, "ways": 3},
            {"mapping": "direct", "ways": 2},
            {"mapping": "fully-associative", "ways": 2},
            {"mapping": "sideways"},
            {"replacement": "oldest-sock"},
            {"write_policy": "write-sometimes"},
            {"memory_size": 1000},
            {"cache_size": 1024, "memory_size": 64},
        ]
        for options in cases:
            with self.subTest(**options), self.assertRaises(ConfigError):
                CacheConfig.build(**options)


class SplitTest(unittest.TestCase):
    def test_splits_an_address_into_tag_index_and_offset(self):
        config = CacheConfig.build(cache_size=1024, block_size=32, ways=2)  # 16 sets
        self.assertEqual(config.split(0x10010044), (0x80080, 2, 4))

    def test_the_block_address_puts_the_fields_back(self):
        config = CacheConfig.build(cache_size=512, block_size=16, ways=2)
        for address in (0, 0x1F, 0x10010044, 0x7FFFEFFC, 0xFFFFFFFF):
            tag, index, offset = config.split(address)
            self.assertEqual(config.block_address(tag, index) + offset, address)


if __name__ == "__main__":
    unittest.main()
