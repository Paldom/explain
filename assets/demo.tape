# README demo for /explain. Render from the repository root:
#
#   vhs validate assets/demo.tape && vhs assets/demo.tape
#
# A replay, not a live run: assets/demo/EXPLAIN.md is what a real `/explain` run wrote from
# assets/demo/cutover-notes.md (fictional notes), committed unedited. To refresh it, run
# the command shown in the recording in your agent inside assets/demo/, then re-render.
Output assets/demo.gif

Require head
Require fold

Set Shell "bash"
Set FontSize 16
Set Width 1200
Set Height 800
Set Padding 20
Set Theme "GitHub Dark"
Set TypingSpeed 30ms
Set Framerate 10

Hide
Type "cd assets/demo && export PS1='$ ' && clear"
Enter
Show

Type "wc -l cutover-notes.md"
Sleep 300ms
Enter
Sleep 2s

Type "# in your agent:   /explain cutover-notes.md for Dana, who decides tomorrow and has two minutes"
Sleep 300ms
Enter
Sleep 2500ms

Type "head -n 13 EXPLAIN.md | fold -sw 112"
Sleep 300ms
Enter
Sleep 11s

Type "clear && tail -n 13 EXPLAIN.md | fold -sw 112"
Sleep 300ms
Enter
Sleep 8s
