import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ParcelFeeHiddenTest {
    @Test
    @DisplayName("totalFee: 모든 등급과 지역 조합에서 기본 요금과 지역 요금을 더한다")
    void everySizeAndRegionCombination() {
        char[] sizes = {'S', 'M', 'L'};
        int[][] expected = {
                // 지역 1, 2, 3, 4, 5
                {3000, 3000, 4000, 4000, 6000},   // S
                {4000, 4000, 5000, 5000, 7000},   // M
                {6000, 6000, 7000, 7000, 9000},   // L
        };
        for (int s = 0; s < sizes.length; s++) {
            for (int region = 1; region <= 5; region++) {
                assertEquals(expected[s][region - 1], ParcelFee.totalFee(sizes[s], region, 1),
                        "등급 " + sizes[s] + ", 지역 " + region + ", 1kg");
            }
        }
    }

    @Test
    @DisplayName("totalFee: 5kg까지는 무게 요금이 없고 6kg부터 1000원이 붙는다")
    void weightBoundaryAtFive() {
        assertEquals(3000, ParcelFee.totalFee('S', 1, 1), "1kg");
        assertEquals(3000, ParcelFee.totalFee('S', 1, 5), "5kg");
        assertEquals(4000, ParcelFee.totalFee('S', 1, 6), "6kg");
    }

    @Test
    @DisplayName("totalFee: 10kg까지는 1000원이고 11kg부터 2000원이 붙는다")
    void weightBoundaryAtTen() {
        assertEquals(4000, ParcelFee.totalFee('S', 1, 10), "10kg");
        assertEquals(5000, ParcelFee.totalFee('S', 1, 11), "11kg");
    }

    @Test
    @DisplayName("totalFee: 20kg까지는 2000원이고 21kg부터 4000원이 붙는다")
    void weightBoundaryAtTwenty() {
        assertEquals(5000, ParcelFee.totalFee('S', 1, 20), "20kg");
        assertEquals(7000, ParcelFee.totalFee('S', 1, 21), "21kg");
    }

    @Test
    @DisplayName("totalFee: 최대 무게 30kg은 허용하고 가장 비싼 조합을 계산한다")
    void maximumWeightAndMostExpensiveCombination() {
        assertEquals(7000, ParcelFee.totalFee('S', 1, 30), "S, 지역 1, 30kg");
        assertEquals(13000, ParcelFee.totalFee('L', 5, 30), "L 6000 + 지역 5 3000 + 30kg 4000");
    }

    @Test
    @DisplayName("totalFee: 허용 범위를 벗어난 무게는 -1을 반환한다")
    void weightOutOfRangeIsInvalid() {
        assertEquals(-1, ParcelFee.totalFee('M', 1, 0), "0kg");
        assertEquals(-1, ParcelFee.totalFee('M', 1, -3), "음수 무게");
        assertEquals(-1, ParcelFee.totalFee('M', 1, 31), "31kg");
    }

    @Test
    @DisplayName("totalFee: 정의되지 않은 지역 코드는 -1을 반환한다")
    void undefinedRegionIsInvalid() {
        assertEquals(-1, ParcelFee.totalFee('M', 0, 3), "지역 0");
        assertEquals(-1, ParcelFee.totalFee('M', 6, 3), "지역 6");
        assertEquals(-1, ParcelFee.totalFee('M', -1, 3), "지역 -1");
        assertEquals(-1, ParcelFee.totalFee('L', 6, 25), "지역 6, 25kg");
    }

    @Test
    @DisplayName("baseFee, totalFee: 소문자와 공백은 정의되지 않은 등급이다")
    void lowerCaseAndSpaceAreUndefinedSizes() {
        assertEquals(-1, ParcelFee.baseFee('s'), "baseFee('s')");
        assertEquals(-1, ParcelFee.baseFee(' '), "baseFee(' ')");
        assertEquals(-1, ParcelFee.totalFee('m', 1, 3), "totalFee('m', ...)");
    }

    @Test
    @DisplayName("totalFee: 나머지 입력이 유효해도 등급이 정의되지 않았으면 합계가 아니라 -1이다")
    void invalidSizeWithOtherwiseValidInputs() {
        assertEquals(-1, ParcelFee.totalFee('Z', 5, 30));
    }

    @Test
    @DisplayName("totalFee: 입력이 둘 이상 정의되지 않아도 -1이다")
    void severalInvalidInputs() {
        assertEquals(-1, ParcelFee.totalFee('X', 9, 99));
        assertEquals(-1, ParcelFee.totalFee('L', 9, 0));
    }
}
