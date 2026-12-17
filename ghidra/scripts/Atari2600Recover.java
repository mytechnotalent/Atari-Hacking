// Atari2600Recover.java
//
// Recover a 4K Atari 2600 ROM inside Ghidra:
//   1. Create the RAM / TIA / RIOT memory blocks for readable references.
//   2. Disassemble recursively from the reset vector at $FFFC.
//   3. Create functions for every top-level code label.
//   4. Apply the recovered labels (routines, local labels, variables, data).
//   5. Dump a symbolic listing, function table, and symbol table.
//
// Usage with analyzeHeadless:
//   analyzeHeadless <project_dir> <project_name> \
//     -import SimpleInvaders.bin \
//     -loader BinaryLoader -loader-baseAddr 0xf000 \
//     -processor 6502:LE:16:default \
//     -scriptPath ghidra/scripts \
//     -postScript Atari2600Recover.java <labels.txt> <output_dir>
//
// The labels file format is:  ADDRESS KIND NAME
// KIND is one of: reg, var, code, loc, data.

import ghidra.app.script.GhidraScript;
import ghidra.app.cmd.disassemble.DisassembleCommand;
import ghidra.program.model.address.Address;
import ghidra.program.model.address.AddressSet;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.program.model.listing.Instruction;
import ghidra.program.model.listing.Listing;
import ghidra.program.model.mem.Memory;
import ghidra.program.model.symbol.SourceType;
import ghidra.program.model.symbol.Symbol;
import ghidra.program.model.symbol.SymbolIterator;
import ghidra.program.model.symbol.SymbolTable;
import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

public class Atari2600Recover extends GhidraScript {

    private static class Label {
        long addr;
        String kind;
        String name;

        Label(long addr, String kind, String name) {
            this.addr = addr;
            this.kind = kind;
            this.name = name;
        }
    }

    private void ensureBlock(String name, long start, long size) throws Exception {
        Address a = toAddr(start);
        Memory mem = currentProgram.getMemory();
        if (mem.getBlock(a) != null) {
            return;
        }
        mem.createUninitializedBlock(name, a, size, false);
    }

    private String symbolic(Instruction ins, Map<Long, String> names) {
        String text = ins.toString();
        boolean isBit = text.startsWith("BIT");
        Matcher m = Pattern.compile("(?<!#)0x([0-9a-fA-F]+)").matcher(text);
        StringBuffer sb = new StringBuffer();
        while (m.find()) {
            long val = Long.parseLong(m.group(1), 16);
            String repl = m.group(0);
            if (names.containsKey(val)) {
                repl = names.get(val);
            }
            // TIA read/write aliasing: $0D is PF0 on write, INPT5 on read.
            if (isBit && val == 0x000DL) {
                repl = "INPT5";
            }
            m.appendReplacement(sb, Matcher.quoteReplacement(repl));
        }
        m.appendTail(sb);
        return sb.toString();
    }

    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        if (args.length < 2) {
            println("Usage: Atari2600Recover.java <labels.txt> <output_dir>");
            return;
        }
        String labelsPath = args[0];
        String outDir = args[1];

        // 1. Memory blocks for the rest of the 6507 address space.
        ensureBlock("TIA", 0x0000L, 0x40L);
        ensureBlock("RAM", 0x0080L, 0x80L);
        ensureBlock("RIOT", 0x0280L, 0x20L);

        // 2. Read the reset vector and recursively disassemble the reachable
        //    code graph (calls, jumps, branches, and fall-through).
        Memory mem = currentProgram.getMemory();
        byte lo = mem.getByte(toAddr(0xFFFCL));
        byte hi = mem.getByte(toAddr(0xFFFDL));
        int entry = (lo & 0xFF) | ((hi & 0xFF) << 8);
        println("Reset vector: $" + String.format("%04X", entry));
        Listing listing = currentProgram.getListing();
        java.util.Deque<Long> work = new java.util.ArrayDeque<>();
        java.util.Set<Long> seen = new java.util.HashSet<>();
        work.push((long) entry);
        int instructions = 0;
        while (!work.isEmpty()) {
            long a = work.pop();
            if (a < 0xF000L || a >= 0xF6FCL) {
                continue;
            }
            if (!seen.add(a)) {
                continue;
            }
            Address addr = toAddr(a);
            if (listing.getInstructionAt(addr) == null) {
                if (listing.getInstructionContaining(addr) != null) {
                    continue;
                }
                DisassembleCommand dc = new DisassembleCommand(addr, null, false);
                dc.applyTo(currentProgram, monitor);
            }
            Instruction ins = listing.getInstructionAt(addr);
            if (ins == null) {
                // CLEAN_START uses the undocumented 6507 opcode LXA #$00
                // ($AB $00). Ghidra's stock 6502 language does not decode
                // it, so skip its two bytes and keep following the code.
                byte op = mem.getByte(addr);
                if ((op & 0xFF) == 0xAB) {
                    work.push(a + 2);
                }
                continue;
            }
            instructions++;
            String mn = ins.getMnemonicString().toUpperCase();
            for (Address f : ins.getFlows()) {
                work.push(f.getOffset());
            }
            if (!mn.equals("JMP") && !mn.equals("RTS") && !mn.equals("RTI") && !mn.equals("BRK")) {
                Address next = ins.getMaxAddress().next();
                if (next != null) {
                    work.push(next.getOffset());
                }
            }
        }
        println("Instructions disassembled: " + instructions);

        // 3. Read the recovered label map.
        List<Label> labels = new ArrayList<>();
        Map<Long, String> names = new HashMap<>();
        for (String raw : Files.readAllLines(Paths.get(labelsPath))) {
            String line = raw.trim();
            if (line.isEmpty() || line.startsWith("#")) {
                continue;
            }
            String[] parts = line.split("\\s+");
            if (parts.length < 3) {
                continue;
            }
            long addr = Long.parseLong(parts[0], 16);
            Label l = new Label(addr, parts[1], parts[2]);
            labels.add(l);
            if (!names.containsKey(addr) || l.kind.equals("code")) {
                names.put(addr, l.name);
            }
        }

        // 4. Functions at top-level code labels.
        int functions = 0;
        for (Label l : labels) {
            if (!l.kind.equals("code")) {
                continue;
            }
            Address a = toAddr(l.addr);
            Function f = getFunctionAt(a);
            if (f == null) {
                try {
                    f = createFunction(a, l.name);
                } catch (Exception ex) {
                    println("createFunction failed at " + l.name + ": " + ex.getMessage());
                }
            }
            if (f != null) {
                if (l.name.equals("Start")) {
                    f.setBody(new AddressSet(toAddr(0xF000L), toAddr(0xF01DL)));
                }
                functions++;
            }
        }
        println("Functions: " + functions);

        // 5. Apply all labels that are not routine entry points.
        SymbolTable st = currentProgram.getSymbolTable();
        int added = 0;
        for (Label l : labels) {
            Address a = toAddr(l.addr);
            if (l.kind.equals("code")) {
                continue;
            }
            Symbol existing = st.getPrimarySymbol(a);
            if (existing != null && existing.getName().equals(l.name)) {
                continue;
            }
            try {
                st.createLabel(a, l.name, SourceType.USER_DEFINED);
                added++;
            } catch (Exception ex) {
                // A duplicate name at the same address is harmless.
            }
        }
        println("Labels created: " + added);

        // 6. Dump the listing, function table, and symbol table.
        File dir = new File(outDir);
        dir.mkdirs();
        File listingFile = new File(dir, "ghidra-listing.txt");
        try (BufferedWriter out = new BufferedWriter(new FileWriter(listingFile))) {
            out.write("SimpleInvaders.bin - recovered Ghidra listing\n");
            out.write("ROM base $F000, 4096 bytes\n");
            out.write("=============================================================\n\n");
            long a = 0xF000L;
            while (a <= 0xF6FBL) {
                Address addr = toAddr(a);
                Instruction ins = listing.getInstructionAt(addr);
                if (ins != null) {
                    StringBuilder bytes = new StringBuilder();
                    for (byte b : ins.getBytes()) {
                        bytes.append(String.format("%02x ", b & 0xFF));
                    }
                    out.write(String.format("%04X  %-11s %s%n",
                            a,
                            bytes.toString().trim(),
                            symbolic(ins, names)));
                    a = ins.getMaxAddress().getOffset() + 1;
                } else if ((mem.getByte(addr) & 0xFF) == 0xAB) {
                    out.write(String.format("%04X  %-11s %s%n",
                            a, "ab 00", "LXA #$00          ; undocumented, not in stock 6502.slaspec"));
                    a += 2;
                } else {
                    out.write(String.format("%04X  %-11s %s%n",
                            a, String.format("%02x", mem.getByte(addr) & 0xFF), ".byte"));
                    a += 1;
                }
            }
        }

        File functionsFile = new File(dir, "ghidra-functions.txt");
        try (BufferedWriter out = new BufferedWriter(new FileWriter(functionsFile))) {
            out.write("SimpleInvaders.bin - recovered functions\n");
            out.write("=============================================================\n\n");
            FunctionIterator fit = currentProgram.getFunctionManager().getFunctions(true);
            while (fit.hasNext()) {
                Function f = fit.next();
                out.write(String.format("%04X  %-24s %d bytes%n",
                        f.getEntryPoint().getOffset(),
                        f.getName(),
                        f.getBody().getNumAddresses()));
            }
        }

        File symbolsFile = new File(dir, "ghidra-symbols.txt");
        try (BufferedWriter out = new BufferedWriter(new FileWriter(symbolsFile))) {
            out.write("SimpleInvaders.bin - recovered symbols\n");
            out.write("=============================================================\n\n");
            SymbolIterator sit = st.getAllSymbols(true);
            List<String> lines = new ArrayList<>();
            while (sit.hasNext()) {
                Symbol s = sit.next();
                lines.add(String.format("%04X  %s",
                        s.getAddress().getOffset(), s.getName()));
            }
            Collections.sort(lines);
            for (String line : lines) {
                out.write(line + "\n");
            }
        }

        println("Wrote " + listingFile.getAbsolutePath());
    }
}
