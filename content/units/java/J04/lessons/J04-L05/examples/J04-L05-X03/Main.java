import java.util.Arrays;
import java.util.Locale;

public class Main {
    public static void main(String[] args) {
        String[] a = "a,b,,c,,".split(",");
        System.out.println(a.length + " " + Arrays.toString(a));    // 끝의 빈 문자열은 제거된다
        String[] b = "a,b,,c,,".split(",", -1);
        System.out.println(b.length + " " + Arrays.toString(b));    // limit이 음수이면 모두 유지
        System.out.println("".split(",").length);                   // 빈 문자열은 원소 1개
        System.out.println("a.b.c".split(".").length);              // "."는 모든 문자와 일치하는 정규식
        System.out.println(Arrays.toString("a.b.c".split("\\.")));  // 점 자체는 이스케이프한다
        System.out.println(Arrays.toString("a1b22c".split("[0-9]+")));

        System.out.println(String.join("-", "x", "y", "z"));
        System.out.println(String.join("/", Arrays.asList(a)));

        System.out.println(String.format(Locale.US, "[%5d][%-5s][%05d][%.2f]", 42, "ab", 42, 3.14159));
        System.out.println(String.format("%s=%d%%", "rate", 7));
    }
}
