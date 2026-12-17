# =============================================================
# FILE: Makefile
#
# DESCRIPTION:
# Build the Deluxe Edition capstone ROM for Atari Hacking.
# =============================================================

PYTHON := python3
PATCH := deluxe
ROM := SimpleInvaders-deluxe.bin
SYM := SimpleInvaders-deluxe.sym
ORIGINAL := ../../roms/SimpleInvaders.bin
PATCHER := ../../tools/patch_rom.py
ORIGINAL_SYM := ../../roms/SimpleInvaders.sym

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
