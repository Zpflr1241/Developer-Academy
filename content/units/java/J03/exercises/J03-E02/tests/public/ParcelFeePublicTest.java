import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ParcelFeePublicTest {
    @Test
    @DisplayName("baseFee: S, M, L 등급의 기본 요금을 반환한다")
    void baseFeeOfEachSize() {
        assertEquals(3000, ParcelFee.baseFee('S'), "S 등급은 3000원");
        assertEquals(4000, ParcelFee.baseFee('M'), "M 등급은 4000원");
        assertEquals(6000, ParcelFee.baseFee('L'), "L 등급은 6000원");
    }

    @Test
    @DisplayName("baseFee: 정의되지 않은 등급이면 -1을 반환한다")
    void baseFeeOfUnknownSize() {
        assertEquals(-1, ParcelFee.baseFee('X'));
    }

    @Test
    @DisplayName("totalFee: 수도권의 가벼운 소포는 기본 요금만 받는다")
    void lightParcelInCapital() {
        assertEquals(4000, ParcelFee.totalFee('M', 1, 3));
    }

    @Test
    @DisplayName("totalFee: 지방으로 가는 무거운 소포는 지역 요금과 무게 요금이 더해진다")
    void heavierParcelToProvince() {
        // L 6000 + 지역 3 -> 1000 + 7kg -> 1000
        assertEquals(8000, ParcelFee.totalFee('L', 3, 7));
    }

    @Test
    @DisplayName("totalFee: 정의되지 않은 등급이면 -1을 반환한다")
    void unknownSizeIsInvalid() {
        assertEquals(-1, ParcelFee.totalFee('X', 1, 3));
    }
}
