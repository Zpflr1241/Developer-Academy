public class Main {
    // 빈 배열 입력을 고려하지 않은 구현
    static int maxOf(int[] a) {
        int max = a[0];
        for (int i = 1; i < a.length; i++) {
            if (a[i] > max) {
                max = a[i];
            }
        }
        return max;
    }

    public static void main(String[] args) {
        System.out.println(maxOf(new int[] {4, 7, 2}));
        System.out.println("빈 배열을 넘긴다");
        System.out.println(maxOf(new int[0]));
    }
}
