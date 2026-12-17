# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the frozen-enemies hack ROM for Atari Hacking.
#
# BRIEF:
# Patches ../../../roms/SimpleInvaders.bin with the named patch and
# copies the recovered Stella symbol file next to the output ROM.
# =============================================================

PYTHON := python3
PATCH := frozen-enemies
ROM := SimpleInvaders.bin
SYM := SimpleInvaders.sym
ORIGINAL := ../../../roms/SimpleInvaders.bin
PATCHER := ../../../tools/patch_rom.py
ORIGINAL_SYM := ../../../roms/SimpleInvaders.sym

.PHONY: all clean run

all: $(ROM) $(SYM)

$(ROM): $(ORIGINAL) $(PATCHER)
	$(PYTHON) $(PATCHER) apply $(PATCH) $(ORIGINAL) $(ROM)

$(SYM): $(ORIGINAL_SYM)
	cp $(ORIGINAL_SYM) $(SYM)

run: $(ROM) $(SYM)
	stella $(ROM)

clean:
	rm -f $(ROM) $(SYM)
