from __future__ import annotations

import argparse
from pathlib import Path

from .imposition import PAPER_SIZES_POINTS, impose_pdf


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pdf-signature-imposer",
        description="Impose a PDF into duplex printable signatures for bookbinding.",
    )
    parser.add_argument("input_pdf", type=Path, help="Source PDF to impose.")
    parser.add_argument(
        "-s",
        "--sheets-per-signature",
        type=int,
        required=True,
        help="Physical sheets per folded signature. Each sheet holds four PDF pages.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=Path("output/signatures-imposed.pdf"),
        help="Combined imposed PDF path.",
    )
    parser.add_argument(
        "--paper",
        choices=["source-spread", *PAPER_SIZES_POINTS.keys()],
        default="source-spread",
        help="Output paper. Use a4/letter for home printers or source-spread to preserve source page size when folded.",
    )
    parser.add_argument(
        "--split-signatures",
        action="store_true",
        help="Also write one PDF per signature next to the combined output.",
    )
    parser.add_argument(
        "--margin",
        type=float,
        default=0.0,
        help="Margin in PDF points inside each half sheet. 72 points = 1 inch.",
    )
    parser.add_argument(
        "--gutter",
        type=float,
        default=0.0,
        help="Extra margin in PDF points beside the fold.",
    )
    parser.add_argument(
        "--no-scale-up",
        action="store_true",
        help="Do not enlarge source pages that are smaller than the target half sheet.",
    )
    parser.add_argument(
        "--from-page",
        type=int,
        default=None,
        help="First source page to include, using 1-based PDF page numbers.",
    )
    parser.add_argument(
        "--to-page",
        type=int,
        default=None,
        help="Last source page to include, using 1-based PDF page numbers.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    written_paths = impose_pdf(
        input_pdf=args.input_pdf,
        output_pdf=args.output,
        sheets_per_signature=args.sheets_per_signature,
        paper=args.paper,
        split_signatures=args.split_signatures,
        margin=args.margin,
        gutter=args.gutter,
        no_scale_up=args.no_scale_up,
        from_page=args.from_page,
        to_page=args.to_page,
    )
    for path in written_paths:
        print(path)
    return 0
