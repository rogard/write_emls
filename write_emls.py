# First export

import csv, re, sys, tomllib
from functools import lru_cache
from pathlib import Path
from typing import NamedTuple, Optional
from email.message import EmailMessage
from email.utils import getaddresses
import html2text

HTML_ESC_CHAR = {"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#x27;"}
_ESC_TABLE = str.maketrans(HTML_ESC_CHAR)

class Config(NamedTuple):
    eml_from: str
    eml_subject: str
    eml_content_html: str
    out_dir: str
    placeholder_shape: str = "{{plh-{name}}}"
    eml_content_txt: Optional[str] = None

@lru_cache(maxsize=None)
def _pattern(placeholder_shape: str) -> re.Pattern:
    prefix, suffix = placeholder_shape.format(name="\0").split("\0")
    return re.compile(re.escape(prefix) + r"(\w+)" + re.escape(suffix))

def render(
        template: str,
        substitution: dict,
        placeholder_shape: str,
        escape: bool = False
) -> str:
    def repl(m: re.Match) -> str:
        key = m.group(1)
        if key not in substitution:
            raise KeyError(f"missing substitution for {m.group(0)}")
        value = str(substitution[key])
        return value.translate(_ESC_TABLE) if escape else value
    return _pattern(placeholder_shape).sub(repl, template)

def make_text(html: str) -> str:
    h = html2text.HTML2Text()
    h.ignore_images = True
    h.body_width = 0
    return h.handle(html)

def make_stem(msg: EmailMessage) -> str:
    to_list = [a for _n, a in getaddresses(msg.get_all("To", [])) if a]
    if not to_list:
        raise ValueError("missing To")
    return to_list[0].replace("@", "_at_").replace(".", "_")

def make_eml(cfg: Config, to: str, substitution: dict) -> EmailMessage:
    for name in ("eml_from", "eml_subject", "eml_content_html"):
        if not getattr(cfg, name):
            raise ValueError(f"{name} is empty")
    ph = cfg.placeholder_shape
    msg = EmailMessage()
    msg["From"] = cfg.eml_from
    msg["To"] = to
    msg["Subject"] = render(cfg.eml_subject, substitution, ph)
    html = render(cfg.eml_content_html, substitution, ph, escape=True)
    text = (render(cfg.eml_content_txt, substitution, ph)
            if cfg.eml_content_txt else make_text(html))
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    return msg

def write_eml(cfg: Config, msg: EmailMessage) -> Path:
    d = Path(cfg.out_dir)
    if not d.exists():
        raise FileNotFoundError(f"Directory not found: {d}")
    if not d.is_dir():
        raise NotADirectoryError(f"Not a directory: {d}")
    p = (d / make_stem(msg)).with_suffix(".eml")
    if p.exists():
        raise FileExistsError(f"{p} already exists")
    p.write_bytes(msg.as_bytes())
    return p

def generate_all(cfg: Config, header: list[str], rows: list[list],
                 to_column: str = "address") -> list[Path]:
    i = header.index(to_column)          # ValueError if the column is missing
    out = []
    for row in rows:
        if row == "hline":
            continue
        if len(row) != len(header):
            raise ValueError(f"row has {len(row)} cells, expected {len(header)}: {row}")
        substitution = {h: v for j, (h, v) in enumerate(zip(header, row)) if j != i}
        out.append(write_eml(cfg, make_eml(cfg, row[i], substitution)))
    return out

def main() -> None:
    cfg_path = Path(sys.argv[1]).resolve()
    c = tomllib.loads(cfg_path.read_text())
    base = cfg_path.parent
    cfg = Config(
        eml_from=c["from"],
        eml_subject=c["subject"],
        eml_content_html=(base / c["html"]).read_text(),
        out_dir=str(base / c["out_dir"]),
        placeholder_shape=c.get("placeholder_shape", "{{plh-{name}}}"),
    )
    with open(base / c["recipients"], newline="") as f:
        header, *rows = [r for r in csv.reader(f) if r]
    
    for p in generate_all(cfg, header, rows, to_column=c.get("to_column", "address")):
        print(p)

if __name__ == "__main__":
    main()
