"""`export PAGE` and `publish PAGE --url URL --by NAME`."""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

from contentlib import export
from contentlib.cli.common import emit, niche_from_args, warn


def _drive_reference(path: Path) -> str:
    """The file as the Google Drive connector's `create_file` takes it: sha256:<hex>:<absolute path>."""
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    return f"sha256:{digest}:{path.resolve().as_posix()}"


def _export(args: argparse.Namespace) -> int:
    niche = niche_from_args(args)
    path, unresolved = export.export_page(niche, args.page)
    emit(f"Exported {path}")
    if args.docs:
        docs, _ = export.export_docs(niche, args.page)
        emit(f"Google Docs version: {docs}")
        emit(f"Drive file reference: {_drive_reference(docs)}")
    if unresolved:
        emit("Links to pages that are not published yet (kept as plain text): " + ", ".join(unresolved))
    return 0


def _publish(args: argparse.Namespace) -> int:
    result = export.publish(niche_from_args(args), args.page, args.url, by=args.by, other_domain=args.other_domain)
    if result["corrected_from"]:
        emit(f"{result['page_id']}: URL corrected from {result['corrected_from']} to {result['url']}")
    else:
        emit(f"{result['page_id']} is published at {result['url']}")
    emit("Re-exported: " + ", ".join(result["reexported"]))
    others = result["reexported"][1:]
    if others:
        emit("These pages now link to the new URL: paste their new export over the live pages: " + ", ".join(others))
    if result["stale"]:
        warn("Not re-exported, their draft changed after the review passed (review them again, then export): "
             + ", ".join(result["stale"]))
    if result["warning"]:
        warn(result["warning"])
    return 0


def register(subparsers: argparse._SubParsersAction) -> None:
    exporter = subparsers.add_parser("export", help="write the publish-ready file of a reviewed page")
    exporter.add_argument("page", help="page id")
    exporter.add_argument("--docs", action="store_true",
                          help="also write exports/<id>.docs.md for a Google Doc and print its Drive file reference")
    exporter.set_defaults(handler=_export)

    publisher = subparsers.add_parser("publish", help="record the live URL of a page")
    publisher.add_argument("page", help="page id")
    publisher.add_argument("--url", required=True, help="the live address of the page")
    publisher.add_argument("--by", required=True, help="who published it")
    publisher.add_argument("--other-domain", action="store_true",
                           help="the URL is on another domain than the niche's, and that is right")
    publisher.set_defaults(handler=_publish)
