import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class AveragesHiddenTest {
    private static final double DELTA = 1e-6;

    @Test
    @DisplayName("average3: 세 값이 모두 Integer.MAX_VALUE이면 그 값이다")
    void average3AllMax() {
        assertEquals(2147483647.0, Averages.average3(Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE), DELTA);
    }

    @Test
    @DisplayName("average3: 세 값이 모두 Integer.MIN_VALUE이면 그 값이다")
    void average3AllMin() {
        assertEquals(-2147483648.0, Averages.average3(Integer.MIN_VALUE, Integer.MIN_VALUE, Integer.MIN_VALUE), DELTA);
    }

    @Test
    @DisplayName("average3: 합이 int 최댓값을 넘는 경우(MAX, MAX, MIN)는 715827882.0이다")
    void average3PositiveOverflow() {
        assertEquals(715827882.0, Averages.average3(Integer.MAX_VALUE, Integer.MAX_VALUE, Integer.MIN_VALUE), DELTA);
    }

    @Test
    @DisplayName("average3: 합이 int 최솟값보다 작은 경우(MIN, MIN, MAX)는 -715827883.0이다")
    void average3NegativeOverflow() {
        assertEquals(-715827883.0, Averages.average3(Integer.MIN_VALUE, Integer.MIN_VALUE, Integer.MAX_VALUE), DELTA);
    }

    @Test
    @DisplayName("average3: 음수 평균도 소수 부분을 버리지 않는다")
    void average3NegativeFraction() {
        assertEquals(-7.0 / 3, Averages.average3(-1, -2, -4), DELTA);
    }

    @Test
    @DisplayName("average3: 모두 0이면 0.0이다")
    void average3Zero() {
        assertEquals(0.0, Averages.average3(0, 0, 0), DELTA);
    }

    @Test
    @DisplayName("averageOfTwo: 두 값이 모두 Integer.MIN_VALUE이면 그 값이다")
    void averageOfTwoNegativeOverflow() {
        assertEquals(-2147483648.0, Averages.averageOfTwo(Integer.MIN_VALUE, Integer.MIN_VALUE), DELTA);
    }

    @Test
    @DisplayName("averageOfTwo: MAX와 MIN의 평균은 -0.5다")
    void averageOfTwoMaxMin() {
        assertEquals(-0.5, Averages.averageOfTwo(Integer.MAX_VALUE, Integer.MIN_VALUE), DELTA);
    }

    @Test
    @DisplayName("averageOfTwo: 음수 값의 .5 평균을 구한다")
    void averageOfTwoNegativeHalf() {
        assertEquals(-3.5, Averages.averageOfTwo(-3, -4), DELTA);
    }

    @Test
    @DisplayName("ratioPercent: 1/8은 12.5퍼센트다")
    void ratioOneEighth() {
        assertEquals(12.5, Averages.ratioPercent(1, 8), DELTA);
    }

    @Test
    @DisplayName("ratioPercent: part가 0이면 0.0이다")
    void ratioZero() {
        assertEquals(0.0, Averages.ratioPercent(0, 5), DELTA);
    }

    @Test
    @DisplayName("ratioPercent: part * 100이 int 범위를 넘는 큰 값도 정확하다")
    void ratioLargeValues() {
        assertEquals(50.0, Averages.ratioPercent(1_000_000_000, 2_000_000_000), DELTA);
        assertEquals(100.0, Averages.ratioPercent(Integer.MAX_VALUE, Integer.MAX_VALUE), DELTA);
    }
}
