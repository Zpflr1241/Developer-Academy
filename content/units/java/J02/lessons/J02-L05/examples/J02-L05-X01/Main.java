public class Main {
    public static void main(String[] args) {
        System.out.println(0.1 + 0.2);
        System.out.println(0.1 + 0.2 == 0.3);
        System.out.println(0.5 + 0.25 == 0.75);   // 2진수로 정확히 표현되는 값끼리는 정확하다

        // 소수점 아래 많은 자릿수로 실제 값을 들여다본다
        System.out.printf("%.20f%n", 0.1);
        System.out.printf("%.20f%n", 0.3);
        System.out.printf("%.20f%n", 0.1 + 0.2);

        // 반복 덧셈으로 오차가 쌓인다
        double sum = 0.0;
        sum += 0.1; sum += 0.1; sum += 0.1; sum += 0.1; sum += 0.1;
        sum += 0.1; sum += 0.1; sum += 0.1; sum += 0.1; sum += 0.1;
        System.out.println(sum);
        System.out.println(sum == 1.0);

        // float는 정밀도가 더 낮다
        float f = 0.1f;
        System.out.println(f);
        System.out.println((double) f);
        System.out.println(0.1f + 0.2f);
        System.out.println(16_777_216f + 1f);
        System.out.println(16_777_216.0 + 1.0);
    }
}
