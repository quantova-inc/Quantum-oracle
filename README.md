# Quantum Oracle

Ranks blockchains on the post quantum cryptography in the build their mainnet
is actually running.

Read from live code. Not from roadmaps or websites.

By GLERX, glerx.com

## Method

Ask the network what it runs, through several independent operators. Read the
source at that exact commit. A scheme counts only where both agree.

Merged but absent from the running build is recorded as merged, not as live.

## What it refuses

A name is not a scheme. In testing this found LMS inside the word realms,
Falcon in a sentence about a bird, Kyber in a currency exchange, SHA-1 in a
test parameter. Each would have shipped as fact about a chain.

So a hit is confirmed three ways or dropped.

    path          a file called falconWrapper, a directory called crypto/mldsa
    build file    a library that really implements it, not one sharing a name
    content       named as an identifier beside signing or key handling

Vendored code, test fixtures, fuzz corpora and documentation are all refused.
The number dropped is published beside the number kept.

## Ten layers

    account signatures        consensus and block production
    key exposure              contracts and verification
    proofs and privacy        data availability
    bridges and settlement    node transport
    wallet recovery           hash strength

A chain signing with a lattice scheme and electing blocks with a classical
random function has not moved. Signing kits are read too, because a node that
verifies lattice signatures protects nobody if every wallet signs on a curve.

A chain carries its weakest bridge, not its best.

## Check any figure yourself

Each finding carries the repo, commit, path, scheme and git blob hash.

    git ls-remote https://github.com/OWNER/NAME | grep COMMIT
    curl -s https://raw.githubusercontent.com/OWNER/NAME/COMMIT/PATH \
      | git hash-object --stdin

The hash matches or it does not. No cooperation from this index needed.

## Eight gates, no override

A chain failing one gets no figure, with the reason printed instead.

    stack was opened          evidence carries a receipt
    crypto repos reached      score follows the evidence
    tier was observed         signing kit was read
    negative control holds    both readers agree

A second reader shares no code with the first and reaches files by a different
route. Where they disagree, the figure is withheld.

## Live socket

    ws://HOST:8778/          whole index on connect, then every change
    ws://HOST:8778/summary   one line per network

No account, no key.

## Run it

    python3 quantum_oracle.py           every network
    python3 quantum_oracle.py bitcoin   one network
    python3 quantum_test.py             the gate suite
    python3 quantum_stream.py           the socket

Standard library only. No credential anywhere.

## Licence

Apache 2.0
