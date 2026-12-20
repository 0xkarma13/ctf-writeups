import angr

p = angr.Project("./pwn105-1644300421555.pwn105")
state = p.factory.entry_state()

sigmr = p.factory.simgr(state)
sigmr.run()


if sigmr.deadended:
    for s in sigmr.deadended:
        inp = s.posix.dumps(0)
        out = s.posix.dumps(1)
        print(inp, out)
