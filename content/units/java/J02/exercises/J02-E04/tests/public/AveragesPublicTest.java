import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class AveragesPublicTest {
    private static final double DELTA = 1e-6;

    @Test
    @DisplayName("average3: 나누어떨어지는 평균을 구한다")
    void average3Even() {
        assertEquals(3.0, Averages.average3(3, 3, 3), DELTA);
    }

    @Test
    @DisplayName("average3: 나누어떨어지지 않으면 소수 부분까지 반환한다")
    void average3KeepsFraction() {
        assertEquals(7.0 / 3, Averages.average3(1, 2, 4), DELTA);
    }

    @Test
    @DisplayName("averageOfTwo: 합이 홀수이면 .5가 남는다")
    void averageOfTwoHalf() {
        assertEquals(1.5, Averages.averageOfTwo(1, 2), DELTA);
    }

    @Test
    @DisplayName("averageOfTwo: 합이 int 범위를 넘어도 정확하다")
    void averageOfTwoLargeSum() {
        assertEquals(2_000_000_000.0, Averages.averageOfTwo(2_000_000_000, 2_000_000_000), DELTA);
    }

    @Test
    @DisplayName("ratioPercent: 25퍼센트처럼 나누어떨어지는 비율을 구한다")
    void ratioQuarter() {
        assertEquals(25.0, Averages.ratioPercent(1, 4), DELTA);
    }

    @Test
    @DisplayName("ratioPercent: 소수 부분이 있는 비율까지 반환한다")
    void ratioKeepsFraction() {
        assertEquals(200.0 / 3, Averages.ratioPercent(2, 3), DELTA);
    }

    @Test
    @DisplayName("ratioPercent: 전체와 같으면 100.0이다")
    void ratioFull() {
        assertEquals(100.0, Averages.ratioPercent(100, 100), DELTA);
    }
}
