"""Independent fixtures for bounded first-use checks and rollout."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from terminology import enforced, first_uses, student_text


class TerminologyTest(unittest.TestCase):
    def findings(self, *bodies):
        return first_uses([("标题", b, "") for b in bodies])

    def test_complete_then_short(self):
        r = self.findings("<p>广度优先搜索（Breadth-First Search, BFS）</p>", "<p>使用BFS</p>")
        self.assertEqual([(x["term"], x["page"], x["status"]) for x in r], [("BFS", 1, "pass")])

    def test_bad_first_use_not_repaired_later(self):
        for bad in ["BFS", "广度优先搜索（BFS）", "广度优先搜索（Depth-First Search, BFS）",
                    "广度优先搜索（Breadth-First Search, BFS)", "广度优先搜索（Breadth-First Search, </p><p>BFS）"]:
            with self.subTest(bad=bad):
                r = self.findings(bad, "广度优先搜索（Breadth-First Search, BFS）")
                self.assertEqual((r[0]["page"], r[0]["status"]), (1, "fail"))

    def test_hidden_definition_is_not_first_use(self):
        full = "广度优先搜索（Breadth-First Search, BFS）"
        for hidden in [f"<details><summary>答案</summary><p>{full}</p></details>",
                       f"<div hidden>{full}</div>", f"<span aria-hidden='true'>{full}</span>",
                       f"<details open class='teacher-note'><summary>教师</summary>{full}</details>",
                       f"<pre><code>{full}</code></pre>", f"<script>{full}</script>"]:
            with self.subTest(hidden=hidden):
                self.assertEqual(self.findings(hidden, "BFS")[0]["status"], "fail")

    def test_visible_summary_and_open_details(self):
        full = "人工智能（Artificial Intelligence, AI）"
        self.assertEqual(self.findings(f"<details><summary>{full}</summary>AI</details>")[0]["status"], "pass")
        self.assertEqual(self.findings(f"<details open><summary>说明</summary>{full}</details>")[0]["status"], "pass")

    def test_inline_markup_and_svg(self):
        r = self.findings("<p><strong>先入先出</strong>（First In, First Out, <em>FIFO</em>）</p>")
        self.assertEqual(r[0]["status"], "pass")
        self.assertEqual(self.findings("<svg><text>BFS</text></svg>")[0]["status"], "fail")

    def test_identifiers_attributes_and_code(self):
        self.assertEqual(self.findings("<p title='BFS'>C11 D021 S1 R2 RAID BFS_demo AI2</p><code>BFS</code>"), [])
        self.assertEqual(self.findings("<img alt='BFS'><p>人工智能（Artificial Intelligence, AI）</p>")[0]["term"], "AI")

    def test_title_precedes_body(self):
        r = first_uses([("BFS", "广度优先搜索（Breadth-First Search, BFS）", "")])
        self.assertEqual(r[0]["status"], "fail")

    def test_enforcement_scope(self):
        self.assertFalse(enforced("D020"))
        self.assertTrue(enforced("D021"))
        self.assertTrue(enforced("D022"))
        self.assertFalse(enforced("example"))
