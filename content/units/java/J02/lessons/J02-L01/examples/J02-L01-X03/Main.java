public class Main {
    public static void main(String[] args) {
        // 기본형 변수는 값을 담으므로 대입하면 값이 복사되어 서로 독립이다
        int a = 10;
        int b = a;
        b = 99;
        System.out.println("a = " + a + ", b = " + b);

        // 같은 식이라도 변수의 타입 폭에 따라 결과가 달라진다
        int big = 2_000_000_000;
        int sumInt = big + big;
        long sumLong = (long) big + big;
        System.out.println("int 합  = " + sumInt);
        System.out.println("long 합 = " + sumLong);

        // 타입이 다르면 같은 값도 다르게 표현된다
        double d = 7;
        System.out.println(7 / 2);
        System.out.println(d / 2);
    }
}
