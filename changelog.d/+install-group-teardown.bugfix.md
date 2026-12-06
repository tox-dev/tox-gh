Close the `tox:install` log group when an environment ends without running its commands, with `--notest` or after a
failed install, and open none for the provision environment; before, the rest of the run, the final report included,
stayed inside that group.
