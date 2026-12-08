import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class FareCalculatorPublicTest {
    @Test
    @DisplayName("taxiFare: 기본 거리 이내는 기본 요금 4800원이다")
    void taxiFareWithinBase() {
        assertEquals(4800, FareCalculator.taxiFare(1000));
    }

    @Test
    @DisplayName("taxiFare: 기본 거리를 1미터라도 넘으면 100원이 더해진다")
    void taxiFareJustOverBase() {
        assertEquals(4900, FareCalculator.taxiFare(1601));
    }

    @Test
    @DisplayName("taxiFare: 추가 거리는 131미터 단위로 올림하여 계산한다")
    void taxiFareRoundsUpUnits() {
        assertEquals(5900, FareCalculator.taxiFare(3000));
    }

    @Test
    @DisplayName("isMemberPrice: 정가의 70퍼센트와 같으면 true다")
    void memberPriceExact() {
        assertTrue(FareCalculator.isMemberPrice(10000, 7000));
    }

    @Test
    @DisplayName("isMemberPrice: 70퍼센트와 1원이라도 다르면 false다")
    void memberPriceOffByOne() {
        assertFalse(FareCalculator.isMemberPrice(10000, 7001));
    }

    @Test
    @DisplayName("earnedPoints: 결제 금액의 5퍼센트를 포인트로 준다")
    void pointsBasic() {
        assertEquals(500, FareCalculator.earnedPoints(10000));
    }

    @Test
    @DisplayName("earnedPoints: 원 미만은 버린다")
    void pointsTruncate() {
        assertEquals(49, FareCalculator.earnedPoints(999));
    }
}
