
# ASLR applied at runtime, not a build property

CC      ?= gcc
CFLAGS  ?= -O0 -no-pie -fno-pic -fno-stack-protector
LDFLAGS ?= -no-pie
CRACKME ?= crackme

$(CRACKME): $(CRACKME).c
	$(CC) $(CFLAGS) $(LDFLAGS) -o $@ $<

.PHONY: clean
clean:
	rm -f $(CRACKME)
