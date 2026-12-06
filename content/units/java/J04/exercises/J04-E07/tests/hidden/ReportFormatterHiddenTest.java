import java.time.Duration;
import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ReportFormatterHiddenTest {
    private static final int BIG = 30_000;
    private static final Duration LIMIT = Duration.ofMillis(500);

    @Test
    @DisplayName("빈 정수 배열은 []")
    void intsToTextEmpty() {
        assertEquals("[]", ReportFormatter.intsToText(new int[0]));
    }

    @Test
    @DisplayName("원소가 하나면 구분자가 없다")
    void intsToTextSingle() {
        assertEquals("[7]", ReportFormatter.intsToText(new int[] {7}));
    }

    @Test
    @DisplayName("빈 문자열 배열은 []")
    void wordsToTextEmpty() {
        assertEquals("[]", ReportFormatter.wordsToText(new String[0]));
    }

    @Test
    @DisplayName("빈 문자열 원소도 그대로 이어 붙인다")
    void wordsToTextEmptyElement() {
        assertEquals("[, a, ]", ReportFormatter.wordsToText(new String[] {"", "a", ""}));
    }

    @Test
    @DisplayName("변환은 입력 배열을 바꾸지 않는다")
    void doesNotModifyInput() {
        int[] a = {3, 1, 2};
        String[] w = {"x", "y"};
        ReportFormatter.intsToText(a);
        ReportFormatter.wordsToText(w);
        assertArrayEquals(new int[] {3, 1, 2}, a);
        assertArrayEquals(new String[] {"x", "y"}, w);
    }

    @Test
    @DisplayName("학생이 없는 보고서는 제목 줄과 요약 줄만 있다")
    void scoreReportEmpty() {
        assertEquals("=== 빈 반 ===\n총 0명, 합계 0\n",
                ReportFormatter.scoreReport("빈 반", new String[0], new int[0]));
    }

    @Test
    @DisplayName("합계는 int 범위를 넘어도 정확하다")
    void scoreReportTotalBeyondInt() {
        String report = ReportFormatter.scoreReport("큰 점수",
                new String[] {"a", "b"}, new int[] {Integer.MAX_VALUE, Integer.MAX_VALUE});
        assertEquals("=== 큰 점수 ===\n"
                + "1. a: 2147483647\n"
                + "2. b: 2147483647\n"
                + "총 2명, 합계 4294967294\n", report);
    }

    @Test
    @DisplayName("보고서의 마지막 줄도 줄바꿈으로 끝난다")
    void scoreReportEndsWithNewline() {
        String report = ReportFormatter.scoreReport("t", new String[] {"a"}, new int[] {1});
        assertTrue(report.endsWith("합계 1\n"));
    }

    @Test
    @DisplayName("정수 30,000개 변환이 500ms 안에 끝난다")
    void intsToTextLargeInputIsFast() {
        int[] a = new int[BIG];
        for (int i = 0; i < BIG; i++) {
            a[i] = i % 1000;
        }
        String result = assertTimeoutPreemptively(LIMIT, () -> ReportFormatter.intsToText(a));
        assertTrue(result.startsWith("[0, 1, 2, 3, "));
        assertTrue(result.endsWith(", 998, 999]"));
    }

    @Test
    @DisplayName("문자열 30,000개 변환이 500ms 안에 끝난다")
    void wordsToTextLargeInputIsFast() {
        String[] w = new String[BIG];
        for (int i = 0; i < BIG; i++) {
            w[i] = "w" + i;
        }
        String result = assertTimeoutPreemptively(LIMIT, () -> ReportFormatter.wordsToText(w));
        assertTrue(result.startsWith("[w0, w1, w2, "));
        assertTrue(result.endsWith(", w29999]"));
    }

    @Test
    @DisplayName("학생 30,000명의 보고서 생성이 500ms 안에 끝난다")
    void scoreReportLargeInputIsFast() {
        String[] names = new String[BIG];
        int[] scores = new int[BIG];
        long total = 0;
        for (int i = 0; i < BIG; i++) {
            names[i] = "s" + i;
            scores[i] = i % 101;
            total += scores[i];
        }
        String result = assertTimeoutPreemptively(LIMIT, () -> ReportFormatter.scoreReport("대규모", names, scores));
        assertTrue(result.startsWith("=== 대규모 ===\n1. s0: 0\n2. s1: 1\n"));
        assertTrue(result.endsWith("30000. s29999: " + (29999 % 101) + "\n총 30000명, 합계 " + total + "\n"));
    }
}
