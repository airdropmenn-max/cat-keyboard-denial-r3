# Deny Everything: The Cat on the Keyboard

![make.fun bounty](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)
![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/airdropmenn-max/cat-keyboard-denial-r3/rank.svg)
![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/airdropmenn-max/cat-keyboard-denial-r3/reward.svg)

Entry for the make.fun bounty
[Deny Everything: The Cat on the Keyboard](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7).

A giant charcoal cat is caught sprawled over a foreground keyboard. One
white paw is raised to the camera in an oath of innocence while the other
paw is still smashing the glowing ENTER key — and the monitor shows why:
an "I QUIT!!" message full of gibberish (`asdfghjkl;;; qwertyuiop!!`),
already SENT to the boss at 3:04 AM. Its tail tip is still on the
spacebar, three keycaps have popped off, and its pupils have slid
sideways toward the screen in pure denial.

## How it works

- `render.py` draws the picture with Pillow at 2x supersampling
  (smooth blurred gradient shading, no banding) and downscales it to
  the shipped `entry.png`, exactly 1024x1024.
- `main.py` is stdlib-only (the grader has no Pillow): it copies
  `entry.png` byte-for-byte into `$MAKEFUN_OUTPUT_DIR` (or `/output`),
  creating the directory if needed and never deleting anything.
- Running `main.py` twice produces byte-identical output.

## Run

```sh
python3 main.py            # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR)
python3 render.py          # optional: re-render entry.png (needs Pillow)
```

MIT licensed; see `LICENSE`.
