import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class AnimalHierarchyTest {

    @Test
    void aMammalLivesOnLand() {
        Mammal bear = new Mammal("Urso-do-canadá", "Vermelho", "Mel", 180, 0.5, 4);

        assertEquals("Terra", bear.getEnvironment());
        assertEquals("Mel", bear.getFood());
        assertEquals(4, bear.getLegs());
    }

    @Test
    void aFishIsGreyLivesInTheSeaAndHasNoLegs() {
        Fish shark = new Fish("Tubarão", "Barbatanas e cauda.", 300, 1.5);

        assertEquals("Cinzenta", shark.getColour());
        assertEquals("Mar", shark.getEnvironment());
        assertEquals(0, shark.getLegs());
        assertEquals("Barbatanas e cauda.", shark.getFeature());
    }
}
