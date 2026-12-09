// Copyright 2024 The Go Authors. All rights reserved.
// Use of this source code is governed by a BSD-style
// license that can be found in the LICENSE file.

//go:build linux && sw64

package unix

// ioctl(2) request numbers that mkerrors.sh does not emit for sw64.
//
// sw64 inherits the Alpha/OSF ioctl encoding, so the direction and size bits
// differ from the generic Linux encoding. The values below were evaluated
// with the system C headers on sw64 (glibc 2.28) and match the numbers the
// kernel and libc use.
const (
	FIOCLEX  = 0x20006601
	FIONCLEX = 0x20006602
	FIOASYNC = 0x8004667d
	FIONBIO  = 0x8004667e
	FIONREAD = 0x4004667f
	FIOQSIZE = 0x40086680

	TIOCGETP = 0x40067408
	TIOCSETP = 0x80067409
	TIOCSETN = 0x8006740a
	TIOCSETC = 0x80067411
	TIOCGETC = 0x40067412
	TIOCGLTC = 0x40067474
	TIOCSLTC = 0x80067475
)
