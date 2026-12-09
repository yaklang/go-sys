// Copyright 2024 The Go Authors. All rights reserved.
// Use of this source code is governed by a BSD-style
// license that can be found in the LICENSE file.

//go:build linux && sw64

package unix

// The syscalls below are not part of the sw64 syscall table. sw64 uses the
// Alpha/OSF-derived ABI, which predates (and never received) these calls:
//
//	Fchmodat2     (added in Linux 6.6)
//	MountSetattr  (added in Linux 5.12)
//	Mseal         (added in Linux 6.10)
//	Cachestat     (added in Linux 6.5)
//	KexecFileLoad (never wired up for this ABI)
//
// The generic Linux wrappers in zsyscall_linux.go are shared by every
// architecture, so they need a number to compile against. Mapping the calls
// to a slot past the end of the syscall table makes the wrappers return
// ENOSYS at run time, which is exactly what the kernel returns for any
// number it does not implement, and lets generic fallback logic (e.g. the
// fchmodat2 probe in Fchmodat) work unchanged.
//
// Value 0xffff is deliberately far above the largest sw64 syscall number.
const (
	SYS_FCHMODAT2      = 0xffff
	SYS_MOUNT_SETATTR  = 0xffff
	SYS_MSEAL          = 0xffff
	SYS_CACHESTAT      = 0xffff
	SYS_KEXEC_FILE_LOAD = 0xffff
)
