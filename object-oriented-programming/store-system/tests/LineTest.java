import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.Test;

/** When the menus use colours, and what a coloured line is made of. */
class LineTest {

    @Test
    void coloursNeedATerminalAndNoColorTurnsThemOff() {
        assertTrue(Line.coloursWanted(null, true));
        assertTrue(Line.coloursWanted("", true));
        assertFalse(Line.coloursWanted("1", true));
        assertFalse(Line.coloursWanted(null, false));
    }

    @Test
    void aColouredLineIsThePlainLineBetweenTwoEscapeSequences() {
        assertEquals("|   Sale made.|", Line.paint(false, "32", "Sale made."));
        assertEquals("\u001B[32m|   Sale made.|\u001B[0m", Line.paint(true, "32", "Sale made."));
    }
}
