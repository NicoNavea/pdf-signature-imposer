from __future__ import annotations

from dataclasses import dataclass
from copy import deepcopy
from pathlib import Path
from typing import Optional

from pypdf import PdfReader, PdfWriter, Transformation
from pypdf._page import PageObject

PageSlot = Optional[int]

PAPER_SIZES_POINTS = {
    "a4": (595.2756, 841.8898),
    "a3": (841.8898, 1190.5512),
    "letter": (612.0, 792.0),
    "legal": (612.0, 1008.0),
}


@dataclass(frozen=True)
class SheetPlan:
    front_left: PageSlot
    front_right: PageSlot
    back_left: PageSlot
    back_right: PageSlot


def build_signature_sheets(page_count: int, sheets_per_signature: int) -> list[list[SheetPlan]]:
    if page_count < 1:
        raise ValueError("page_count must be at least 1")
    if sheets_per_signature < 1:
        raise ValueError("sheets_per_signature must be at least 1")

    pages_per_signature = sheets_per_signature * 4
    signatures: list[list[SheetPlan]] = []

    for signature_start in range(0, page_count, pages_per_signature):
        logical_pages: list[PageSlot] = []
        for offset in range(pages_per_signature):
            page_index = signature_start + offset
            logical_pages.append(page_index if page_index < page_count else None)

        sheets: list[SheetPlan] = []
        last = pages_per_signature - 1
        for sheet_index in range(sheets_per_signature):
            sheets.append(
                SheetPlan(
                    front_left=logical_pages[last - (2 * sheet_index)],
                    front_right=logical_pages[2 * sheet_index],
                    back_left=logical_pages[(2 * sheet_index) + 1],
                    back_right=logical_pages[last - (2 * sheet_index) - 1],
                )
            )
        signatures.append(sheets)

    return signatures


def impose_pdf(
    input_pdf: str | Path,
    output_pdf: str | Path,
    sheets_per_signature: int,
    paper: str = "source-spread",
    split_signatures: bool = False,
    margin: float = 0.0,
    gutter: float = 0.0,
    no_scale_up: bool = False,
    from_page: int | None = None,
    to_page: int | None = None,
) -> list[Path]:
    input_path = Path(input_pdf)
    output_path = Path(output_pdf)
    reader = PdfReader(str(input_path))
    if len(reader.pages) == 0:
        raise ValueError("input PDF has no pages")
    pages = _select_pages(list(reader.pages), from_page, to_page)

    sheet_width, sheet_height = _sheet_size(pages, paper)
    signatures = build_signature_sheets(len(pages), sheets_per_signature)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    combined_writer = PdfWriter()
    written_paths: list[Path] = []
    signature_dir = output_path.parent / "signatures"
    if split_signatures:
        signature_dir.mkdir(parents=True, exist_ok=True)

    for signature_number, sheets in enumerate(signatures, start=1):
        signature_writer = PdfWriter()
        for sheet in sheets:
            front = _make_side(
                pages,
                sheet_width,
                sheet_height,
                sheet.front_left,
                sheet.front_right,
                margin,
                gutter,
                no_scale_up,
            )
            back = _make_side(
                pages,
                sheet_width,
                sheet_height,
                sheet.back_left,
                sheet.back_right,
                margin,
                gutter,
                no_scale_up,
            )
            combined_writer.add_page(front)
            combined_writer.add_page(back)
            signature_writer.add_page(front)
            signature_writer.add_page(back)

        if split_signatures:
            stem = output_path.stem
            signature_path = signature_dir / f"{stem}-signature-{signature_number:03d}.pdf"
            with signature_path.open("wb") as file:
                signature_writer.write(file)
            written_paths.append(signature_path)

    with output_path.open("wb") as file:
        combined_writer.write(file)
    written_paths.insert(0, output_path)
    return written_paths


def _select_pages(
    pages: list[PageObject],
    from_page: int | None,
    to_page: int | None,
) -> list[PageObject]:
    if from_page is None and to_page is None:
        return pages

    first = 1 if from_page is None else from_page
    last = len(pages) if to_page is None else to_page
    if first < 1:
        raise ValueError("from_page must be at least 1")
    if last < first:
        raise ValueError("to_page must be greater than or equal to from_page")
    if last > len(pages):
        raise ValueError(f"to_page cannot exceed the input page count ({len(pages)})")
    return pages[first - 1 : last]


def _sheet_size(pages: list[PageObject], paper: str) -> tuple[float, float]:
    first_page = pages[0]
    first_width = float(first_page.mediabox.width)
    first_height = float(first_page.mediabox.height)

    if paper == "source-spread":
        return first_width * 2, first_height
    if paper not in PAPER_SIZES_POINTS:
        valid = ", ".join(["source-spread", *PAPER_SIZES_POINTS.keys()])
        raise ValueError(f"unknown paper {paper!r}; valid options: {valid}")

    width, height = PAPER_SIZES_POINTS[paper]
    return max(width, height), min(width, height)


def _make_side(
    pages: list[PageObject],
    sheet_width: float,
    sheet_height: float,
    left_slot: PageSlot,
    right_slot: PageSlot,
    margin: float,
    gutter: float,
    no_scale_up: bool,
) -> PageObject:
    page = PageObject.create_blank_page(width=sheet_width, height=sheet_height)
    half_width = sheet_width / 2
    _place_page(
        page,
        pages,
        left_slot,
        x_min=margin,
        x_max=half_width - gutter,
        y_min=margin,
        y_max=sheet_height - margin,
        no_scale_up=no_scale_up,
    )
    _place_page(
        page,
        pages,
        right_slot,
        x_min=half_width + gutter,
        x_max=sheet_width - margin,
        y_min=margin,
        y_max=sheet_height - margin,
        no_scale_up=no_scale_up,
    )
    return page


def _place_page(
    destination: PageObject,
    pages: list[PageObject],
    slot: PageSlot,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
    no_scale_up: bool,
) -> None:
    if slot is None:
        return

    source = deepcopy(pages[slot])
    box = source.mediabox
    source_width = float(box.width)
    source_height = float(box.height)
    available_width = x_max - x_min
    available_height = y_max - y_min
    scale = min(available_width / source_width, available_height / source_height)
    if no_scale_up:
        scale = min(scale, 1.0)

    placed_width = source_width * scale
    placed_height = source_height * scale
    x = x_min + ((available_width - placed_width) / 2)
    y = y_min + ((available_height - placed_height) / 2)
    transform = (
        Transformation()
        .scale(scale, scale)
        .translate(x - (float(box.left) * scale), y - (float(box.bottom) * scale))
    )
    destination.merge_transformed_page(source, transform)
