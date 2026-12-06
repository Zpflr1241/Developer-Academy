import org.junit.jupiter.api.*;
import static org.junit.jupiter.api.Assertions.*;

class ReportFormatterPublicTest {
    @Test
    @DisplayName("정수 배열을 대괄호와 쉼표+공백으로 이어 붙인다")
    void intsToTextBasic() {
        assertEquals("[1, 2, 3]", ReportFormatter.intsToText(new int[] {1, 2, 3}));
    }

    @Test
    @DisplayName("음수와 0이 섞인 정수 배열")
    void intsToTextNegativeAndZero() {
        assertEquals("[-5, 0, 42]", ReportFormatter.intsToText(new int[] {-5, 0, 42}));
    }

    @Test
    @DisplayName("문자열 배열을 같은 형식으로 이어 붙인다")
    void wordsToTextBasic() {
        assertEquals("[kim, lee, park]", ReportFormatter.wordsToText(new String[] {"kim", "lee", "park"}));
    }

    @Test
    @DisplayName("성적 보고서는 제목 줄, 번호가 붙은 줄들, 요약 줄로 이루어진다")
    void scoreReportBasic() {
        String expected = "=== 중간고사 ===\n"
                + "1. kim: 90\n"
                + "2. lee: 85\n"
                + "총 2명, 합계 175\n";
        assertEquals(expected, ReportFormatter.scoreReport("중간고사", new String[] {"kim", "lee"}, new int[] {90, 85}));
    }
}
