import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);
        int age = sc.nextInt();
        int coupon = sc.nextInt();   // 1이면 쿠폰 있음

        // 중첩 버전: 정상 경로가 가장 안쪽에 있다.
        String nested;
        if (age >= 0 && age <= 120) {
            if (age >= 7) {
                if (coupon == 1) {
                    nested = "할인 요금";
                } else {
                    nested = "일반 요금";
                }
            } else {
                nested = "무료";
            }
        } else {
            nested = "잘못된 나이";
        }

        // 평탄화 버전: 예외적인 경우를 먼저 걸러 낸다.
        String flat;
        if (age < 0 || age > 120) {
            flat = "잘못된 나이";
        } else if (age < 7) {
            flat = "무료";
        } else if (coupon == 1) {
            flat = "할인 요금";
        } else {
            flat = "일반 요금";
        }

        System.out.println("중첩: " + nested);
        System.out.println("평탄: " + flat);
    }
}
