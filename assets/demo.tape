# Records assets/demo.gif with vhs (https://github.com/charmbracelet/vhs).
#
# Re-record from the repository root, with engram on PATH, whenever
# tests/test_readme.py shows that the quickstart output has changed:
#
#   vhs assets/demo.tape
#
# This file stays in the repository only: it is not part of the wheel or sdist.
# Paths are vault-relative with no leading "/", so they also work in Git Bash.

Output assets/demo.gif

Set Shell "bash"
Set FontSize 16
Set Width 1400
Set Height 820
Set Padding 20
Set TypingSpeed 40ms

Type "engram validate --root examples/demo-vault"
Enter
Sleep 3s

Type "engram attest --root examples/demo-vault verify"
Enter
Sleep 2s

Type "engram bench --root examples/demo-vault --baseline grep --dry-run"
Enter
Sleep 5s
