import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class FareCalculatorHiddenTest {
    @Test
    @DisplayName("taxiFare: 0미터와 기본 거리 1600미터는 모두 4800원이다")
    void taxiFareBaseBoundary() {
        assertEquals(4800, FareCalculator.taxiFare(0), "0미터");
        assertEquals(4800, FareCalculator.taxiFare(1600), "1600미터");
    }

    @Test
    @DisplayName("taxiFare: 추가 거리 131미터는 100원, 132미터는 200원이다")
    void taxiFareUnitBoundary() {
        assertEquals(4900, FareCalculator.taxiFare(1731), "1731미터");
        assertEquals(5000, FareCalculator.taxiFare(1732), "1732미터");
        assertEquals(5000, FareCalculator.taxiFare(1862), "1862미터");
        assertEquals(5100, FareCalculator.taxiFare(1863), "1863미터");
    }

    @Test
    @DisplayName("taxiFare: 최대 거리 1,000,000미터는 767000원이다")
    void taxiFareMaximum() {
        assertEquals(767000, FareCalculator.taxiFare(1_000_000));
    }

    @Test
    @DisplayName("isMemberPrice: 정가와 결제액이 모두 0이면 true, 결제액이 1원이면 false다")
    void memberPriceZero() {
        assertTrue(FareCalculator.isMemberPrice(0, 0), "0, 0");
        assertFalse(FareCalculator.isMemberPrice(0, 1), "0, 1");
    }

    @Test
    @DisplayName("isMemberPrice: 70퍼센트가 원 단위로 떨어지지 않으면 어떤 결제액도 false다")
    void memberPriceFractional() {
        assertFalse(FareCalculator.isMemberPrice(105, 73), "105원의 70퍼센트는 73.5원, 결제액 73");
        assertFalse(FareCalculator.isMemberPrice(105, 74), "결제액 74");
        assertFalse(FareCalculator.isMemberPrice(333, 233), "333원의 70퍼센트는 233.1원, 결제액 233");
    }

    @Test
    @DisplayName("isMemberPrice: 최대 금액 20,000,000원의 70퍼센트는 14,000,000원이다")
    void memberPriceMaximum() {
        assertTrue(FareCalculator.isMemberPrice(20_000_000, 14_000_000), "일치");
        assertFalse(FareCalculator.isMemberPrice(20_000_000, 13_999_999), "1원 부족");
    }

    @Test
    @DisplayName("earnedPoints: 0원과 20원 미만은 0포인트, 20원은 1포인트다")
    void pointsSmallValues() {
        assertEquals(0, FareCalculator.earnedPoints(0), "0원");
        assertEquals(0, FareCalculator.earnedPoints(19), "19원");
        assertEquals(1, FareCalculator.earnedPoints(20), "20원");
    }

    @Test
    @DisplayName("earnedPoints: 최대 금액 20,000,000원은 1,000,000포인트다")
    void pointsMaximum() {
        assertEquals(1_000_000, FareCalculator.earnedPoints(20_000_000));
    }

    @Test
    @DisplayName("earnedPoints: 5퍼센트가 정수로 떨어지지 않는 값은 버림한다")
    void pointsFractional() {
        assertEquals(617, FareCalculator.earnedPoints(12345));
    }
}
