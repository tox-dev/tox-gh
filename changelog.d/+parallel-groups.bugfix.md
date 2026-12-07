Write the log group commands to the environment's own output, so with `tox p` each group wraps the install and command
output of its environment. They went straight to stdout while tox held the environment output back until it finished, so
every group was empty and nested `tox:install` groups were opened.
