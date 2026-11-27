import static org.junit.jupiter.api.Assertions.assertEquals;

import org.junit.jupiter.api.Test;

class PublicationTest {
    private static final double CENTS = 0.005;

    @Test
    void aPublicationKeepsTheCodeOfItsPublisher() {
        Publication publication = new Publication("Analitica do zentido", 15.32, 2);

        assertEquals(2, publication.getPublisherCode());
    }

    @Test
    void theAnnualFeeOfAMonthlyPublicationIsTwelveIssues() {
        Publication publication = new Publication("Analitica do zentido", 15.32, 2);

        publication.calculateAnnualFee();

        assertEquals(183.84, publication.getAnnualFee(), CENTS);
    }

    @Test
    void aWeeklyPublicationPaysFiftyTwoIssuesAndTheirDeliveries() {
        WeeklyPublication publication =
                new WeeklyPublication("Engenharia da Engenharia", 1000.32, 1);

        publication.calculateDeliveryFees();
        publication.calculateAnnualFee();

        assertEquals(50.016, publication.getDeliveryFee(), CENTS);
        assertEquals((1000.32 + 50.016) * 52, publication.getAnnualFee(), CENTS);
    }
}
