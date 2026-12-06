import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ScoreStatsHiddenTest {
    @Test
    @DisplayName("max: 최댓값이 마지막 위치에 있어도 찾는다")
    void maxAtLastIndex() {
        assertEquals(100, ScoreStats.max(new int[]{10, 20, 30, 100}));
    }

    @Test
    @DisplayName("max: 최댓값이 첫 위치에 있어도 찾는다")
    void maxAtFirstIndex() {
        assertEquals(88, ScoreStats.max(new int[]{88, 20, 30, 40}));
    }

    @Test
    @DisplayName("max: 길이 1 배열은 그 원소를 반환한다")
    void maxOfSingle() {
        assertEquals(0, ScoreStats.max(new int[]{0}));
        assertEquals(73, ScoreStats.max(new int[]{73}));
    }

    @Test
    @DisplayName("max: 모두 같은 값이거나 최댓값이 중복되어도 그 값을 반환한다")
    void maxWithDuplicates() {
        assertEquals(60, ScoreStats.max(new int[]{60, 60, 60}));
        assertEquals(90, ScoreStats.max(new int[]{90, 40, 90}));
    }

    @Test
    @DisplayName("max: 원본 배열의 순서를 바꾸지 않는다")
    void maxKeepsOriginalOrder() {
        int[] scores = {70, 95, 80, 60};
        ScoreStats.max(scores);
        assertArrayEquals(new int[]{70, 95, 80, 60}, scores);
    }

    @Test
    @DisplayName("average: 정수 나눗셈이 아닌 실수 평균을 반환한다")
    void averageIsNotIntegerDivision() {
        assertEquals(0.5, ScoreStats.average(new int[]{0, 1}), 1e-9);
        assertEquals(66.666666666666, ScoreStats.average(new int[]{100, 50, 50}), 1e-9);
    }

    @Test
    @DisplayName("average: 길이 1 배열은 그 원소 값과 같다")
    void averageOfSingle() {
        assertEquals(100.0, ScoreStats.average(new int[]{100}), 1e-9);
        assertEquals(0.0, ScoreStats.average(new int[]{0}), 1e-9);
    }

    @Test
    @DisplayName("average: 빈 배열은 NaN이 아니라 0.0이다")
    void averageOfEmptyIsZero() {
        double result = ScoreStats.average(new int[0]);
        assertFalse(Double.isNaN(result));
        assertEquals(0.0, result, 1e-9);
    }

    @Test
    @DisplayName("average: 많은 만점 성적에서도 합이 올바르다")
    void averageOfManyMaxScores() {
        int[] scores = new int[1000];
        java.util.Arrays.fill(scores, 100);
        assertEquals(100.0, ScoreStats.average(scores), 1e-9);
    }

    @Test
    @DisplayName("countAtLeast: 기준과 같은 점수도 센다")
    void countAtLeastIncludesEqual() {
        assertEquals(2, ScoreStats.countAtLeast(new int[]{59, 60, 61}, 60));
    }

    @Test
    @DisplayName("countAtLeast: 중복된 값은 각각 센다")
    void countAtLeastCountsDuplicates() {
        assertEquals(4, ScoreStats.countAtLeast(new int[]{80, 80, 70, 80, 80}, 80));
    }

    @Test
    @DisplayName("countAtLeast: 기준이 0이면 전부, 기준이 101이면 하나도 세지 않는다")
    void countAtLeastExtremeThresholds() {
        int[] scores = {0, 50, 100};
        assertEquals(3, ScoreStats.countAtLeast(scores, 0));
        assertEquals(0, ScoreStats.countAtLeast(scores, 101));
        assertEquals(1, ScoreStats.countAtLeast(scores, 100));
    }

    @Test
    @DisplayName("countAtLeast: 원본 배열을 바꾸지 않는다")
    void countAtLeastKeepsOriginal() {
        int[] scores = {90, 10, 50};
        ScoreStats.countAtLeast(scores, 50);
        ScoreStats.average(scores);
        assertArrayEquals(new int[]{90, 10, 50}, scores);
    }
}
