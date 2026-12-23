"""Where does a mirrored file go? — by (name, parent), never by name alone.

On 2026-12-23 at 07:47 the verifier uploaded `verify-2026-12-23T07-50.md` into a
folder named `03-notes`. It was the right name and the wrong folder: a second
`03-notes` had been created inside `09-inbox/`, and a lookup by name alone
returned it. The note landed somewhere no reader lists, so the measurement the
verifier made that hour was invisible — not lost, which would have been noticed,
but present and unread, which is worse.

The room names are not unique. `VrushaBrain/` has one folder per room, and
nothing stops a person or a lane from creating a second folder with the same
name somewhere else — `09-inbox/` is exactly where that happens, because it is
the one room a person writes. So the identity of a room is the pair:

    (name, parent)  —  "03-notes", under the VrushaBrain root

This module resolves that pair and refuses everything else. It is deliberately
small and pure: it takes a folder listing as data, so the shape that broke can be
built in a test without touching Drive.

Three refusals, and each one is a case that produced or could produce a lost
note:

1. **No folder named `room` under the root.** Uploading would mean creating one,
   and creating a room is a decision, not a fallback.
2. **A folder with the right name and the wrong parent.** This is the 07:47 bug.
   It is refused by name so the log says which parent it found instead of
   silently writing to a stranger.
3. **Two folders with the right name under the root.** Ambiguous. Picking the
   first is how the wrong one gets picked.

`split_room_path()` carries the second half of the same defect: a path of the
form `09-inbox/03-notes/x.md` names two rooms, and the file it describes is in
neither of them. That path shape is refused rather than flattened, because
flattening it is what put the file in the duplicate folder in the first place.

Deleting or merging the duplicate folder is a person's decision and is not
anything this module does. Those folders are append-only.
"""
from __future__ import annotations

from typing import Dict, Iterable, List, Mapping, Sequence, Tuple

#: The nine rooms of `VrushaBrain/`, in the order `docs/DRIVE.md` numbers them.
#: `00-READ-ME-FIRST.md` is a file at the root, not a room, and is not here.
ROOMS: Tuple[str, ...] = (
    "01-handoff",
    "02-cycles",
    "03-notes",
    "04-state",
    "05-db",
    "06-metrics",
    "07-artifacts",
    "08-archive",
    "09-inbox",
)


class MirrorError(Exception):
    """A destination that cannot be resolved unambiguously. Never a guess."""


def _parents(folder: Mapping[str, object]) -> List[str]:
    """The parents of one folder listing entry, as a list of ids.

    Drive returns `parents` as a list; a listing built by hand may omit it, and
    a folder whose parent is unknown is not a folder under the root.
    """
    raw = folder.get("parents") or []
    if isinstance(raw, str):
        return [raw]
    return [str(item) for item in raw]


def resolve_room(folders: Iterable[Mapping[str, object]], room: str,
                 root_id: str) -> str:
    """The id of the one folder named `room` whose parent is `root_id`.

    `folders` is a folder listing — anything with `id`, `name` and `parents`. It
    may contain every folder in the drive, or only the candidates; what it must
    not be is a lookup by name, because that is the lookup that failed.
    """
    if room not in ROOMS:
        raise MirrorError(f"{room!r} is not a room; the rooms are {', '.join(ROOMS)}")

    named = [folder for folder in folders if folder.get("name") == room]
    if not named:
        raise MirrorError(
            f"no folder named {room!r} in the listing; refusing to create one — "
            f"a missing room is a decision for a person, not a fallback for a mirror")

    under_root = [folder for folder in named if root_id in _parents(folder)]
    if not under_root:
        found = ", ".join(sorted({pid for folder in named for pid in _parents(folder)}))
        raise MirrorError(
            f"refusing to upload into {room!r}: the only folder with that name is not "
            f"under the VrushaBrain root {root_id!r} but under {found or 'an unknown parent'} — "
            f"a folder resolved by name alone is how verify-2026-12-23T07-50.md was lost")

    if len(under_root) > 1:
        ids = ", ".join(sorted(str(folder.get("id")) for folder in under_root))
        raise MirrorError(
            f"ambiguous destination: {len(under_root)} folders named {room!r} under the root "
            f"({ids}); picking the first is how the wrong one gets picked")

    return str(under_root[0].get("id"))


def split_room_path(path: str) -> Tuple[str, str]:
    """Split `03-notes/verify-x.md` into `("03-notes", "verify-x.md")`.

    Refuses a path that names no room, a path with no file in it, and a path
    that nests one room inside another — `09-inbox/03-notes/x.md` is two rooms,
    and the file it names belongs to neither.
    """
    parts = [part for part in str(path).replace("\\", "/").split("/") if part not in ("", ".")]
    if len(parts) < 2:
        raise MirrorError(
            f"{path!r} names no room; a mirrored path is <room>/<file>, e.g. 03-notes/x.md")
    room = parts[0]
    if room not in ROOMS:
        raise MirrorError(f"{path!r}: {room!r} is not a room; the rooms are {', '.join(ROOMS)}")
    if len(parts) > 2 and parts[1] in ROOMS:
        raise MirrorError(
            f"{path!r} nests the room {parts[1]!r} inside {room!r}; a file belongs to one "
            f"room, and a nested room path is the shape that put a verify note in a duplicate")
    return room, "/".join(parts[1:])


def upload_target(path: str, folders: Iterable[Mapping[str, object]],
                  root_id: str) -> Dict[str, str]:
    """Resolve a mirrored path to its room, its file name and the folder id to write into."""
    room, name = split_room_path(path)
    folder_id = resolve_room(folders, room, root_id)
    return {"room": room, "name": name, "folder_id": folder_id}
