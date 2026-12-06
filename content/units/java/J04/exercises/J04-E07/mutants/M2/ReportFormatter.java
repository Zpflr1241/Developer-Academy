/**
 * 배열과 보고서를 문자열로 만드는 유틸리티.
 * 반복 연결은 StringBuilder로 모으고, 같은 구조의 두 배열 변환은 한 곳에서 처리한다.
 */
public class ReportFormatter {

    // 정수 배열을 "[1, 2, 3]" 형태로 만든다.
    public static String intsToText(int[] values) {
        if (values.length == 0) {
            return "";
        }
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < values.length; i++) {
            appendSeparator(sb, i);
            sb.append(values[i]);
        }
        return sb.append(']').toString();
    }

    // 문자열 배열을 "[kim, lee]" 형태로 만든다.
    public static String wordsToText(String[] words) {
        if (words.length == 0) {
            return "";
        }
        StringBuilder sb = new StringBuilder("[");
        for (int i = 0; i < words.length; i++) {
            appendSeparator(sb, i);
            sb.append(words[i]);
        }
        return sb.append(']').toString();
    }

    // 성적 보고서를 여러 줄 문자열로 만든다.
    public static String scoreReport(String title, String[] names, int[] scores) {
        StringBuilder sb = new StringBuilder();
        sb.append("=== ").append(title).append(" ===\n");
        long total = 0;
        for (int i = 0; i < names.length; i++) {
            sb.append(i + 1).append(". ").append(names[i]).append(": ").append(scores[i]).append('\n');
            total += scores[i];
        }
        sb.append("총 ").append(names.length).append("명, 합계 ").append(total).append('\n');
        return sb.toString();
    }

    // 첫 원소(index 0) 앞에는 구분자를 붙이지 않는다.
    private static void appendSeparator(StringBuilder sb, int index) {
        if (index > 0) {
            sb.append(", ");
        }
    }
}
