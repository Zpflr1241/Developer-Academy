public class Calc {
    public static int add(int a, int b) {
        return a + b;
    }

    public static int safeDivide(int a, int b) {
        if (b == 0) {
            throw new IllegalArgumentException("0으로 나눌 수 없다");
        }
        return a / b;
    }
}
