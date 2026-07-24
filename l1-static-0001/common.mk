# common.mk -- shared build rules for all crackmes.
#
# Encodes the project's PINNED build config in one place so per-crackme
# Makefiles stay trivial. A crackme that is *about* a build property (PIE,
# stripping, ...) overrides the relevant variable before `include ../../common.mk`.
#
# NOTE: ASLR is deliberately absent -- it is a RUN-time setting applied by the
# runner (setarch -R), not a build flag.

CC      ?= gcc
CFLAGS  ?= -O0 -no-pie -fno-pic -fno-stack-protector
LDFLAGS ?= -no-pie
CRACKME ?= crackme

$(CRACKME): $(CRACKME).c
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ $<

.PHONY: clean
clean:
	rm -f $(CRACKME)
