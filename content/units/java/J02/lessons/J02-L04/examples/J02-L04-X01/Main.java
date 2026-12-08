public class Main {
    public static void main(String[] args) {
        int a = 7;
        int b = 2;
        System.out.println(a / b);          // 정수 나눗셈
        System.out.println(-a / b);         // 0 방향 절단
        System.out.println(a / -b);
        System.out.println(a % b);
        System.out.println(-a % b);         // 부호는 피제수를 따른다
        System.out.println(a % -b);
        System.out.println(-a % -b);

        // (x / y) * y + x % y == x
        int x = -7;
        int y = 2;
        System.out.println((x / y) * y + x % y);

        // 실수 나눗셈과 실수 나머지
        System.out.println(7.0 / 2);
        System.out.println(7 / 2 * 2.0);
        System.out.println(5.5 % 2);

        // floorMod는 피제수가 음수여도 0 이상의 나머지를 준다
        System.out.println(Math.floorMod(-7, 3));
        System.out.println(-7 % 3);
    }
}
