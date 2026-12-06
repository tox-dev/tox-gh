Fall back to the standard version key when `TOX_GH_MAJOR_MINOR` names a freethreaded version: `3.14t` now tries `3.14`
before `3`, as automatic detection already did.
