# Photo Renamer

A small Python CLI for turning a folder of photos into numbered copies. It previews every filename without touching the filesystem. Add `--apply` to copy the photos into a separate directory. Source files stay unchanged and any conflicting destination name stops the batch.

Requires Python 3.10 or later. No dependencies.

```powershell
python photo_renamer.py ./originals ./numbered --prefix travel
python photo_renamer.py ./originals ./numbered --prefix travel --apply
python -B -m unittest discover -v
```

The tool reads images by common filename extensions, preserves each format, skips symlinks and subfolders, and sorts the filenames before numbering them.

GitHub Copilot generated the initial implementation. The CLI was verified with end-to-end tests covering preview, copy mode, and the response to an existing destination.