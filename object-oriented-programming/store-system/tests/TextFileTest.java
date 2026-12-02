import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;

import java.io.IOException;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.StandardCharsets;
import java.nio.file.FileSystemException;
import java.nio.file.Files;
import java.nio.file.NoSuchFileException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.stream.Collectors;
import java.util.stream.Stream;

/** Replacing a file in one step: it holds what it held before or all the new lines. */
class TextFileTest {
    @TempDir Path folder;

    private List<String> names() throws IOException {
        try (Stream<Path> files = Files.list(folder)) {
            return files.map(file -> file.getFileName().toString())
                    .sorted()
                    .collect(Collectors.toList());
        }
    }

    @Test
    void theLinesAreWrittenInUtf8AndReadBack() throws IOException {
        Path file = folder.resolve("menu.txt");
        List<String> lines = Arrays.asList("Litrão", "", "🍺");

        TextFile.replace(file, lines);

        assertEquals(
                "Litrão\n\n🍺\n", new String(Files.readAllBytes(file), StandardCharsets.UTF_8));
        assertEquals(lines, TextFile.read(file));
        assertEquals(Collections.singletonList("menu.txt"), names());
    }

    @Test
    void aWriteThatFailsHalfwayLeavesTheOldFileAndNoOther() throws IOException {
        Path file = folder.resolve("menu.txt");
        TextFile.replace(file, Collections.singletonList("the old menu"));
        // Half of a character that takes two: the encoder stops at it, after many lines were
        // written.
        List<String> lines = new ArrayList<>(Collections.nCopies(100_000, "a new line"));
        lines.add("\uD83C");

        assertThrows(CharacterCodingException.class, () -> TextFile.replace(file, lines));

        assertEquals(Collections.singletonList("the old menu"), TextFile.read(file));
        assertEquals(Collections.singletonList("menu.txt"), names());
    }

    @Test
    void whatAStoppedProgramHadWrittenDoesNotGetInTheWay() throws IOException {
        Path file = folder.resolve("menu.txt");
        TextFile.replace(file, Collections.singletonList("the old menu"));
        Files.write(folder.resolve("menu.txt.tmp"), new byte[5000]);

        assertEquals(Collections.singletonList("the old menu"), TextFile.read(file));
        TextFile.replace(file, Collections.singletonList("the new menu"));

        assertEquals(Collections.singletonList("the new menu"), TextFile.read(file));
        assertEquals(Collections.singletonList("menu.txt"), names());
    }

    @Test
    void aLinkGoesOnPointingToTheFileThatWasReplaced() throws IOException {
        Path file = folder.resolve("menu.txt");
        Path link = folder.resolve("today.txt");
        TextFile.replace(file, Collections.singletonList("the old menu"));
        Files.createSymbolicLink(link, file);

        TextFile.replace(link, Collections.singletonList("the new menu"));

        assertTrue(Files.isSymbolicLink(link));
        assertEquals(Collections.singletonList("the new menu"), TextFile.read(file));
    }

    @Test
    void aFolderIsNotReplacedAndAMissingOneIsNotCreated() throws IOException {
        Path missing = folder.resolve("no-such-folder").resolve("menu.txt");
        List<String> lines = Collections.singletonList("a line");

        assertThrows(FileSystemException.class, () -> TextFile.replace(folder, lines));
        assertThrows(NoSuchFileException.class, () -> TextFile.replace(missing, lines));

        assertTrue(Files.isDirectory(folder));
        assertFalse(Files.exists(missing.getParent()));
        assertEquals(Collections.emptyList(), names());
    }
}
