import java.util.Arrays;

public class Main {
    // 명세: 비어 있지 않은 int 배열에서 가장 큰 값을 반환한다.
    //       null이거나 길이가 0이면 IllegalArgumentException. 입력 배열은 바꾸지 않는다.
    static int maxOf(int[] a) {
        if (a == null || a.length == 0) {
            throw new IllegalArgumentException("배열이 비어 있다");
        }
        int max = a[0];
        for (int i = 1; i < a.length; i++) {
            if (a[i] > max) {
                max = a[i];
            }
        }
        return max;
    }

    static void check(String name, int[] input, int expected) {
        int[] snapshot = input.clone();           // 원본 변경 여부를 확인하려는 복사본
        int actual = maxOf(input);
        boolean ok = actual == expected && Arrays.equals(input, snapshot);
        System.out.println((ok ? "PASS " : "FAIL ") + name + " expected=" + expected + " actual=" + actual);
    }

    static void checkThrows(String name, int[] input) {
        try {
            maxOf(input);
            System.out.println("FAIL " + name + " 예외가 발생하지 않았다");
        } catch (IllegalArgumentException e) {
            System.out.println("PASS " + name + " IllegalArgumentException");
        }
    }

    public static void main(String[] args) {
        check("길이 1", new int[] {5}, 5);
        check("모두 같은 값", new int[] {3, 3, 3}, 3);
        check("정렬됨", new int[] {1, 2, 3}, 3);
        check("역정렬", new int[] {3, 2, 1}, 3);
        check("모두 음수", new int[] {-5, -2, -9}, -2);
        check("최댓값이 중복", new int[] {2, 9, 9, 1}, 9);
        check("int 극값", new int[] {Integer.MIN_VALUE, Integer.MAX_VALUE}, Integer.MAX_VALUE);
        checkThrows("빈 배열", new int[0]);
        checkThrows("null", null);
    }
}
