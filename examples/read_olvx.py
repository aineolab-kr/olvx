#!/usr/bin/env python3
"""OLVX 문서를 마크다운으로 출력한다. 표준 라이브러리만 쓴다 (Python 3.9 이상).

    python3 read_olvx.py sample.olvx > sample.md
"""
import sys
import zipfile
import xml.etree.ElementTree as ET

MIMETYPE = b"application/vnd.olivepen.olvx+zip"
MAX_XML = 64 * 1024 * 1024  # 압축을 푼 본문의 한도
DC = "{http://purl.org/dc/elements/1.1/}"
INLINE = {"strong": "**", "em": "*", "s": "~~"}
CONTAINERS = ("div", "section", "aside", "figure")


class OlvxError(Exception):
    pass


def read_xml(archive, name):
    """항목 하나를 읽어 XML로 푼다. 너무 크거나 DOCTYPE이 있으면 거부한다."""
    try:
        with archive.open(name) as entry:
            data = entry.read(MAX_XML + 1)
    except KeyError:
        raise OlvxError(f"{name} 항목이 없습니다.") from None
    if len(data) > MAX_XML:
        raise OlvxError(f"{name} 항목이 너무 큽니다.")
    if b"<!DOCTYPE" in data:
        raise OlvxError("DOCTYPE이 있는 파일은 읽지 않습니다.")
    return ET.fromstring(data)


def read_olvx(path):
    """(제목, 본문의 body 요소)를 돌려준다."""
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        if "mimetype" not in names or archive.read("mimetype").strip() != MIMETYPE:
            raise OlvxError("OLVX 파일이 아닙니다.")
        if "META-INF/encryption.xml" in names:
            raise OlvxError("암호로 잠긴 문서입니다. OlivePen에서 열어 주세요.")
        title = read_xml(archive, "meta.xml").findtext(DC + "title") or ""
        body = read_xml(archive, "content.xhtml").find("{*}body")
        if body is None:
            raise OlvxError("본문이 없습니다.")
        return title, body


def tag(element):
    return element.tag.rsplit("}", 1)[-1]


class Markdown:
    def __init__(self):
        self.notes = []

    def inline(self, element):
        out = [element.text or ""]
        for child in element:
            name, kind = tag(child), child.get("class", "")
            if name == "br":
                out.append("\n")
            elif name == "img":
                out.append(f"![{child.get('alt', '')}]({child.get('src', '')})")
            elif kind == "olv-note":  # 각주와 미주
                self.notes.append(self.inline(child))
                out.append(f"[^{len(self.notes)}]")
            else:
                text = self.inline(child)
                if name == "a" and child.get("href"):
                    text = f"[{text}]({child.get('href')})"
                elif name in INLINE and text.strip():
                    text = INLINE[name] + text + INLINE[name]
                out.append(text)
            out.append(child.tail or "")
        return "".join(out)

    def table(self, element):
        rows = []
        for row in element.findall("{*}tr"):
            cells = []
            for cell in row:
                text = " ".join(self.blocks(cell)).replace("\n", " ").replace("|", "\\|")
                # 마크다운 표에는 병합이 없어 가로로 합친 칸은 빈 칸으로 채운다
                cells += [text] + [""] * (int(cell.get("colspan", "1")) - 1)
            rows.append(cells)
        if not rows:
            return ""
        width = max(map(len, rows))
        lines = ["| " + " | ".join(r + [""] * (width - len(r))) + " |" for r in rows]
        lines.insert(1, "|" + " --- |" * width)
        return "\n".join(lines)

    def list(self, element):
        lines = []
        for number, item in enumerate(element.findall("{*}li"), 1):
            mark = f"{number}. " if tag(element) == "ol" else "- "
            checked = item.get("data-olv-checked")
            box = "" if checked is None else ("[x] " if checked == "true" else "[ ] ")
            text = "\n".join(self.blocks(item)).replace("\n", "\n" + " " * len(mark))
            lines.append(mark + box + text)
        return "\n".join(lines)

    def blocks(self, parent):
        out = []
        for block in parent:
            name = tag(block)
            if name in ("h1", "h2", "h3", "h4"):
                out.append("#" * int(name[1]) + " " + self.inline(block))
            elif name in ("ul", "ol"):
                out.append(self.list(block))
            elif name == "table":
                out.append(self.table(block))
            elif name == "pre":
                out.append("```\n" + "".join(block.itertext()) + "\n```")
            elif name == "hr":
                out.append("---")
            elif name == "nav":
                continue  # 목차는 제목에서 다시 만들 수 있다
            elif name == "blockquote":
                out.append("> " + "\n\n".join(self.blocks(block)).replace("\n", "\n> "))
            elif name == "img":
                out.append(f"![{block.get('alt', '')}]({block.get('src', '')})")
            elif name in CONTAINERS:
                out += self.blocks(block)
            else:  # 문단, 그림 설명, 모르는 블록
                out.append(self.inline(block))
        return [text for text in out if text.strip()]


def to_markdown(title, body):
    writer = Markdown()
    parts = ([f"# {title}"] if title else []) + writer.blocks(body)
    parts += [f"[^{i}]: {note}" for i, note in enumerate(writer.notes, 1)]
    return "\n\n".join(parts) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("사용법: python3 read_olvx.py 문서.olvx")
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdout.write(to_markdown(*read_olvx(sys.argv[1])))
    except (OlvxError, zipfile.BadZipFile, ET.ParseError, OSError) as error:
        sys.exit(f"읽지 못했습니다: {error}")
