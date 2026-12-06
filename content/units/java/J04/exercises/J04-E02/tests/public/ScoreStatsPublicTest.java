import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ScoreStatsPublicTest {
    @Test
    @DisplayName("max: 여러 성적 중 최댓값을 반환한다")
    void maxOfSeveral() {
        assertEquals(95, ScoreStats.max(new int[]{70, 95, 80, 60}));
    }

    @Test
    @DisplayName("average: 나누어떨어지는 평균을 구한다")
    void averageEvenly() {
        assertEquals(80.0, ScoreStats.average(new int[]{70, 80, 90}), 1e-9);
    }

    @Test
    @DisplayName("average: 나누어떨어지지 않으면 소수 부분까지 반환한다")
    void averageKeepsFraction() {
        assertEquals(85.5, ScoreStats.average(new int[]{80, 91}), 1e-9);
    }

    @Test
    @DisplayName("countAtLeast: 기준 점수 이상인 개수를 센다")
    void countAtLeastBasic() {
        assertEquals(3, ScoreStats.countAtLeast(new int[]{50, 60, 70, 80, 90}, 70));
    }

    @Test
    @DisplayName("빈 배열: max는 -1, average는 0.0, countAtLeast는 0")
    void emptyArray() {
        int[] empty = new int[0];
        assertEquals(-1, ScoreStats.max(empty));
        assertEquals(0.0, ScoreStats.average(empty), 1e-9);
        assertEquals(0, ScoreStats.countAtLeast(empty, 60));
    }
}
