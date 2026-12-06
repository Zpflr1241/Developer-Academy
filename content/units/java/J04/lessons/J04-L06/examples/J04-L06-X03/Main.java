public class Main {
    // 일부러 틀린 구현: 합계를 구해야 하는데 길이를 반환한다
    static int sum(int[] a) {
        return a.length;
    }

    // JUnit의 assertEquals(expected, actual)과 같은 인자 순서를 따르는 단순 구현
    static void assertEquals(int expected, int actual) {
        if (expected != actual) {
            throw new AssertionError("expected: <" + expected + "> but was: <" + actual + ">");
        }
    }

    public static void main(String[] args) {
        int[] input = {10, 20, 30};
        try {
            assertEquals(60, sum(input));         // 기대값이 앞, 실제값이 뒤
        } catch (AssertionError e) {
            System.out.println("올바른 순서: " + e.getMessage());
        }
        try {
            assertEquals(sum(input), 60);         // 순서를 바꾸면 메시지가 거짓말을 한다
        } catch (AssertionError e) {
            System.out.println("뒤바뀐 순서: " + e.getMessage());
        }
    }
}
