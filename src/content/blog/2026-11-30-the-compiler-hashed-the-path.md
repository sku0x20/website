---
title: "The Compiler Hashed the Path"
description: "Field firmware with no build in git, rebuilt in Docker. The bar was identical bytes, so a new build could be proven safe for the field without flashing a single hub. The last 2,690 bytes came down to the path of an old workspace."
date: "Nov 30, 2026"
tags: ["firmware", "reproducible builds", "Meson", "Docker"]
---

Our hubs run firmware that was built on one developer's machine, inside an IDE. The source was in git. The build wasn't: no build files, no CI, and nobody sure which compiler it used. The old IDE workspace lived in another repo, with 1.4 GB of SDKs committed and the source found through a GUI path variable.

I was bored and had some tokens left. How hard could it be to build it again, with Claude?

What I really wanted was to iterate fast: change something, build, get the same result every time. And I didn't want TI's toolchain on my Mac. In Docker it stays contained: nothing installed, nothing left behind, the same build on any machine.

So the build was written again from the raw source, in a new repo where source and build live together: Meson and Ninja inside a Docker image, with the compiler, SDK and RTOS pinned.

---

## Identical, So It Can't Brick

A new build that compiles proves nothing about the hubs in the field. One wrong flag or define, and an update can brick devices in people's homes. Flashing a board tells you it boots, not that every code path behaves the same.

So I asked Claude: can we make it byte identical? If the new build gives the exact binary that's already running in the field, we know statically that it's safe. No board needed. Identical bytes prove every stage at once: compiler, flags, defines, SDK, RTOS, linker and signing.

## Functions First

I was skeptical that byte for byte was possible, so the first pass was softer: match the functions.

The first rebuild came out at 148,044 bytes. The field binary is 158,264. Every address moves when sizes differ, so whole files can't be compared. Instead, each function was compared on its own, with the address bytes masked out.

The vendor's SDK libraries are prebuilt, so they had to match. They did, every time, which showed the masking worked. The C runtime didn't, which meant the field used a different compiler version. The old IDE project named it, along with the optimization flag. With those, every function matched: 1,351 of 1,351.

The file still differed by 2,690 bytes.

## The Compiler Hashed the Path

I'd told Claude the compiler might bake path prefixes in. It was close: all 2,690 bytes were in where constant data landed. This compiler names its string sections with a hash of the source file's path, exactly as passed on the command line. Same file, different path string, different name. The linker sorts equal-size sections by name, so the data moves.

So the build had to compile from the old machine's paths. Two guesses at where that workspace lived left 2,482 and 2,801 bytes different. The path in the old README left 44.

The last 44 were link order. Sections with the same name are ordered by object file path. The IDE named its objects `./…`, and `./` sorts before the SDK's `/opt`. Relinking with IDE-style names gave an identical image. The signature matched too.

## What It Bought

How hard could it be? About a day of work, in two sittings a week apart. Both times, I was bored and had tokens left.

The old build depended on one developer's machine, down to the name of a folder. The new one depends on nothing outside the repo. CI builds every push to main. A release is a GitHub workflow: pick the product and the firmware version, and it builds the release in about a minute. The same commit gives the same binary, on any machine.

A release from that workflow then went to a field hub over the air, and it installs and runs.

The old paths are only needed for the proof. A normal build differs only in that data order; every function is the same.

It also made the next step possible. The toolchain was bumped to a current compiler, and the image now builds on both amd64 and arm64, with identical output on each. But a new compiler changes every function, so the field binary can't vouch for it anymore.
