# Quizploit — picoCTF 2026 Writeup

**Category:** Binary Exploitation (Easy)
**Technique:** Buffer Overflow → ret2win

Time to pwn.

## Overview

When I first opened this challenge, I thought it would be just another simple buffer overflow, like the ones I'd already solved. It wasn't — finding the real offset turned into a proper two-hour debugging session, and I ended up learning more from it than I expected.

## Initial Recon

First thing I did, even before opening the binary, was run `file` on it to check the architecture — turned out to be a 64-bit ELF (Linux). Then I opened it in IDA to look at the pseudocode.

The structure was simple:
- A small local buffer declared in `vuln()`
- Immediately followed by a call to `fgets()` reading far more bytes than the buffer could hold

Seeing `fgets()` right after a small buffer is always a red flag — it's the kind of vulnerability that makes anyone into a pwner happy to find. I'm not a pwner yet, but I genuinely enjoy this part of the work, and I plan to keep going.

There was also a `win()` function calling `system("cat flag.txt")`, never called anywhere in `main()` — the classic ret2win setup.

## First Attempt (wrong)

My first instinct was to just do the math by hand: 16 bytes of padding + 8 bytes to skip over the saved RBP + the address of `win()`. Ran it — got an error.

## Switching to cyclic()

I moved to `cyclic(100)` to find the offset properly instead of guessing. First mistake: when searching with `cyclic_find()`, I passed `n=8` without realizing the pattern had been generated with the default `n=4`. That mismatch gave me a nonsense offset in the millions.

I also sent a screenshot of the stack to an AI assistant to get a second opinion — it suggested offset 24. I tried it. Still wrong.

## Finding the Real Offset

At that point I opened two terminals, each running GDB, and worked through it by hand: watching where `$rip` and `$rsp` sat, and stepping through `leave` / `ret`. I found that with an offset of 32, the target address landed right next to the saved RBP instead of the actual return address — meaning I needed 8 more bytes to account for it.

Tracing it step by step confirmed the real offset: **40 bytes**.

```python
from pwn import *

p = process('./vuln')  # or remote(...) for the live instance
win_addr = 0x401176

payload = b'A' * 40 + p64(win_addr)

p.sendline(payload)
p.interactive()
```

## Quiz Questions

Getting code execution wasn't the end — `flag.txt` itself was an interactive quiz about the binary:

| Question | Answer |
|---|---|
| Architecture | 64-bit |
| Linking | dynamic |
| Stripped? | not stripped |
| Buffer size | `0x15` |
| Overflow size | `0x7B` (`0x90 - 0x15`) |
| Protection enabled | NX enabled |
| Technique to bypass NX | ROP |

## Takeaway

This was technically one of the easier picoCTF challenges, and I almost didn't bother writing it up. But the debugging path here was worth sharing — including the part where even AI got the offset wrong (24 instead of 40). It's a good reminder that I need to build my own skills; AI can't always be relied on to get it right.
