"""Bounded, first-use terminology checks for student-facing static slide text.

Registry entries are authoritative for this check only. Unknown abbreviations,
dynamic JS states, CSS-only visibility and semantic terminology need review.
"""
import argparse
import json
import re
from html.parser import HTMLParser

TERMS = {
    "BFS": ("广度优先搜索", "Breadth-First Search"),
    "FIFO": ("先入先出", "First In, First Out"),
    "AI": ("人工智能", "Artificial Intelligence"),
}
# Use ASCII identifier boundaries so adjacent Chinese characters are accepted.
TOKEN = re.compile(r"(?<![A-Za-z0-9_])(" + "|".join(map(re.escape, TERMS)) + r")(?![A-Za-z0-9_])")
VOID = frozenset("area base br col embed hr img input link meta param source track wbr".split())
BLOCK = frozenset("address article aside blockquote br dd details div dl dt figcaption figure footer form h1 h2 h3 h4 h5 h6 header hr li main nav ol p pre section summary svg table tbody td tfoot th thead tr ul text".split())


class StudentText(HTMLParser):
    """Keep inline markup continuous; separate blocks and skip non-student text."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.parts = []

    def visible(self):
        return not any(hidden for _, hidden, _ in self.stack)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = set((a.get("class") or "").split())
        own_hidden = (
            tag in {"pre", "code", "script", "style", "template", "noscript"}
            or "hidden" in a or a.get("aria-hidden") == "true"
            or "teacher-note" in classes or "teacher-notes" in classes
        )
        if tag in BLOCK:
            self.parts.append("\n")
        # Closed details show summary only. Other descendants are hidden.
        parent_closed = bool(self.stack and self.stack[-1][2])
        hidden = own_hidden or (parent_closed and tag != "summary")
        if tag not in VOID:
            self.stack.append((tag, hidden, tag == "details" and "open" not in a))

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if tag in BLOCK:
            self.parts.append("\n")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_data(self, data):
        if self.visible():
            # Direct text in closed details outside its summary is concealed.
            if not (self.stack and self.stack[-1][2]):
                self.parts.append(data)


def student_text(html):
    parser = StudentText()
    parser.feed(html)
    parser.close()
    return "".join(parser.parts)


def first_uses(slides):
    """Return one finding per registered abbreviation actually used.

    Require the complete canonical introduction at the first visible use, not
    on a later page or in a hidden definition. Do not bridge block boundaries.
    """
    seen, findings = set(), []
    for page, slide in enumerate(slides, 1):
        for field in slide[:2]:
            text = student_text(field)
            for m in TOKEN.finditer(text):
                key = m.group(1)
                if key in seen:
                    continue
                seen.add(key)
                zh, en = TERMS[key]
                canonical = f"{zh}（{en}, {key}）"
                prefix = canonical[:canonical.rfind(key)]
                # Ordinary wrapping whitespace may occur inside an HTML text node,
                # but separate block text cannot satisfy a single introduction.
                before = text[:m.start()]
                after = text[m.end():]
                good = before.endswith(prefix) and after.startswith("）")
                findings.append(dict(check="terminology-first-use/" + key,
                                     status="pass" if good else "fail",
                                     page=page, term=key,
                                     detail=f"page {page}: {'complete' if good else 'expected first use: ' + canonical}"))
    return findings


def enforced(deck_id):
    """New course decks from D021 onward; D001–D020 diagnostic only."""
    return bool(re.fullmatch(r"D\d{3,}", deck_id) and int(deck_id[1:]) >= 21)


def main(argv=None):
    from build import DECKS, load_deck
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--diagnose-legacy", action="store_true", required=True,
                        help="Report D001–D020 only; findings do not block old lessons")
    args = parser.parse_args(argv)
    result = []
    for deck in sorted(DECKS.iterdir()):
        if not (deck / "slides.py").is_file():
            continue
        mod = load_deck(deck)
        if re.fullmatch(r"D\d{3}", mod.DECK_ID) and 1 <= int(mod.DECK_ID[1:]) <= 20:
            result.append(dict(deck=deck.name, findings=first_uses(mod.SLIDES)))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
