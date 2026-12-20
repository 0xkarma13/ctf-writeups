[writeup-en.md](https://github.com/user-attachments/files/36621229/writeup-en.md)
# TryHackMe PWN101 Challenge Writeup

> Persian version: [writeup.md](writeup.md)

![image/01.png](image/01.png)

This may take a little time, because the room first listed the things we should know before solving the challenges:

![image/01.png](image/01.png)

C programming language

Assembly language (basics)

Some experience in reverse engineering, using debuggers, understanding low-level concepts

Python scripting and pwntools

A lot of patience

I already know all of these, but I have still only recently started doing PWN, and I am enjoying it.

The room also teaches the following topics, which I think is really good:

Buffer overflow

Modify variable's value

Return to win

Return to shellcode

Integer Overflow

Format string exploit

Bypassing mitigations

GOT overwrite

Return to PLT

Playing with ROP

## Challenge 1 — PWN101

I download the file.

I run `file` to see what we are dealing with.

I also run this command to check its security features:

checksec –file= namefile

![image/02.png](image/02.png)

I do not see anything unusual, so that is good.

`chmod +x pwn101`

This makes the file executable.

As soon as I ran the file, I understood what was going on.

It is a buffer overflow.

![image/03.png](image/03.png)

So I need to write a script.

A very simple script was enough to solve it.

I found out that `v4` has room for 60 bytes.

![image/01.png](image/01.png)

We needed to change `v5`, but the program never asked us for input that would let us change `v5`, so we have to use an overflow.

This is the script. I will put all the scripts in my repository so that anyone who wants to use them can easily get them.

We need 60 bytes, plus 8 bytes for the saved RBP, to reach the next value.

Then we change that value to 1.

Any value would work; it just must not be 1337.

I will put the script in a repository.

![image/04.png](image/04.png)

And I managed to get access and obtain the flag.

## Challenge 2

We do the same things as in the first challenge.

`file`

`checksec`

There is nothing special, so I open it in IDA.

Here is another challenge.

This is a fairly simple buffer overflow, almost like the previous challenge, but we need to change `v5` to a specific value.

![image/05.png](image/05.png)

Let’s write the script.

There is a point in this question that I also got wrong at first.

`v5` is located immediately after the 104-byte `v4` buffer.

When I first saw it, I thought: okay, 104 bytes plus 8 bytes for the saved RBP makes 112 bytes.

But that was wrong. Here is how you should calculate it:

```c
_BYTE v4[104]; // [rsp+0h] [rbp-70h] BYREF
__int64 v5; // [rsp+68h] [rbp-8h]
```

[rbp-70h]

[rbp-8h]

These two parts are important because they show where the variables are located in memory.

So the calculation is:

70h = 112

08h  =  8

112 – 8 = 104

The stack layout looks like this:

```text
Higher Addresses
+-------------------+
| Return Address    |
+-------------------+
| Saved RBP         |  RBP
+-------------------+
| v5 (8 bytes)      |  RBP - 0x08
+-------------------+
|                   |
| v4 (104 bytes)    |
|                   |
+-------------------+  RBP - 0x70
Lower Addresses
```

## Challenge 3

Let’s move on to the next question, chall3.

I think this question is going to be more interesting.

We have to jump to another function that is never called anywhere.

In other words, we overwrite the return address.

That is really interesting. Let’s see how it works.

![image/06.png](image/06.png)

Now that I understand what is happening, I need to figure out what we are going to do.

We need to overflow `v7`.

We also need to account for the saved RBP so that we can reach RIP, which is the return address.

Then we put the address of the function we want into RIP.

Let’s do it with a script.

I wrote the script, but it did not work. When I looked again, I noticed that this input takes an integer. I cannot exploit it this way, because, for example, if it expects 12 digits and I write `12 * 1`, that becomes twelve 1s:

111111111111

That is still just a fixed number, so it will not work.

I need to find another function with the vulnerability that accepts a string (`str`).

The function I need is `general`.

I think this is really cool: imagine that the main function has no vulnerability, but another function that people pay less attention to contains one that lets you compromise the system. That is really interesting.

So what do we need to do now?

We need to jump to that function and then run the script.

![image/07.png](image/07.png)

This is the code. `s1` has room for 32 bytes; with the saved RBP, that makes 40 bytes. After that, we enter the address of the `admins-only` function.

But there is still another problem.

The file does not run.

![image/08.png](image/08.png)

This problem is related to a security detail.

You can search for these terms to read more about it:

stack alignment ROP

movaps segfault ROP chain

16-byte stack alignment x86-64

I would explain it like this:

When the CPU executes instructions,

some instructions can only work with addresses that are multiples of 16.

One of those instructions is `movaps`.

Its name itself indicates that it works with aligned data.

If you give it an address that is not a multiple of 16, the CPU raises an error and the program crashes.

The rule for 64-bit systems says:

right when the `call` instruction is about to execute,

check the value of the `rsp` register. It must be a multiple of 16.

So we need to make sure the stack is aligned whenever we need it.

We can fix this problem with a plain `ret` gadget found using Ropper.

So we can get the flag.

I will include the code.

I think this was a really nice challenge. First, we had to go somewhere else,

then we had to gain control of RIP,

and finally fix the error before I could get a shell.

## Challenge 4 — PWN104

Honestly, Challenge 4 took more time than I expected. I did not think it would go this way. To be honest, I was so absorbed in solving it—and sometimes I was close to banging my head against the wall—that I completely forgot to write the writeup while doing the challenge. I think it took around four or five hours to understand what was going on, with help from YouTube, other writeups, and so on.

## Challenge 5

I reached Challenge 5.

After downloading the challenge, I ran these checks to see what I was dealing with.

First, I made the file executable:

`chmod +x filename`

Then I checked its security:

`checksec --file=filename`

All of its security protections were enabled.

Then I ran the program to see what it was.

aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa

I entered this to see whether it had an overflow,

but it did not.

Then I entered `%x` to see whether it had a format-string vulnerability,

but it did not.

I opened the program in the disassembler.

![image/09.png](image/09.png)

As soon as I opened it, I realized what it was:

an integer overflow.

It takes two numbers. If both are less than 0, and their sum is also 0, you can get a shell.

Let me explain it this way:

`v7` is the sum of the two numbers we enter.

The first condition says that if either of our numbers is negative, the program exits.

So we must not enter negative numbers.

Then it says that, if neither number is negative, their sum must be negative.

That is mathematically impossible.

But not for PWN players.

In other words, we need two positive numbers to produce a negative result.

If we look closely, all of these are

Signed int

values.

In IDA, an `int` is signed by default, which means it has a sign.

That means negative numbers can also be stored in memory.

We need to know that this `int` is 32 bits.

| Data type | Size |
|---|---:|
| char | 8 bits |
| short | 16 bits |
| int | 32 bits |
| long | 64 bits |
| long long | 64 bits |
| pointer | 64 bits |

We need to know this:

If it is a signed 32-bit integer, its range is from

2147483647

to

-2147483648

That is the range.

So, we know that if we add 1 to 2147483647, the result becomes

-2147483648

That is exactly what I do: I enter two positive numbers, so we pass the first check,

and when we add them, the result becomes a negative number.

![image/10.png](image/10.png)

I also want to write a script for it, simply to improve my coding skills.

And I got the flag. Let’s move on to the next one.

## Challenge 6

![image/11.png](image/11.png)

At first, it looked a little strange when I opened it.

But after reading the code line by line, I was able to understand what was happening.

This part made me suspect format strings.

```text
printf(format: buf, v5, v3, v4, v6, v7, v10[0], v10[1], v10[2], v10[3]);
```

And yes, I was right. This line has a vulnerability called a format-string vulnerability.

It takes the values from the code and stores them at addresses in the buffer, so we can send

%p

which is used to display a value in pointer format.

That is what it means.

I tried it.

![image/12.png](image/12.png)

Then I selected the values that looked strange to me and seemed more like letters, one by one, in

`cyberchef`

First I converted them from hexadecimal, then reversed them because of little-endian byte order.

This is the last part of the flag.

![image/13.png](image/13.png)

This vulnerability is related to `printf`. In C, when you print something, you need to specify its type. Otherwise, if the user can control that input, they may be able to change what gets interpreted.

`printf('hello')`

This is not a vulnerability because it prints a fixed string.

`print(a)`

But this one is vulnerable because the user can control it.

I wrote the code, but it took a long time—almost one or two hours. Solving it manually and understanding the vulnerability did not take one or two hours; you run this script and it gives you the flag.

In other words, you give it the IP address and port, run it, and it gives you the flag. It is a good script, but it took a long time to write.

## Challenge 7

I download the file.

When I download a file, I usually check its security features first. This time I forgot, and I spent an hour writing the exploit. Then I checked the protections and wondered why it was not working. Let me explain what I did and what I have understood so far.

![image/14.png](image/14.png)

I opened the file in IDA.

Recently, I have also learned to use Cutter. This is how I usually work:

First I open the file in IDA, then write the exploit. If it does not work, I open Cutter and debug it with GDB. It is really useful, and I can understand what is happening much more deeply.

![image/15.png](image/15.png)

So far, I have understood that the program first takes two inputs.

The first input has no security issue; it is not vulnerable.

The second input is vulnerable, specifically to a buffer overflow.

But we have a problem: almost all of the security protections are enabled.

```text
    Arch:       amd64-64-little
    RELRO:      Full RELRO
    Stack:      Canary found
    NX:         NX enabled
    PIE:        PIE enabled
    Stripped:   No
```

Only `Stripped` is disabled. That is not very important; when you set a breakpoint, stripping mainly affects whether you can use names such as `main`, because the names may have been removed or changed.

NX is enabled, so we cannot execute code on the stack; that means we cannot simply use `shellcraft`.

PIE is enabled, so the base address changes each time.

The canary is enabled to protect against buffer overflows, so we cannot just overflow the buffer.

I think it may still be possible to overflow it, but we need to know how to bypass the protection. Honestly, I have not fully understood that yet.

Based on my experience, we would normally need to bypass all of these protections. But there is another vulnerability that does not require bypassing them in the same way: format strings. This time I want to try it myself, rather than do what I did last time.

The format-string vulnerability is exactly here:

```text
printf(format: buf);
```

I think I found a starting point.

I had solved another challenge with a similar part before, so this approach came to mind and worked up to a point.

I solved that one with `fmtstr_payload`,

but I realized that I cannot solve this one with it.

Because `fmtstr` uses `%n` for writing, while we do not want to change anything.

There is another function called

get-streak

If I can reach it, I can get a shell. So now the target is clear: I need to figure out how to jump there.

Now I need to think about how to do that.

I had to go and practice a little more before coming back to this challenge.

First I tried to use format strings with a simple script to find the canary.

![image/16.png](image/16.png)

This is how I managed to find the canary value.

Why do I need the canary? If I want to overflow the buffer, I need to know its value.

I first ran the script that I will put on GitHub and guessed which value might be the canary.

Then I put it in the script. As you can see in the image, I confirmed that this is the correct canary.

Here is the basic idea of what I have in mind and what I want to do.

First, I obtained the canary using the format-string vulnerability.

Now I want to obtain the PIE base.

How do I plan to get the PIE base? I want to use the same format-string vulnerability to find and leak an address of a function inside the program.

That address must belong to the program itself, not to libc or anything else.

Then I need to figure out what value was added to it. I will explain how to find that.

Once I have the base, I can easily jump to `get_streak`.

Although I think the canary is XORed with a number at the end of this challenge. I am not sure yet. Let me solve the first parts; when I reach that section, I will read the code more carefully and understand it.

Now that we have the canary, let’s get the PIE base.

One more thing:

If you want to find the PIE base, remember that addresses on the stack start with 5 or 6.

I managed to find something at position 19.

Now I need to extract it and test whether it is correct.

![image/17.png](image/17.png)

And this is how I managed to find the PIE base too.

Now that we have found it, notice that this value is a little higher than the base.

That is:

992

That means that if we subtract this value from the value we found, we can reach this base address:

0x00005ec0a8a00000

Let’s try it.

Remember that the value 992 must be written in hexadecimal.

And it worked: exactly the same value.

0x589033200000

You might ask why this address does not have trailing zeroes.

At first I wondered about that too, but I found out that those zeroes are only for formatting. So it is correct; we managed to get it.

Let’s move on to the next step.

The next step is to see whether I can get a shell.

What do I do?

Now we have the PIE base,

and we also have the canary.

So we use the buffer-overflow vulnerability in this program to reach the function

`get_streak`

First I enter 24 bytes of offset to reach the canary.

Then I enter the canary value we obtained.

Then another 8 bytes for the saved RBP.

After that, I enter the address of the function I want to jump to.

After running it, I got an error. I ran it in debug mode and saw

After running it, I got an error. I ran it in debug mode and saw

this:

```text
→ 0x783b7d25843b <do_system+016b> movaps XMMWORD PTR [rsp+0x50], xmm0
```

This is related to stack alignment.

There are two ways to fix it:

You can add a `ret`,

and because we now have the PIE base, this option is available too.

A simpler way is to disassemble the function you want to jump to, then use one fewer push. I tried this method. When I moved one instruction forward, it worked and there was one fewer push.

The first instruction was `push`.

And yes, we got a shell.

I liked this challenge. It was a good one.

I recommend practicing this challenge. Even if you cannot solve it, do not use AI right away; go practice, then come back and solve it yourself.

That way, it is more satisfying too.

Let’s move on to the next challenge.

There are three left.

## Challenge 8

Everything is enabled in this challenge except PIE.

In other words, PIE is disabled. This is what we see when we open the file:

![image/18.png](image/18.png)

There is an overflow in `buf`,

and there is also a format-string vulnerability.

I thought perhaps I should solve it using GOT, so I am trying that.

My first idea is not to deal with the overflow at all. What if I replace `printf` with `holidays`,

because this is the function that gives me a shell?

Would that work?

Honestly, I think I was stuck on a bug for almost three hours. It was a simple mistake,

although I cannot really call it simple.

Here is what happened: I wanted to overwrite `printf@got`, but the `holidays` function also calls `printf` once. When I did this, the program entered `holidays` but never reached the instruction that executes `/bin/sh`.

Every time it reached `printf`, it went through the PLT again to call `printf` through the GOT. That is why it entered an endless loop and eventually crashed.

`puts`

```text
So I changed my approach.
```

Instead of changing `printf@got`, I changed something else:

puts

That means when the program reaches `puts`, it automatically goes to the `holidays` function and executes the shell. This idea worked.

![image/19.png](image/19.png)

As with all the other scripts, I will put the code on my GitHub.

## Challenge 9

Let’s move on to Challenge 9.

There are two challenges left.

This challenge also provides a hint,

but I will not look at it for now. If I get stuck, I will check it.

Only NX is enabled in this challenge.

```text
➜  chall9 checksec --file=pwn109-1644300507645.pwn109
RELRO           STACK CANARY      NX            PIE             RPATH      RUNPATH	Symbols		FORTIFY	Fortified	Fortifiable	FILE
Partial RELRO   No canary found   NX enabled    No PIE          No RPATH   No RUNPATH   70 Symbols	  No	0		1		pwn109
```

That means I cannot simply write something like:

`shellcraft.sh()`

Let’s see what is inside the program.

Honestly, I had to go and watch a lesson for two days,

because this was something I did not know and had to learn.

The technique is called

`ret2libc` and `GOT leak`.

As far as I can tell, this challenge has no `win` function that we can jump to.

It also has no information leak that we can use to call `system` and get a shell.

So what is the solution?

At first I was completely stuck. I still have not learned it perfectly, but I want someone reading this to learn it the same way I did.

Here is the idea: we have a GOT and a PLT.

Let me explain what they are.

A program uses functions such as `printf`, `puts`, or `gets`.

These functions are not necessarily part of the program itself. Imagine how large a simple program would become if all of these library functions were included in it.

That is why we have something called

`GOT = Global Offset Table`

`PLT = Procedure Linkage Table`

You can think of the GOT as a table.

It stores the address associated with a function such as `puts` in the libc file.

For example:

![image/20.png](image/20.png)

This is the GOT section for this challenge.

If you look carefully, you can see the first address in this GOT entry.

The important point is:

`[0x404018]  puts@got`

`[0x401030]  puts in libc`

What is the PLT?

You can think of the PLT as a bridge or connector.

The PLT is actually a sequence of instructions.

It uses the address in the GOT to reach the function address in libc.

![image/21.png](image/21.png)

Here you can see that this is just an instruction that jumps to `puts@got`.

Now that I understand what these are, let’s continue.

Here we need to find a way to obtain a leak.

For a GOT leak, we need something that must be present:

There must be

There must be a function that can print data.

Functions such as

puts, read, printf, ….

Functions such as these, which print something, are useful for displaying the leaked value.

Why do we need one?

Because in this vulnerability, we need to obtain the address of `puts` that is stored in libc.

Let me give a basic outline of what we want to do.

These functions need an argument, right? On 64-bit x86, the first argument is passed in `rdi`.

So we need a gadget for that:

`pop rdi; ret`

After the overflow, I put this into the chain.

Whatever value we put next will be stored in `rdi`.

`e.got.puts`

`e.got.puts`.`

Why?

Because we know that this address contains the real `puts` address from libc.

When we pass it,

that address goes into `rdi`,

so now we have the address of `puts` that we want to leak in `rdi`.

But we still need to call `puts` so that it prints the value, right?

So, finally,

I call `e.plt.puts`.

It takes the address from `e.got.puts`, uses the argument we supplied, and prints the actual address of `puts` in the library.

One more thing: you can leak the address of any function you want. The important thing is that the function is in libc.

```python
ret_rop = 0x000000000040101a
pop_rdi_rop = 0x00000000004012a3

payload += b"a" * 40
payload += p64(pop_rdi_rop) + p64(e.got.puts) + p64(e.plt.puts)
payload += p64(pop_rdi_rop) + p64(e.got.gets) + p64(e.plt.puts)
payload += p64(pop_rdi_rop) + p64(e.got.setvbuf) + p64(e.plt.puts)
```

This part of the exploit code explains the process.

First, we fill the buffer with 40 bytes of offset.

Then, as explained above, we use `pop rdi`, followed by the address, and finally `puts`.

This is how we get the address.

We use `u64` and `ljust` to convert it into a number.

![image/22.png](image/22.png)

After converting it to a number, we can check it in GDB

to see whether it is correct. As you can see in the image, it looks correct so far.

You can look at the script I included while reading these explanations to understand it better.

After running the code, we get the leaked address. Each address has a part that stays the same,

which is the last 1 byte and 1 nibble.

Then we go to a website to identify the libc file.

I use `libc.rip` and download the file.

One more point: this code has two stages.

First I overflow the buffer, then use the GOT to print the addresses I need, add a `ret`, and return to `main` again.

In the second stage, after obtaining the leak, we overflow the buffer again and use `ret`. I used two `ret` gadgets because of stack alignment.

Then I use a `rip` address so that we can pass `/bin/sh` to `system`.

My problem now is that I cannot find the correct libc file. I do not know why, so I need to investigate.

To be honest, this challenge took a lot out of me. I think I spent four or five days on it—not continuously, but that is how long it took me to get the flag.

You know, understanding it was not very difficult, and the code was not very hard either. I watched a lesson and went back to it whenever I had a problem, and eventually it worked. But the libc file was the problem: I could not find it, and that really bothered me.

At first, I think the `libc.rip` website itself was having issues. Yesterday, when I entered these values, it returned nothing. Now the same values work. Sometimes things happen for no clear reason, and I think that was the issue.

Finally, with this file,

libc6_2.31-0ubuntu9.14_adm64

I managed to make it work.

I tried many approaches, but none of them worked.

The second issue that bothered me was that the `puts` address was 5 bytes, while the others were 6 bytes.

I needed to make them all 6 bytes because I wanted the final 1 byte and 1 nibble.

I realized that the place where I used `recvline` was adding `\n`.

I think I changed it so that it removes the extra byte and does not leave the newline there.

I mean this part of the code:

`leak_puts = u64(p.recv(7)[:-1].ljust(8, b'\x00'))`

I fixed it with this, and finally I got a shell and obtained the flag.

If you read the code, I think you will understand it. If not, you can ask an AI about it.

## Challenge 10 — The Final Challenge

This challenge

has Canary enabled,

and NX enabled,

and Partial RELRO.

There is also one important point:

it is a static binary.

What does that mean?

It means the program contains all the functions and tools it needs; it does not need to load them from an external file.

That means we cannot rely on a separate libc file.

`ropper -f`

The program contains everything it needs.

The good thing is that although the canary is enabled, the `main` function does not check the canary.

That is useful for us because we do not need to find the canary value and include it.

To be honest, this question is confusing. I had to watch a lesson about it before coming back.

This challenge has several solutions. I first considered using

`mprotect`,

which is a function that can make part of the program memory executable.

It takes three arguments.

The first is the page that will have its permissions changed.

To see the page size on our local machine, we can use the command

`getconf PAGESIZE`

To explain what a PAGE is:

the system does not decide arbitrarily which parts of a program are writable, readable, or executable. These permissions are applied in page-sized blocks.

You can imagine that everything is written on sheets of paper. If the first sheet—the first PAGE—is executable, then that whole sheet is executable.

You cannot make one part of a PAGE executable and another part of the same PAGE only readable.

The permissions apply to the whole page.

In other words, the parts of that page share the same permissions.

You can read more about this for further information.

`When I run this command,`

I see that the page size is 4096 bytes.

That number is the number of bytes in one page.

This is for the local machine. To check the remote machine, look at the function

`make-stack-executable`.

It specifies the page size itself. If we print the address and look for it, we see

`0x1000`

which is equal to

4096.

So this is our second argument,

because, as I said, the second argument is the size in bytes.

This is the size of each page.

![image/23.png](image/23.png)

That is,

the second argument specifies how much memory we want to make readable.

Finally, the third argument is the permission value, which adds up to 7:

1 for writing,

2 for reading,

4 for executing,

which gives us 7 in total.

We now have two arguments:

the second one is

`0x1000`,

and the third one is

`7`.

The first argument causes a problem. We want to make that address executable, but because both ASLR and PIE are enabled, we cannot provide the address directly.

So we need to obtain a leak somehow.

Honestly, I decided to use another method, because the method I ended up using was much simpler and easier to understand.

I used the `execve` method.

Here is a brief explanation of what I did.

I did not know this from the beginning. I understood what was happening by researching and looking at other people’s code.

We need six gadgets:

`rdi, rsi, rdx, rax, mov qword ptr [rsi], rax`

and an address that is writable.

I opened GDB and used the `vm` command to see which addresses were writable and readable.

You can choose an address somewhere in the middle of that region. Any suitable place in the middle works.

`execve` takes three arguments, which is why we use the three arguments passed through registers on 64-bit Linux systems.

First, in the payload, we specify where to write. I put the address we found into `rsi`.

Then we specify what to write, and I put that value into `rax`.

Next, we use `mov qword ptr [rsi], rax` to write the value in `rax` to the memory location pointed to by `rsi`.

The overall goal is to

pass `/bin/sh` to `execve()` through the syscall.

Remember that `execve` takes three arguments.

An important point is that the syscall number is passed through `rax` to tell the kernel what to execute.

For example, the number 59 tells it to execute `execve`.

In the end, I managed to get the flag. It is okay if you found this confusing; I was confused too. But with a little focus and by writing the code yourself, you can understand some of it. At least, next time you see something like this, you will know which method to use.
