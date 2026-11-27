import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class AnimalHierarchyTest {

    @Test
    void anAnimalHasTheLegsItIsGiven() {
        Animal snake = new Animal("Cobra", "Verde", "Terra", 120, 1.0, 0);

        assertEquals(0, snake.legs);
    }

    @Test
    void aMammalHasItsLegsAndLivesOnLand() {
        Mammal bear = new Mammal("Urso-do-canadá", "Vermelho", "Mel", 180, 5, 4);

        assertEquals(4, bear.legs);
        assertEquals("Terra", bear.environment);
    }

    @Test
    void aFishHasNoLegsAndLivesInTheSea() {
        Fish shark = new Fish("Tubarão", "Barbatanas e cauda.", 300, 1.5);

        assertEquals(0, shark.legs);
        assertEquals("mar", shark.environment);
    }
}
