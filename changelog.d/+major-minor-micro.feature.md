A `TOX_GH_MAJOR_MINOR` value that pins a micro version, such as `3.12.7` or `3.14.1t`, now falls back to the `3.12` or
`3.14t` and `3.14` keys, so a matrix of full versions selects the same environments as automatic detection.
