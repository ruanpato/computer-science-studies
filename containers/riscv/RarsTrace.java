import java.io.IOException;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Observer;
import rars.ErrorList;
import rars.AssemblyException;
import rars.SimulationException;
import rars.api.Options;
import rars.api.Program;
import rars.riscv.hardware.AccessNotice;
import rars.riscv.hardware.Memory;
import rars.riscv.hardware.MemoryAccessNotice;

/**
 * Runs a RISC-V assembly program in RARS and writes every memory access of the run to a trace file.
 *
 * <p>Usage: {@code rars-trace <trace file> <program.s> [other .s files]}. Standard input is passed to the
 * program, and the program's output goes to standard output. Each line of the trace is one access: the kind
 * ({@code I} for an instruction fetch, {@code R} for a data read, {@code W} for a data write), the address in
 * hexadecimal and the size in bytes, for example {@code R 0x10010000 4}. Reads made by system calls, such as
 * printing a string, are data reads.
 */
public final class RarsTrace {
    private RarsTrace() {}

    public static void main(String[] args) throws IOException {
        if (args.length < 2) {
            System.err.println("usage: rars-trace <trace file> <program.s> [other .s files]");
            System.exit(2);
        }
        Path trace = Path.of(args[0]);
        ArrayList<String> files = new ArrayList<>(List.of(args).subList(1, args.length));
        String input = new String(System.in.readAllBytes(), StandardCharsets.UTF_8);

        Program program = new Program(new Options());
        try {
            ErrorList warnings = program.assemble(files, files.get(0));
            if (warnings != null && warnings.warningsOccurred()) {
                System.err.print(warnings.generateWarningReport());
            }
        } catch (AssemblyException e) {
            System.err.print(e.errors().generateErrorReport());
            System.exit(3);
        }
        program.setup(new ArrayList<>(), input);

        List<String> accesses = new ArrayList<>();
        Observer recorder = (memory, notice) -> {
            if (notice instanceof MemoryAccessNotice access) {
                String kind = access.getAccessType() == AccessNotice.WRITE ? "W"
                        : Memory.inTextSegment(access.getAddress()) ? "I" : "R";
                accesses.add(String.format("%s 0x%08x %d", kind, access.getAddress(), access.getLength()));
            }
        };
        program.getMemory().addObserver(recorder);

        int status = 0;
        try {
            program.simulate();
            status = program.getExitCode();
        } catch (SimulationException e) {
            System.err.println("simulation error: " + e.error().generateReport());
            status = 4;
        }
        PrintStream out = new PrintStream(System.out, true, StandardCharsets.UTF_8);
        out.print(program.getSTDOUT());
        System.err.print(program.getSTDERR());
        Files.write(trace, accesses, StandardCharsets.UTF_8);
        System.exit(status);
    }
}
