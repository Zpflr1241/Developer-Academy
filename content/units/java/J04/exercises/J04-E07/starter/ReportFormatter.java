/**
 * 배열과 보고서를 문자열로 만드는 유틸리티.
 * 동작은 올바르지만 반복 연결이 느리고 코드가 중복되어 있다. 공개된 동작을 바꾸지 말고 개선한다.
 */
public class ReportFormatter {

    // 정수 배열을 "[1, 2, 3]" 형태로 만든다.
    public static String intsToText(int[] a) {
        String s = "[";
        for (int i = 0; i < a.length; i++) {
            if (i > 0) {
                s += ", ";
            }
            s += a[i];
        }
        s += "]";
        return s;
    }

    // 문자열 배열을 "[kim, lee]" 형태로 만든다.
    public static String wordsToText(String[] w) {
        String s = "[";
        for (int i = 0; i < w.length; i++) {
            if (i > 0) {
                s += ", ";
            }
            s += w[i];
        }
        s += "]";
        return s;
    }

    // 성적 보고서를 여러 줄 문자열로 만든다.
    public static String scoreReport(String t, String[] n, int[] sc) {
        String r = "=== " + t + " ===\n";
        long x = 0;
        for (int i = 0; i < n.length; i++) {
            r += (i + 1) + ". " + n[i] + ": " + sc[i] + "\n";
            x += sc[i];
        }
        r += "총 " + n.length + "명, 합계 " + x + "\n";
        return r;
    }
}
