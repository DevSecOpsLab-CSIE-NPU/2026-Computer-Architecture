import tempfile
import unittest
from pathlib import Path

from gen_input import N, WEB_N, clz, generate


class GenerateInputTests(unittest.TestCase):
    def test_seeded_data_and_expected_values_are_reproducible(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            first = generate("1114405054", temp_dir)
            second = generate("1114405054", temp_dir)
            expected = Path(temp_dir, "expected_1114405054.txt").read_text(
                encoding="utf-8"
            ).splitlines()

        self.assertEqual(N, len(first))
        self.assertEqual(first, second)
        self.assertEqual(N + 1, len(expected))
        actual_expected = [int(line.split("\t")[1], 16) for line in expected[1:]]
        self.assertEqual([clz(value) for value in first], actual_expected)
        self.assertTrue(all(value in range(33) for value in actual_expected))
    def test_web_programs_use_the_32_word_prefix_and_only_swap_clz_body(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            words = generate("1114405054", temp_dir)
            baseline = Path(
                temp_dir, "baseline_webriscv_1114405054.txt"
            ).read_text(encoding="utf-8")
            accelerated = Path(
                temp_dir, "accelerated_webriscv_1114405054.txt"
            ).read_text(encoding="utf-8")

        baseline_prefix, baseline_body = baseline.split(
            "beq a0, zero, clz_zero\n", 1
        )
        accelerated_prefix, accelerated_body = accelerated.split(
            "clz a0, a0\n", 1
        )
        baseline_suffix = baseline_body.split("sw a0, 0(s1)\n", 1)[1]
        accelerated_suffix = accelerated_body.split("sw a0, 0(s1)\n", 1)[1]
        self.assertEqual(baseline_prefix, accelerated_prefix)
        self.assertEqual(baseline_suffix, accelerated_suffix)
        self.assertNotIn("ecall", baseline)
        self.assertNotIn("ecall", accelerated)
        self.assertEqual(1, accelerated.count("clz a0, a0"))
        web_words = [
            int(line.split()[1])
            for line in baseline.split(".data\n", 1)[1].split("out_buf:", 1)[0]
            .splitlines()[1:]
        ]
        self.assertEqual(WEB_N, len(web_words))
        self.assertEqual(words[:WEB_N], web_words)

    def test_ripes_program_covers_all_64_inputs_and_outputs(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            generate("1114405054", temp_dir)
            ripes = Path(
                temp_dir, "baseline_ripes_1114405054.s"
            ).read_text(encoding="utf-8")

        data, rest = ripes.split("out_buf:", 1)
        output, program = rest.split(".text\n", 1)
        self.assertEqual(N, sum(line.startswith(".word ") for line in data.splitlines()))
        self.assertEqual(N, sum(line.strip() == ".word 0" for line in output.splitlines()))
        self.assertIn("addi s2, zero, 64", program)
        self.assertTrue(program.rstrip().endswith("ecall"))


if __name__ == "__main__":
    unittest.main()
